from typing import Any, Callable, Dict
from unittest import TestCase
from unittest.mock import patch

from typing_extensions import override

import zulip


class TestClientPathParams(TestCase):
    @override
    def setUp(self) -> None:
        with patch.object(
            zulip.Client,
            "get_server_settings",
            return_value={"zulip_version": "9.0", "zulip_feature_level": 250},
        ):
            self.client = zulip.Client(
                email="bot@example.com",
                api_key="0" * 32,
                site="https://example.zulipchat.com",
            )

    def _assert_strips_path_param(
        self,
        method: Callable[[Dict[str, Any]], Dict[str, Any]],
        payload: Dict[str, Any],
        id_key: str,
        expected_url: str,
        expected_http_method: str,
    ) -> None:
        expected_body = {k: v for k, v in payload.items() if k != id_key}
        original_payload = dict(payload)

        with patch.object(
            self.client, "do_api_query", return_value={"result": "success", "msg": ""}
        ) as mock_query:
            result = method(payload)

        self.assertEqual(result, {"result": "success", "msg": ""})
        self.assertEqual(payload, original_payload)
        mock_query.assert_called_once()
        args, kwargs = mock_query.call_args
        self.assertEqual(args[0], expected_body)
        self.assertEqual(args[1], f"v1/{expected_url}")
        self.assertEqual(kwargs["method"], expected_http_method)

    def test_update_message_strips_message_id(self) -> None:
        self._assert_strips_path_param(
            self.client.update_message,
            {"message_id": 123, "topic": "updated", "propagate_mode": "change_all"},
            "message_id",
            "messages/123",
            "PATCH",
        )

    def test_add_reaction_strips_message_id(self) -> None:
        self._assert_strips_path_param(
            self.client.add_reaction,
            {"message_id": 45, "emoji_name": "joy", "reaction_type": "unicode_emoji"},
            "message_id",
            "messages/45/reactions",
            "POST",
        )

    def test_remove_reaction_strips_message_id(self) -> None:
        self._assert_strips_path_param(
            self.client.remove_reaction,
            {"message_id": 45, "emoji_name": "joy", "reaction_type": "unicode_emoji"},
            "message_id",
            "messages/45/reactions",
            "DELETE",
        )

    def test_update_stream_strips_stream_id(self) -> None:
        self._assert_strips_path_param(
            self.client.update_stream,
            {"stream_id": 7, "description": "updated stream"},
            "stream_id",
            "streams/7",
            "PATCH",
        )

    def test_update_user_group_strips_group_id(self) -> None:
        self._assert_strips_path_param(
            self.client.update_user_group,
            {"group_id": 9, "name": "core", "description": "updated group"},
            "group_id",
            "user_groups/9",
            "PATCH",
        )
