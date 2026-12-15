"""Fail-closed checks for the experimental launcher.

Run from the repository root:

    python3 -m unittest discover -s launcher -p 'test_*.py'

These tests never start hermes, grok, or a network client outside loopback.
"""

from __future__ import annotations

import http.client
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import slip_launch  # noqa: E402

APPROVER = "approver@example.com"


class _FakeAcp:
    def __init__(self) -> None:
        self.responses: list[tuple[object, dict]] = []

    def respond(self, mid: object, result: dict) -> None:
        self.responses.append((mid, result))


def _permission(mid: object = 7) -> dict:
    return {
        "id": mid,
        "method": "session/request_permission",
        "params": {
            "sessionId": "session-1",
            "toolCall": {"title": "run a command", "toolCallId": "tool-1"},
            "options": [
                {"optionId": "allow-once", "name": "Allow once"},
                {"optionId": "deny", "name": "Deny"},
            ],
        },
    }


def _open_ask() -> tuple[_FakeAcp, slip_launch.ApprovalManager, str]:
    """A manager holding one open ask, and the id of that ask."""
    acp = _FakeAcp()
    manager = slip_launch.ApprovalManager(acp, True, "http://127.0.0.1:9")
    manager.escalate(_permission())
    return acp, manager, manager.pending()[0].ask_id


def _serve(manager: slip_launch.ApprovalManager, identity: slip_launch.Identity):
    """Start the listener on an ephemeral loopback port with its own policy."""
    server = ThreadingHTTPServer(("127.0.0.1", 0), slip_launch.BaseHTTPRequestHandler)
    port = server.server_address[1]
    hosts, origins = slip_launch.listener_policy("127.0.0.1", port)
    server.RequestHandlerClass = slip_launch.make_handler(manager, identity, hosts, origins)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, port


def _send(port: int, method: str, path: str, headers: dict[str, str] | None = None,
          body: bytes | None = None) -> tuple[int, str]:
    """One request with the Host header under the test's control."""
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    try:
        conn.putrequest(method, path, skip_host=True)
        for key, value in (headers or {}).items():
            conn.putheader(key, value)
        if body is not None:
            conn.putheader("Content-Length", str(len(body)))
        conn.endheaders(body)
        response = conn.getresponse()
        return response.status, response.read().decode("utf-8", "replace")
    finally:
        conn.close()


class HopTests(unittest.TestCase):
    def _sentinel(self) -> Path:
        sentinel = Path(os.environ.get("TMPDIR", "/tmp")) / f"slip-hop-{os.getpid()}-started"
        sentinel.unlink(missing_ok=True)
        return sentinel

    def _refusal_run(self, prompt: str, extra: list[str], sentinel: Path) -> int:
        return slip_launch.main(
            ["--caller", "grokbot", "--prompt", prompt, *extra, "--", sys.executable, "-c",
             f"open({str(sentinel)!r}, 'w').write('started')"]
        )

    def test_marker_at_limit_refuses_before_the_harness_starts(self) -> None:
        sentinel = self._sentinel()
        code = self._refusal_run("Slip-Hop: 1/1 from hermes\n\nreply again", ["--max-hops", "1"], sentinel)
        self.assertEqual(code, slip_launch.HOP_REFUSED)
        self.assertFalse(sentinel.exists(), "the harness command ran after a refused hop")

    def test_highest_marker_wins(self) -> None:
        text = "Slip-Hop: 1/1 from grokbot\n\nSlip-Hop: 2/3 from hermes\n"
        self.assertEqual(slip_launch.read_hop_marker(text), (2, 3, "hermes"))

    def test_limit_is_clamped_to_the_ceiling(self) -> None:
        ceiling = slip_launch.MAX_HOPS_CEILING
        self.assertEqual(slip_launch.hop_limit(0), (1, False))
        self.assertEqual(slip_launch.hop_limit(3), (3, False))
        self.assertEqual(slip_launch.hop_limit(ceiling), (ceiling, False))
        self.assertEqual(slip_launch.hop_limit(ceiling + 1), (ceiling, True))
        self.assertEqual(slip_launch.hop_limit(99), (ceiling, True))

    def test_max_hops_above_the_ceiling_refuses_a_marker_above_it(self) -> None:
        sentinel = self._sentinel()
        ceiling = slip_launch.MAX_HOPS_CEILING
        prompt = f"Slip-Hop: {ceiling + 1}/{ceiling + 1} from hermes\n\nreply again"
        code = self._refusal_run(prompt, ["--max-hops", "99"], sentinel)
        self.assertEqual(code, slip_launch.HOP_REFUSED)
        self.assertFalse(sentinel.exists(), "the harness command ran after a refused hop")

    def test_marker_at_the_ceiling_is_refused_even_when_the_user_asked(self) -> None:
        sentinel = self._sentinel()
        ceiling = slip_launch.MAX_HOPS_CEILING
        prompt = f"Slip-Hop: {ceiling}/{ceiling} from hermes\n\nreply again"
        code = self._refusal_run(prompt, ["--max-hops", str(ceiling), "--user-asked-hop"], sentinel)
        self.assertEqual(code, slip_launch.HOP_REFUSED)
        self.assertFalse(sentinel.exists(), "the harness command ran after a refused hop")


