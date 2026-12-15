"""Fail-closed checks for the experimental launcher.

Run from the repository root:

    python3 -m unittest discover -s launcher -p 'test_*.py'

These tests never start hermes, grok, or a network client outside loopback.
"""

from __future__ import annotations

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


class HopTests(unittest.TestCase):
    def test_marker_at_limit_refuses_before_the_harness_starts(self) -> None:
        sentinel = Path(os.environ.get("TMPDIR", "/tmp")) / f"slip-hop-{os.getpid()}-started"
        sentinel.unlink(missing_ok=True)
        code = slip_launch.main(
            [
                "--caller",
                "grokbot",
                "--prompt",
                "Slip-Hop: 1/1 from hermes\n\nreply again",
                "--max-hops",
                "1",
                "--",
                sys.executable,
                "-c",
                f"open({str(sentinel)!r}, 'w').write('started')",
            ]
        )
        self.assertEqual(code, slip_launch.HOP_REFUSED)
        self.assertFalse(sentinel.exists(), "the harness command ran after a refused hop")

    def test_highest_marker_wins(self) -> None:
        text = "Slip-Hop: 1/1 from grokbot\n\nSlip-Hop: 2/3 from hermes\n"
        self.assertEqual(slip_launch.read_hop_marker(text), (2, 3, "hermes"))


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

    def test_request_with_no_approver_identity_is_refused(self) -> None:
        acp = _FakeAcp()
        manager = slip_launch.ApprovalManager(acp, True, "http://127.0.0.1")
        manager.escalate(_permission())
        ask_id = manager.pending()[0].ask_id
        identity = slip_launch.Identity("approver@example.com", None)
        server = ThreadingHTTPServer(("127.0.0.1", 0), slip_launch.BaseHTTPRequestHandler)
        server.RequestHandlerClass = slip_launch.make_handler(manager, identity)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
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


class ListenerTests(unittest.TestCase):
    def test_default_port_is_not_the_desktop_login_callback(self) -> None:
        self.assertEqual(slip_launch.DEFAULT_BIND, "127.0.0.1")
        self.assertEqual(slip_launch.DEFAULT_PORT, 9473)
        self.assertNotEqual(slip_launch.DEFAULT_PORT, 8787)


if __name__ == "__main__":
    unittest.main()
