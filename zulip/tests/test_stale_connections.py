import http.client
import socket
import struct
import threading
from typing import Callable, List, Tuple
from unittest import TestCase
from unittest.mock import MagicMock, patch

import requests
from urllib3.connection import HTTPConnection
from urllib3.connectionpool import HTTPConnectionPool
from urllib3.exceptions import ProtocolError

from zulip import (
    Client,
    UnrecoverableNetworkError,
    _get_keepalive_socket_options,
    _is_stale_connection_error,
    _KeepAliveHTTPAdapter,
    _StaleConnectionRetry,
)

_SERVER_SETTINGS_BODY = (
    b'{"result": "success", "msg": "", "zulip_version": "9.0", "zulip_feature_level": 200}'
)


def _http_json_response(payload: bytes) -> bytes:
    return (
        b"HTTP/1.1 200 OK\r\n"
        b"Content-Type: application/json\r\n"
        + f"Content-Length: {len(payload)}\r\n\r\n".encode()
        + payload
    )


def _read_http_request(conn: socket.socket) -> bytes:
    conn.settimeout(5.0)
    data = b""
    while b"\r\n\r\n" not in data:
        chunk = conn.recv(4096)
        if not chunk:
            return data
        data += chunk
    header_part, rest = data.split(b"\r\n\r\n", 1)
    content_length = 0
    for line in header_part.split(b"\r\n"):
        if line.lower().startswith(b"content-length:"):
            content_length = int(line.split(b":", 1)[1].strip())
            break
    while len(rest) < content_length:
        chunk = conn.recv(4096)
        if not chunk:
            break
        rest += chunk
    return header_part + b"\r\n\r\n" + rest[:content_length]


def _reset_and_close(conn: socket.socket) -> None:
    conn.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
    conn.close()


def _start_loopback_server(
    handler: Callable[[socket.socket], None],
) -> Tuple[int, threading.Thread]:
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.settimeout(5.0)
    srv.bind(("127.0.0.1", 0))
    srv.listen(5)
    port = srv.getsockname()[1]

    def run() -> None:
        try:
            handler(srv)
        finally:
            srv.close()

    thread = threading.Thread(target=run, daemon=True)
    thread.start()
    return port, thread