class ApprovalTests(unittest.TestCase):
    def test_no_decision_channel_cancels_at_once(self) -> None:
        acp = _FakeAcp()
        manager = slip_launch.ApprovalManager(acp, False, "http://127.0.0.1")
        manager.escalate(_permission())
        self.assertEqual(acp.responses, [(7, {"outcome": {"outcome": "cancelled"}})])

    def test_option_the_harness_did_not_offer_stays_open(self) -> None:
        acp = _FakeAcp()
        manager = slip_launch.ApprovalManager(acp, True, "http://127.0.0.1:9")
        manager.escalate(_permission())
        ask_id = manager.pending()[0].ask_id
        status, _message = manager.decide(ask_id, "allow-always")
        self.assertEqual(status, 400)
        self.assertEqual(acp.responses, [])
        self.assertIsNone(manager.get(ask_id).decided)
        status, _message = manager.decide(ask_id, "deny")
        self.assertEqual(status, 200)
        self.assertEqual(
            acp.responses,
            [(7, {"outcome": {"outcome": "selected", "optionId": "deny"}})],
        )

    def test_second_answer_to_a_decided_ask_is_refused(self) -> None:
        acp, manager, ask_id = _open_ask()
        self.assertEqual(manager.decide(ask_id, "deny")[0], 200)
        self.assertEqual(manager.decide(ask_id, "allow-once")[0], 409)
        self.assertEqual(len(acp.responses), 1, "the harness received two answers for one request")

    def test_an_answer_already_in_flight_is_refused(self) -> None:
        # A second post that lands while the first answer is still on its way
        # to the harness must not answer it a second time.
        seen: dict[str, object] = {}

        class _ReentrantAcp(_FakeAcp):
            def respond(self, mid: object, result: dict) -> None:
                super().respond(mid, result)
                if "inner" not in seen:
                    seen["inner"] = seen["manager"].decide(seen["ask_id"], "allow-once")

        acp = _ReentrantAcp()
        manager = slip_launch.ApprovalManager(acp, True, "http://127.0.0.1:9")
        manager.escalate(_permission())
        seen["manager"] = manager
        seen["ask_id"] = manager.pending()[0].ask_id
        self.assertEqual(manager.decide(seen["ask_id"], "deny")[0], 200)
        self.assertEqual(seen["inner"][0], 409)
        self.assertEqual(len(acp.responses), 1, "the harness received two answers for one request")

    def test_request_with_no_approver_identity_is_refused(self) -> None:
        acp, manager, ask_id = _open_ask()
        identity = slip_launch.Identity(APPROVER, None)
        server, port = _serve(manager, identity)
        try:
            for method, path in (("GET", f"/ask/{ask_id}"), ("POST", f"/decide/{ask_id}")):
                request = urllib.request.Request(
                    f"http://127.0.0.1:{port}{path}",
                    data=b"optionId=allow-once" if method == "POST" else None,
                    method=method,
                )
                with self.assertRaises(urllib.error.HTTPError) as caught:
                    urllib.request.urlopen(request, timeout=5)
                self.assertEqual(caught.exception.code, 403)
                caught.exception.close()
            self.assertEqual(acp.responses, [])
            self.assertIsNone(manager.get(ask_id).decided)
        finally:
            server.shutdown()
            server.server_close()


