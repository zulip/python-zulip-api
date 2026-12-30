import importlib.util
import sys
import types
from pathlib import Path
from typing import Any
from unittest import TestCase
from unittest.mock import MagicMock, patch

BACKEND_PATH = (
    Path(__file__).resolve().parents[1]
    / "integrations"
    / "bridge_with_irc"
    / "irc_mirror_backend.py"
)


def _load_irc_mirror_backend() -> Any:
    fake_irc = types.ModuleType("irc")
    fake_bot = types.ModuleType("irc.bot")
    fake_strings = types.ModuleType("irc.strings")
    fake_client = types.ModuleType("irc.client")

    class FakeSingleServerIRCBot:
        def __init__(self, *args: Any, **kwargs: Any) -> None:
            pass

    fake_bot.SingleServerIRCBot = FakeSingleServerIRCBot  # type: ignore[attr-defined]
    fake_bot.Channel = object  # type: ignore[attr-defined]
    fake_client.Event = object  # type: ignore[attr-defined]
    fake_client.ServerConnection = object  # type: ignore[attr-defined]
    fake_client.ip_numstr_to_quad = lambda addr: addr  # type: ignore[attr-defined]
    fake_irc.bot = fake_bot  # type: ignore[attr-defined]
    fake_irc.strings = fake_strings  # type: ignore[attr-defined]
    fake_irc.client = fake_client  # type: ignore[attr-defined]

    spec = importlib.util.spec_from_file_location("irc_mirror_backend_test", BACKEND_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    with patch.dict(
        sys.modules,
        {
            "irc": fake_irc,
            "irc.bot": fake_bot,
            "irc.strings": fake_strings,
            "irc.client": fake_client,
        },
    ):
        spec.loader.exec_module(module)
    return module


irc_mirror_backend = _load_irc_mirror_backend()


class TestIRCBotProcessLifecycle(TestCase):
    def _make_bot(self) -> Any:
        zulip_client = MagicMock()
        zulip_client.get_subscriptions.return_value = {
            "result": "success",
            "subscriptions": [{"name": "general"}],
        }
        return irc_mirror_backend.IRCBot(
            zulip_client=zulip_client,
            stream="general",
            topic="irc",
            channel="#general",
            nickname="zulip",
            server="irc.example.com",
        )

    def test_on_welcome_uses_fork_daemon_process(self) -> None:
        bot = self._make_bot()
        conn = MagicMock()
        event = MagicMock()
        proc = MagicMock()
        ctx = MagicMock()
        ctx.Process.return_value = proc

        with patch.object(irc_mirror_backend.mp, "get_context", return_value=ctx) as mock_ctx:
            bot.on_welcome(conn, event)

        mock_ctx.assert_called_once_with("fork")
        ctx.Process.assert_called_once()
        _, kwargs = ctx.Process.call_args
        self.assertTrue(kwargs.get("daemon"))
        proc.start.assert_called_once()
        self.assertIs(bot.z2i, proc)

    def test_on_disconnect_stops_running_process(self) -> None:
        bot = self._make_bot()
        proc = MagicMock()
        proc.is_alive.side_effect = [True, False]
        bot.z2i = proc

        bot.on_disconnect(MagicMock(), MagicMock())

        proc.terminate.assert_called_once()
        proc.join.assert_called_once_with(timeout=5)
        proc.kill.assert_not_called()
        self.assertIsNone(bot.z2i)

    def test_on_welcome_stops_previous_process_before_starting_new_one(self) -> None:
        bot = self._make_bot()
        old_proc = MagicMock()
        old_proc.is_alive.side_effect = [True, False]
        new_proc = MagicMock()
        ctx = MagicMock()
        ctx.Process.return_value = new_proc
        bot.z2i = old_proc

        with patch.object(irc_mirror_backend.mp, "get_context", return_value=ctx):
            bot.on_welcome(MagicMock(), MagicMock())

        old_proc.terminate.assert_called_once()
        old_proc.join.assert_called_once_with(timeout=5)
        new_proc.start.assert_called_once()
        self.assertIs(bot.z2i, new_proc)

    def test_stop_kills_process_that_ignores_terminate(self) -> None:
        bot = self._make_bot()
        proc = MagicMock()
        proc.is_alive.side_effect = [True, True]
        bot.z2i = proc

        bot.stop_zulip_to_irc()

        proc.terminate.assert_called_once()
        proc.kill.assert_called_once()
        self.assertEqual(proc.join.call_count, 2)
        self.assertIsNone(bot.z2i)

    def test_stop_is_noop_when_no_process_running(self) -> None:
        bot = self._make_bot()
        bot.stop_zulip_to_irc()
        self.assertIsNone(bot.z2i)
