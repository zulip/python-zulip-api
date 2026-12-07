from typing import Any, Dict, Optional
from unittest import TestCase
from unittest.mock import MagicMock, patch

import zulip


def _mock_response(
    status_code: int,
    json_data: Dict[str, Any],
    headers: Optional[Dict[str, str]] = None,
) -> MagicMock:
    response = MagicMock()
    response.status_code = status_code
    response.json.return_value = json_data
    response.headers = headers or {}
    return response


class TestRateLimitHandling(TestCase):
    def setUp(self) -> None:
        patcher = patch.object(
            zulip.Client,
            "get_server_settings",
            return_value={"zulip_version": "9.0", "zulip_feature_level": 250},
        )
        self.addCleanup(patcher.stop)
        patcher.start()

    @patch("time.sleep")
    @patch("requests.Session.request")
    def test_rate_limit_not_retried_by_default(
        self, mock_request: MagicMock, mock_sleep: MagicMock
    ) -> None:
        rate_limit_payload = {
            "result": "error",
            "msg": "API usage exceeded rate limit",
            "code": "RATE_LIMIT_HIT",
            "retry-after": 12.5,
        }
        mock_request.return_value = _mock_response(429, rate_limit_payload)

        client = zulip.Client(
            email="bot@example.com",
            api_key="test_key",
            site="https://chat.example.com",
        )
        result = client.send_message({"type": "stream", "to": "general", "content": "hi"})

        self.assertEqual(result, rate_limit_payload)
        self.assertEqual(mock_request.call_count, 1)
        mock_sleep.assert_not_called()

    @patch("time.sleep")
    @patch("requests.Session.request")
    def test_rate_limit_retried_when_enabled(
        self, mock_request: MagicMock, mock_sleep: MagicMock
    ) -> None:
        rate_limit_payload = {
            "result": "error",
            "msg": "API usage exceeded rate limit",
            "code": "RATE_LIMIT_HIT",
            "retry-after": 5.0,
        }
        success_payload = {"result": "success", "msg": "", "id": 101}
        mock_request.side_effect = [
            _mock_response(429, rate_limit_payload),
            _mock_response(200, success_payload),
        ]

        client = zulip.Client(
            email="bot@example.com",
            api_key="test_key",
            site="https://chat.example.com",
            retry_on_rate_limit=True,
        )
        result = client.send_message({"type": "stream", "to": "general", "content": "hi"})

        self.assertEqual(result, success_payload)
        self.assertEqual(mock_request.call_count, 2)
        mock_sleep.assert_called_once()
        sleep_duration = mock_sleep.call_args[0][0]
        self.assertGreaterEqual(sleep_duration, 5.1)
        self.assertLessEqual(sleep_duration, 5.5)

    @patch("time.sleep")
    @patch("requests.Session.request")
    def test_rate_limit_header_fallback(
        self, mock_request: MagicMock, mock_sleep: MagicMock
    ) -> None:
        rate_limit_payload = {
            "result": "error",
            "msg": "API usage exceeded rate limit",
            "code": "RATE_LIMIT_HIT",
        }
        success_payload = {"result": "success", "msg": "", "id": 102}
        mock_request.side_effect = [
            _mock_response(429, rate_limit_payload, headers={"Retry-After": "3.0"}),
            _mock_response(200, success_payload),
        ]

        client = zulip.Client(
            email="bot@example.com",
            api_key="test_key",
            site="https://chat.example.com",
            retry_on_rate_limit=True,
        )
        result = client.send_message({"type": "stream", "to": "general", "content": "hi"})

        self.assertEqual(result, success_payload)
        sleep_duration = mock_sleep.call_args[0][0]
        self.assertGreaterEqual(sleep_duration, 3.1)
        self.assertLessEqual(sleep_duration, 3.5)

    @patch("time.sleep")
    @patch("requests.Session.request")
    def test_rate_limit_respects_max_retries(
        self, mock_request: MagicMock, mock_sleep: MagicMock
    ) -> None:
        rate_limit_payload = {
            "result": "error",
            "msg": "API usage exceeded rate limit",
            "code": "RATE_LIMIT_HIT",
            "retry-after": 2.0,
        }
        mock_request.return_value = _mock_response(429, rate_limit_payload)

        client = zulip.Client(
            email="bot@example.com",
            api_key="test_key",
            site="https://chat.example.com",
            retry_on_rate_limit=True,
            max_rate_limit_retries=2,
        )
        result = client.send_message({"type": "stream", "to": "general", "content": "hi"})

        self.assertEqual(result, rate_limit_payload)
        self.assertEqual(mock_request.call_count, 3)
        self.assertEqual(mock_sleep.call_count, 2)

    @patch("time.sleep")
    def test_call_on_each_event_respects_rate_limit_delay(
        self, mock_sleep: MagicMock
    ) -> None:
        client = zulip.Client(
            email="bot@example.com",
            api_key="test_key",
            site="https://chat.example.com",
        )
        with (
            patch.object(
                client,
                "register",
                side_effect=[
                    {
                        "result": "error",
                        "msg": "API usage exceeded rate limit",
                        "code": "RATE_LIMIT_HIT",
                        "retry-after": 7.5,
                    },
                    {"result": "success", "queue_id": "q1", "last_event_id": -1},
                ],
            ) as mock_register,
            patch.object(
                client,
                "get_events",
                side_effect=KeyboardInterrupt,
            ),
        ):
            with self.assertRaises(KeyboardInterrupt):
                client.call_on_each_event(lambda event: None)

        self.assertEqual(mock_register.call_count, 2)
        mock_sleep.assert_called_once()
        sleep_duration = mock_sleep.call_args[0][0]
        self.assertGreaterEqual(sleep_duration, 7.6)
        self.assertLessEqual(sleep_duration, 8.0)
