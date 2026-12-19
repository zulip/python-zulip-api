from unittest import TestCase, mock

from irc_mirror_backend import IRCBot
from typing_extensions import override


class TestForwardingProcess(TestCase):
    @override
    def setUp(self) -> None:
        client = mock.Mock()
        client.get_subscriptions.return_value = {
            "result": "success",
            "subscriptions": [{"name": "general"}],
        }
        self.bot = IRCBot(client, "general", "IRC", mock.Mock(), "bot", "irc.example.com")
        self.connection = mock.Mock()

    @mock.patch("irc_mirror_backend.mp.Process")
    def test_reconnect(self, process: mock.Mock) -> None:
        first, second = mock.Mock(), mock.Mock()
        process.side_effect = [first, second]
        self.bot.on_welcome(self.connection, mock.Mock())
        first.start.assert_called_once_with()

        self.bot.on_disconnect(self.connection, mock.Mock())
        self.bot.on_disconnect(self.connection, mock.Mock())
        first.terminate.assert_called_once_with()
        first.join.assert_called_once_with()

        self.bot.on_welcome(self.connection, mock.Mock())
        second.start.assert_called_once_with()
        self.bot.on_disconnect(self.connection, mock.Mock())
        second.terminate.assert_called_once_with()
        second.join.assert_called_once_with()
        first.join.assert_called_once_with()

    @mock.patch("irc_mirror_backend.mp.Process")
    def test_disconnect_before_welcome(self, process: mock.Mock) -> None:
        self.bot.on_disconnect(self.connection, mock.Mock())
        process.assert_not_called()