class ListenerGuardTests(unittest.TestCase):
    def test_host_for_another_name_is_refused(self) -> None:
        acp, manager, ask_id = _open_ask()
        server, port = _serve(manager, slip_launch.Identity(APPROVER, None))
        try:
            for method, path in (("GET", "/pending"), ("GET", f"/ask/{ask_id}"), ("POST", f"/decide/{ask_id}")):
                status, _body = _send(
                    port, method, path,
                    {"Host": "rebind.example", slip_launch.IDENTITY_HEADER: APPROVER},
                    b"optionId=allow-once" if method == "POST" else None,
                )
                self.assertEqual(status, 403, f"{method} {path} was served under a foreign Host")
            self.assertEqual(acp.responses, [])
            self.assertIsNone(manager.get(ask_id).decided)
        finally:
            server.shutdown()
            server.server_close()

    def test_healthz_is_refused_under_a_foreign_host(self) -> None:
        _acp, manager, _ask_id = _open_ask()
        server, port = _serve(manager, slip_launch.Identity(APPROVER, None))
        try:
            self.assertEqual(_send(port, "GET", "/healthz", {"Host": "rebind.example"})[0], 403)
            self.assertEqual(_send(port, "GET", "/healthz", {"Host": f"127.0.0.1:{port}"})[0], 200)
        finally:
            server.shutdown()
            server.server_close()

    def test_cross_site_origin_is_refused(self) -> None:
        acp, manager, ask_id = _open_ask()
        server, port = _serve(manager, slip_launch.Identity(APPROVER, None))
        try:
            for method, path in (("GET", "/pending"), ("GET", f"/ask/{ask_id}"), ("POST", f"/decide/{ask_id}")):
                status, _body = _send(
                    port, method, path,
                    {"Host": f"127.0.0.1:{port}", "Origin": "https://evil.example",
                     slip_launch.IDENTITY_HEADER: APPROVER},
                    b"optionId=allow-once" if method == "POST" else None,
                )
                self.assertEqual(status, 403, f"{method} {path} was served to a cross-site Origin")
            self.assertEqual(acp.responses, [])
            self.assertIsNone(manager.get(ask_id).decided)
        finally:
            server.shutdown()
            server.server_close()

    def test_approver_on_the_listener_origin_is_recorded(self) -> None:
        acp, manager, ask_id = _open_ask()
        server, port = _serve(manager, slip_launch.Identity(APPROVER, None))
        try:
            status, body = _send(
                port, "POST", f"/decide/{ask_id}",
                {"Host": f"127.0.0.1:{port}", "Origin": f"http://127.0.0.1:{port}",
                 slip_launch.IDENTITY_HEADER: APPROVER, "Content-Type": "application/x-www-form-urlencoded"},
                b"optionId=allow-once",
            )
            self.assertEqual(status, 200, body)
            self.assertEqual(acp.responses, [(7, {"outcome": {"outcome": "selected", "optionId": "allow-once"}})])
            self.assertEqual(manager.get(ask_id).decided, "allow-once")
        finally:
            server.shutdown()
            server.server_close()

    def test_client_with_no_origin_is_answered_on_identity(self) -> None:
        acp, manager, ask_id = _open_ask()
        server, port = _serve(manager, slip_launch.Identity(APPROVER, None))
        try:
            status, body = _send(
                port, "POST", f"/decide/{ask_id}",
                {"Host": f"127.0.0.1:{port}", slip_launch.IDENTITY_HEADER: APPROVER,
                 "Content-Type": "application/x-www-form-urlencoded"},
                b"optionId=deny",
            )
            self.assertEqual(status, 200, body)
            self.assertEqual(acp.responses, [(7, {"outcome": {"outcome": "selected", "optionId": "deny"}})])
        finally:
            server.shutdown()
            server.server_close()

    def test_rehearsal_still_needs_a_host_this_listener_serves(self) -> None:
        _acp, manager, ask_id = _open_ask()
        server, port = _serve(manager, slip_launch.Identity(APPROVER, APPROVER))
        try:
            self.assertEqual(_send(port, "GET", f"/ask/{ask_id}", {"Host": "rebind.example"})[0], 403)
            self.assertEqual(_send(port, "GET", f"/ask/{ask_id}", {"Host": f"127.0.0.1:{port}"})[0], 200)
        finally:
            server.shutdown()
            server.server_close()

    def test_a_named_proxy_host_and_origin_are_served(self) -> None:
        _acp, manager, ask_id = _open_ask()
        server = ThreadingHTTPServer(("127.0.0.1", 0), slip_launch.BaseHTTPRequestHandler)
        port = server.server_address[1]
        hosts, origins = slip_launch.listener_policy(
            "127.0.0.1", port, extra_hosts=["slip.example"], extra_origins=["https://slip.example"]
        )
        server.RequestHandlerClass = slip_launch.make_handler(
            manager, slip_launch.Identity(APPROVER, None), hosts, origins
        )
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            self.assertEqual(
                _send(port, "GET", f"/ask/{ask_id}",
                      {"Host": "slip.example", "Origin": "https://slip.example",
                       slip_launch.IDENTITY_HEADER: APPROVER})[0],
                200,
            )
            self.assertEqual(
                _send(port, "GET", f"/ask/{ask_id}",
                      {"Host": "slip.example", "Origin": "https://other.example",
                       slip_launch.IDENTITY_HEADER: APPROVER})[0],
                403,
            )
        finally:
            server.shutdown()
            server.server_close()


class ListenerTests(unittest.TestCase):
    def test_default_port_is_not_the_desktop_login_callback(self) -> None:
        self.assertEqual(slip_launch.DEFAULT_BIND, "127.0.0.1")
        self.assertEqual(slip_launch.DEFAULT_PORT, 9473)
        self.assertNotEqual(slip_launch.DEFAULT_PORT, 8787)


if __name__ == "__main__":
    unittest.main()
