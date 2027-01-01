import io
from typing import Any, Dict, Optional
from unittest import TestCase
from unittest.mock import MagicMock, patch

import zulip


def _make_response(
    status_code: int,
    json_data: Dict[str, Any],
    headers: Optional[Dict[str, Any]] = None,
) -> MagicMock:
    response = MagicMock()
    response.status_code = status_code
    response.headers = headers or {}
    response.is_redirect = False
    response.json.return_value = json_data
    return response


class TestRateLimitRetry(TestCase):
    def _create_client(
        self,
        auto_retry_rate_limits: bool = False,
        max_rate_limit_retries: int = zulip.DEFAULT_MAX_RATE_LIMIT_RETRIES,
        verbose: bool = False,
    ) -> zulip.Client:
        with patch.object(
            zulip.Client,
            "get_server_settings",
            return_value={"zulip_version": "9.0", "zulip_feature_level": 270},
        ):
            return zulip.Client(
                email="test@example.com",
                api_key="test_api_key",
                site="https://chat.example.com",
                verbose=verbose,
                auto_retry_rate_limits=auto_retry_rate_limits,
                max_rate_limit_retries=max_rate_limit_retries,
            )

    @patch("time.sleep")
    def test_rate_limit_no_retry_by_default(self, mock_sleep: MagicMock) -> None:
        client = self._create_client()
        rate_limit_json = {
            "result": "error",
            "msg": "API usage exceeded rate limit",
            "code": "RATE_LIMIT_HIT",
            "retry-after": 2.5,
        }
        rate_limit_response = _make_response(429, rate_limit_json, headers={"Retry-After": "2.5"})

        client.ensure_session()
        assert client.session is not None
        with patch.object(
            client.session, "request", return_value=rate_limit_response
        ) as mock_request:
            result = client.do_api_query({}, "messages")

        self.assertEqual(result, rate_limit_json)
        self.assertEqual(mock_request.call_count, 1)
        mock_sleep.assert_not_called()

    @patch("time.sleep")
    def test_rate_limit_auto_retry_uses_retry_after_header(self, mock_sleep: MagicMock) -> None:
        client = self._create_client(auto_retry_rate_limits=True, verbose=True)
        rate_limit_response = _make_response(
            429,
            {
                "result": "error",
                "msg": "API usage exceeded rate limit",
                "code": "RATE_LIMIT_HIT",
                "retry-after": 2.5,
            },
            headers={"Retry-After": "2.5"},
        )
        success_json = {"result": "success", "msg": "", "id": 42}
        success_response = _make_response(200, success_json)

        client.ensure_session()
        assert client.session is not None
        with patch.object(
            client.session,
            "request",
            side_effect=[rate_limit_response, success_response],
        ) as mock_request:
            with patch("sys.stdout", new=io.StringIO()) as mock_stdout:
                with self.assertLogs("zulip", level="WARNING") as logs:
                    result = client.do_api_query({}, "messages")

        self.assertEqual(result, success_json)
        self.assertEqual(mock_request.call_count, 2)
        mock_sleep.assert_called_once_with(2.5)
        self.assertIn(
            "Rate limit hit! Sleeping for 2.5 seconds before retrying (1/3)...",
            mock_stdout.getvalue(),
        )
        self.assertTrue(
            any(
                "Rate limit hit (retry 1/3); sleeping for 2.5 seconds" in msg for msg in logs.output
            )
        )

    @patch("time.sleep")
    def test_rate_limit_auto_retry_fallback_wait_time(self, mock_sleep: MagicMock) -> None:
        client = self._create_client(auto_retry_rate_limits=True)
        missing_header_response = _make_response(
            429,
            {"result": "error", "code": "RATE_LIMIT_HIT"},
            headers={},
        )
        invalid_header_response = _make_response(
            429,
            {"result": "error", "code": "RATE_LIMIT_HIT"},
            headers={"Retry-After": "invalid"},
        )
        success_json = {"result": "success", "msg": ""}
        success_response = _make_response(200, success_json)

        client.ensure_session()
        assert client.session is not None
        with patch.object(
            client.session,
            "request",
            side_effect=[
                missing_header_response,
                invalid_header_response,
                success_response,
            ],
        ) as mock_request:
            with self.assertLogs("zulip", level="WARNING"):
                result = client.do_api_query({}, "messages")

        self.assertEqual(result, success_json)
        self.assertEqual(mock_request.call_count, 3)
        self.assertEqual(mock_sleep.call_args_list, [((1.0,),), ((1.0,),)])

    @patch("time.sleep")
    def test_rate_limit_auto_retry_non_positive_or_non_finite_wait_time(
        self, mock_sleep: MagicMock
    ) -> None:
        client = self._create_client(auto_retry_rate_limits=True, max_rate_limit_retries=4)
        bad_header_responses = [
            _make_response(
                429, {"result": "error", "code": "RATE_LIMIT_HIT"}, headers={"Retry-After": value}
            )
            for value in ("0", "-5", "nan", "inf")
        ]
        success_json = {"result": "success", "msg": ""}
        success_response = _make_response(200, success_json)

        client.ensure_session()
        assert client.session is not None
        with patch.object(
            client.session,
            "request",
            side_effect=[*bad_header_responses, success_response],
        ) as mock_request:
            with self.assertLogs("zulip", level="WARNING"):
                result = client.do_api_query({}, "messages")

        self.assertEqual(result, success_json)
        self.assertEqual(mock_request.call_count, 5)
        self.assertEqual(mock_sleep.call_args_list, [((1.0,),)] * 4)

    @patch("time.sleep")
    def test_rate_limit_auto_retry_stops_at_max_retries(self, mock_sleep: MagicMock) -> None:
        client = self._create_client(auto_retry_rate_limits=True, max_rate_limit_retries=2)
        rate_limit_json = {
            "result": "error",
            "msg": "API usage exceeded rate limit",
            "code": "RATE_LIMIT_HIT",
            "retry-after": 1.5,
        }
        rate_limit_response = _make_response(429, rate_limit_json, headers={"Retry-After": "1.5"})

        client.ensure_session()
        assert client.session is not None
        with patch.object(
            client.session, "request", return_value=rate_limit_response
        ) as mock_request:
            with self.assertLogs("zulip", level="WARNING") as logs:
                result = client.do_api_query({}, "messages")

        self.assertEqual(result, rate_limit_json)
        self.assertEqual(mock_request.call_count, 3)
        self.assertEqual(mock_sleep.call_args_list, [((1.5,),), ((1.5,),)])
        self.assertTrue(any("max_rate_limit_retries (2) exhausted" in msg for msg in logs.output))

    @patch("time.sleep")
    def test_rate_limit_auto_retry_zero_max_retries(self, mock_sleep: MagicMock) -> None:
        client = self._create_client(auto_retry_rate_limits=True, max_rate_limit_retries=0)
        rate_limit_json = {"result": "error", "code": "RATE_LIMIT_HIT"}
        rate_limit_response = _make_response(429, rate_limit_json, headers={"Retry-After": "2.0"})

        client.ensure_session()
        assert client.session is not None
        with patch.object(
            client.session, "request", return_value=rate_limit_response
        ) as mock_request:
            with self.assertLogs("zulip", level="WARNING") as logs:
                result = client.do_api_query({}, "messages")

        self.assertEqual(result, rate_limit_json)
        self.assertEqual(mock_request.call_count, 1)
        mock_sleep.assert_not_called()
        self.assertTrue(any("max_rate_limit_retries (0) exhausted" in msg for msg in logs.output))

    def test_rate_limit_negative_max_retries_raises(self) -> None:
        with self.assertRaises(ValueError):
            self._create_client(auto_retry_rate_limits=True, max_rate_limit_retries=-1)
