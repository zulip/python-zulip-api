import io
from unittest import TestCase
from unittest.mock import MagicMock, patch

from zulip import send


class TestZulipSend(TestCase):
    def test_empty_subject_allowed_for_stream_message(self) -> None:
        mock_client = MagicMock()
        mock_client.send_message.return_value = {"result": "success"}

        argv = ["zulip-send", "--stream", "general", "--subject", "", "-m", "Build complete"]
        with patch("sys.argv", argv), patch("zulip.init_from_options", return_value=mock_client):
            rc = send.main()

        self.assertEqual(rc, 0)
        mock_client.send_message.assert_called_once_with(
            {
                "type": "stream",
                "content": "Build complete",
                "subject": "",
                "to": "general",
            }
        )

    def test_missing_subject_for_stream_message_errors(self) -> None:
        argv = ["zulip-send", "--stream", "general", "-m", "Build complete"]
        with patch("sys.argv", argv), patch("sys.stderr", new=io.StringIO()) as mock_stderr:
            with self.assertRaises(SystemExit) as cm:
                send.main()

        self.assertEqual(cm.exception.code, 2)
        self.assertIn("Stream messages must have a subject", mock_stderr.getvalue())

    def test_empty_subject_with_recipient_errors(self) -> None:
        argv = ["zulip-send", "alice@example.com", "--subject", "", "-m", "Hi"]
        with patch("sys.argv", argv), patch("sys.stderr", new=io.StringIO()) as mock_stderr:
            with self.assertRaises(SystemExit) as cm:
                send.main()

        self.assertEqual(cm.exception.code, 2)
        self.assertIn(
            "You cannot specify both a username and a stream/subject.",
            mock_stderr.getvalue(),
        )