class TestStaleConnections(TestCase):
    def _make_client(self, port: int, *, retry_on_errors: bool) -> Client:
        return Client(
            email="test@example.com",
            api_key="test-api-key",
            site=f"http://127.0.0.1:{port}",
            retry_on_errors=retry_on_errors,
        )

    def _assert_stale_connection_retried_on_post(self, *, send_rst: bool) -> None:
        server_settings_resp = _http_json_response(_SERVER_SETTINGS_BODY)
        send_message_resp = _http_json_response(b'{"result": "success", "msg": "", "id": 42}')
        received_requests: List[bytes] = []

        def serve(srv: socket.socket) -> None:
            conn1, _ = srv.accept()
            received_requests.append(_read_http_request(conn1))
            conn1.sendall(server_settings_resp)

            # Wait for the client to reuse conn1 for POST, then drop it.
            _read_http_request(conn1)
            if send_rst:
                _reset_and_close(conn1)
            else:
                conn1.close()

            conn2, _ = srv.accept()
            received_requests.append(_read_http_request(conn2))
            conn2.sendall(send_message_resp)
            conn2.close()

        port, thread = _start_loopback_server(serve)
        client = self._make_client(port, retry_on_errors=False)
        try:
            assert client.session is not None
            adapter = client.session.get_adapter("http://")
            assert isinstance(adapter, _KeepAliveHTTPAdapter)
            sock_opts = adapter.poolmanager.connection_pool_kw["socket_options"]
            keepalive_states = [
                val
                for level, opt, val in sock_opts
                if level == socket.SOL_SOCKET and opt == socket.SO_KEEPALIVE
            ]
            pool = adapter.get_connection_with_tls_context(
                requests.Request("GET", f"http://127.0.0.1:{port}/").prepare(),
                verify=client.tls_verification,
            )
            assert isinstance(pool, HTTPConnectionPool)
            assert pool.pool is not None
            pooled_conns = [conn for conn in pool.pool.queue if conn is not None]
            assert len(pooled_conns) == 1
            assert pooled_conns[0].sock is not None
            socket_keepalive = pooled_conns[0].sock.getsockopt(
                socket.SOL_SOCKET, socket.SO_KEEPALIVE
            )

            result = client.send_message(
                {"type": "stream", "to": "general", "topic": "test", "content": "hello"}
            )
        finally:
            if client.session is not None:
                client.session.close()
            thread.join(timeout=5.0)

        self.assertEqual(result, {"result": "success", "msg": "", "id": 42})
        self.assertEqual(keepalive_states, [1])
        self.assertNotEqual(socket_keepalive, 0)
        self.assertEqual(len(received_requests), 2)
        self.assertNotIn(b"dont_block", received_requests[1])

    def test_stale_pooled_connection_retried_on_post(self) -> None:
        for send_rst in (True, False):
            with self.subTest(send_rst=send_rst):
                self._assert_stale_connection_retried_on_post(send_rst=send_rst)

    def test_read_timeout_on_post_is_not_retried(self) -> None:
        server_settings_resp = _http_json_response(_SERVER_SETTINGS_BODY)
        post_requests: List[bytes] = []
        done_event = threading.Event()

        def serve(srv: socket.socket) -> None:
            conn1, _ = srv.accept()
            _read_http_request(conn1)
            conn1.sendall(server_settings_resp)

            post_requests.append(_read_http_request(conn1))
            done_event.wait(timeout=5.0)
            conn1.close()

        port, thread = _start_loopback_server(serve)
        client = self._make_client(port, retry_on_errors=False)
        try:
            with self.assertRaises(requests.exceptions.ReadTimeout):
                client.do_api_query(
                    {"type": "stream", "to": "general", "topic": "test", "content": "hello"},
                    "v1/messages",
                    method="POST",
                    timeout=0.1,
                )
        finally:
            done_event.set()
            if client.session is not None:
                client.session.close()
            thread.join(timeout=5.0)

        self.assertEqual(len(post_requests), 1)

    def test_longpolling_timeout_still_retries_via_do_api_query(self) -> None:
        server_settings_resp = _http_json_response(_SERVER_SETTINGS_BODY)
        events_resp = _http_json_response(b'{"result": "success", "msg": "", "events": []}')
        done_event = threading.Event()
        attempts = 0

        def serve(srv: socket.socket) -> None:
            nonlocal attempts
            conn1, _ = srv.accept()
            _read_http_request(conn1)
            conn1.sendall(server_settings_resp)

            # First long-poll request times out; do_api_query must handle the Timeout
            # directly and retry on the second request.
            _read_http_request(conn1)
            attempts += 1
            done_event.wait(timeout=5.0)
            conn1.close()

            conn2, _ = srv.accept()
            _read_http_request(conn2)
            attempts += 1
            conn2.sendall(events_resp)
            conn2.close()

        port, thread = _start_loopback_server(serve)
        client = self._make_client(port, retry_on_errors=False)
        try:
            assert client.session is not None
            orig_request = client.session.request

            def fast_timeout_request(*args: object, **kwargs: object) -> requests.Response:
                kwargs["timeout"] = 0.1
                try:
                    return orig_request(*args, **kwargs)  # type: ignore[arg-type]
                except requests.exceptions.Timeout:
                    done_event.set()
                    raise

            with patch.object(client.session, "request", side_effect=fast_timeout_request):
                result = client.do_api_query(
                    {"queue_id": "1:0", "last_event_id": -1},
                    "v1/events",
                    method="GET",
                    longpolling=True,
                )
        finally:
            done_event.set()
            if client.session is not None:
                client.session.close()
            thread.join(timeout=5.0)

        self.assertEqual(attempts, 2)
        self.assertEqual(result, {"result": "success", "msg": "", "events": []})

    def test_initial_connection_refused_raises_immediately(self) -> None:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.bind(("127.0.0.1", 0))
        unused_port = sock.getsockname()[1]
        sock.close()

        with self.assertRaises(UnrecoverableNetworkError):
            self._make_client(unused_port, retry_on_errors=True)

    def test_repeated_stale_connection_errors_resets_session_and_retries(self) -> None:
        server_settings_resp = _http_json_response(_SERVER_SETTINGS_BODY)
        ok_resp = _http_json_response(b'{"result": "success", "msg": "", "id": 7}')

        def serve(srv: socket.socket) -> None:
            conn1, _ = srv.accept()
            _read_http_request(conn1)
            conn1.sendall(server_settings_resp)
            _read_http_request(conn1)
            _reset_and_close(conn1)

            # Second connection (urllib3's single retry) also drops -> exhausts Retry,
            # forcing do_api_query to reset self.session and retry.
            conn2, _ = srv.accept()
            _read_http_request(conn2)
            _reset_and_close(conn2)

            conn3, _ = srv.accept()
            _read_http_request(conn3)
            conn3.sendall(ok_resp)
            conn3.close()

        port, thread = _start_loopback_server(serve)
        client = self._make_client(port, retry_on_errors=True)
        try:
            initial_session = client.session
            with patch("zulip.time.sleep"):
                result = client.send_message(
                    {"type": "stream", "to": "general", "topic": "test", "content": "hello"}
                )
            self.assertIsNot(client.session, initial_session)
        finally:
            if client.session is not None:
                client.session.close()
            thread.join(timeout=5.0)

        self.assertEqual(result, {"result": "success", "msg": "", "id": 7})

    def test_exhausted_connection_error_with_retry_disabled_clears_session(self) -> None:
        server_settings_resp = _http_json_response(_SERVER_SETTINGS_BODY)

        def serve(srv: socket.socket) -> None:
            conn1, _ = srv.accept()
            _read_http_request(conn1)
            conn1.sendall(server_settings_resp)
            _read_http_request(conn1)
            _reset_and_close(conn1)

            conn2, _ = srv.accept()
            _read_http_request(conn2)
            _reset_and_close(conn2)

        port, thread = _start_loopback_server(serve)
        client = self._make_client(port, retry_on_errors=False)
        try:
            with self.assertRaises(requests.exceptions.ConnectionError):
                client.send_message(
                    {"type": "stream", "to": "general", "topic": "test", "content": "hello"}
                )
            self.assertIsNone(client.session)
        finally:
            if client.session is not None:
                client.session.close()
            thread.join(timeout=5.0)

    def test_is_stale_connection_error_classification(self) -> None:
        self.assertFalse(_is_stale_connection_error(None))
        self.assertFalse(_is_stale_connection_error(ConnectionResetError()))
        self.assertFalse(
            _is_stale_connection_error(
                ProtocolError("Connection aborted.", http.client.IncompleteRead(b"partial"))
            )
        )
        self.assertTrue(
            _is_stale_connection_error(
                ProtocolError(
                    "Connection aborted.",
                    http.client.RemoteDisconnected("Remote end closed connection without response"),
                )
            )
        )

        chained = ProtocolError("Connection aborted.")
        chained.__cause__ = ConnectionResetError()
        self.assertTrue(_is_stale_connection_error(chained))

    def test_stale_connection_retry_requires_reused_pool(self) -> None:
        retry = _StaleConnectionRetry(
            total=1,
            connect=0,
            read=False,
            redirect=False,
            status=0,
            other=0,
            allowed_methods=None,
            raise_on_status=False,
        )
        err = ProtocolError(
            "Connection aborted.",
            http.client.RemoteDisconnected("Remote end closed connection without response"),
        )
        fresh_pool = MagicMock(num_requests=1)
        with self.assertRaises(ProtocolError):
            retry.increment(method="POST", url="/api/v1/messages", error=err, _pool=fresh_pool)

        reused_pool = MagicMock(num_requests=2)
        next_retry = retry.increment(
            method="POST", url="/api/v1/messages", error=err, _pool=reused_pool
        )
        self.assertEqual(next_retry.total, 0)
        with self.assertRaises(ProtocolError):
            next_retry.increment(
                method="POST", url="/api/v1/messages", error=err, _pool=reused_pool
            )

    def test_keepalive_socket_options_fallback_and_proxy_manager(self) -> None:
        mock_sock = MagicMock()

        def fake_setsockopt(level: int, optname: int, value: int) -> None:
            if level == socket.IPPROTO_TCP:
                raise OSError("unsupported")

        mock_sock.setsockopt.side_effect = fake_setsockopt
        with patch("zulip.socket.socket", return_value=mock_sock):
            opts = _get_keepalive_socket_options()
        self.assertIn((socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1), opts)
        mock_sock.close.assert_called_once_with()

        with patch("zulip.socket.socket", side_effect=OSError("no socket")):
            fallback_opts = _get_keepalive_socket_options()
        self.assertEqual(fallback_opts, list(HTTPConnection.default_socket_options))

        adapter = _KeepAliveHTTPAdapter(
            socket_options=[(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)]
        )
        proxy_manager = adapter.proxy_manager_for("http://proxy.example.com:8080")
        self.assertEqual(
            proxy_manager.connection_pool_kw["socket_options"],
            [(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)],
        )
