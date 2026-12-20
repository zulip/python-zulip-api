from unittest import mock

import pytest
from irc_mirror_backend import IRCBot


@pytest.mark.parametrize("platform, method", [("linux", "fork"), ("darwin", None), ("win32", None)])
def test_forwarder_start_method(platform: str, method: str | None) -> None:
    client = mock.Mock()
    client.get_subscriptions.return_value = {
        "result": "success",
        "subscriptions": [{"name": "general"}],
    }
    bot = IRCBot(client, "general", "IRC", mock.Mock(), "bot", "irc.example.com")

    with mock.patch("irc_mirror_backend.sys.platform", platform), mock.patch(
        "irc_mirror_backend.mp"
    ) as multiprocessing:
        bot.on_welcome(mock.Mock(), mock.Mock())

    multiprocessing.get_context.assert_called_once_with(method)
    multiprocessing.get_context.return_value.Process.return_value.start.assert_called_once_with()
