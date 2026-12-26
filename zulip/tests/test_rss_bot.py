import logging
import os
import runpy
import sys
import tempfile
from types import SimpleNamespace
from typing import Any
from unittest import TestCase
from unittest.mock import MagicMock, patch

RSS_BOT_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "integrations", "rss", "rss-bot")
)


class _FeedEntry(dict[str, Any]):
    def __getattr__(self, name: str) -> Any:
        try:
            return self[name]
        except KeyError as e:
            raise AttributeError(name) from e


class TestRssBot(TestCase):
    def _run_rss_bot(self, feed_file_content: str) -> tuple[MagicMock, MagicMock, bool]:
        mock_feedparser = MagicMock()
        mock_feedparser.parse.return_value = SimpleNamespace(
            feed=SimpleNamespace(title="Example Feed"),
            entries=[
                _FeedEntry(
                    {
                        "id": "entry-1",
                        "published": "2026-01-01T00:00:00Z",
                        "published_parsed": (2026, 1, 1, 0, 0, 0, 3, 1, 0),
                        "title": "Post",
                        "link": "https://example.com/post-1",
                        "summary": "<p>Hello</p>",
                    }
                )
            ],
        )
        mock_client = MagicMock()
        mock_client.send_message.return_value = {"result": "success"}

        with tempfile.TemporaryDirectory() as tmpdir:
            feed_file = os.path.join(tmpdir, "rss-feeds")
            with open(feed_file, "w") as f:
                f.write(feed_file_content)

            run_name = "test_rss_bot_runner"
            try:
                with (
                    patch.dict(sys.modules, {"feedparser": mock_feedparser}),
                    patch("zulip.Client", return_value=mock_client),
                    patch.object(
                        sys,
                        "argv",
                        [
                            RSS_BOT_PATH,
                            "--data-dir",
                            tmpdir,
                            "--feed-file",
                            feed_file,
                            "--earliest-entry-age",
                            "36500",
                        ],
                    ),
                ):
                    runpy.run_path(RSS_BOT_PATH, run_name=run_name)
            finally:
                logger = logging.getLogger(run_name)
                for handler in list(logger.handlers):
                    handler.close()
                    logger.removeHandler(handler)

            hash_file_exists = os.path.isfile(os.path.join(tmpdir, "example.com"))
            return mock_feedparser, mock_client, hash_file_exists

    def test_empty_lines_in_feed_file_are_skipped(self) -> None:
        mock_feedparser, mock_client, hash_file_exists = self._run_rss_bot(
            "\nhttps://example.com/feed.xml\n\n   \n\t\n"
        )
        mock_feedparser.parse.assert_called_once_with("https://example.com/feed.xml")
        mock_client.send_message.assert_called_once()
        self.assertTrue(hash_file_exists)

    def test_feed_file_with_only_blank_lines_does_nothing(self) -> None:
        mock_feedparser, mock_client, hash_file_exists = self._run_rss_bot("\n  \n\t\n")
        mock_feedparser.parse.assert_not_called()
        mock_client.send_message.assert_not_called()
        self.assertFalse(hash_file_exists)
