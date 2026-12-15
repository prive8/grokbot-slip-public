#!/usr/bin/env python3
"""Harness-agnostic ACP launcher with human tool approval.

Starts one harness command on stdio, speaks Agent Client Protocol v1, sends one
slice as a prompt, and never answers a tool approval itself. Every
``session/request_permission`` is shown to the user on a decision page, and the
answer is the ``optionId`` the user chose, out of the options the harness
offered.

The decision listener binds to loopback. It does not start Tailscale, and
Tailscale is not required for this process. The approver is identified by the
``Tailscale-User-Login`` header when a later decision publishes the listener
with Tailscale Serve. There is no shared secret and no token in the request.
A request without an approver identity is refused. Do not pass ``--rehearsal-login``
on a listener that is reachable beyond this machine.

A slice may carry a hop marker, ``Slip-Hop: <n>/<max> from <caller>``, on a line of its own.
The launcher stamps one on every slice it sends, and refuses to start at all when the slice
already carries a marker at or above the limit, so a reply cannot hop back by itself.

Fail closed, in this order:

- no decision channel, or the ask cannot be delivered: answer ``cancelled`` at once
- a request whose ``Host`` is not a name this listener serves: refused
- a request whose ``Origin`` is present and not one this listener serves: refused
- a request with no identity, or an identity that is not the approver: refused
- an answer that is not one of the offered option ids: refused, ask stays open
- a second answer to an ask that is already being answered: refused
- no answer inside the harness's own window: nothing is sent, so the harness
  times out and the user sees a timeout rather than a denial

The ``Host`` rule stops a page that rebinds its own domain to loopback. A
browser sends ``Origin`` on a post, so the ``Origin`` rule stops a cross-site
post from another page reaching the decide endpoint. A request with no
``Origin`` header is answered on its identity alone. ``--max-hops`` is clamped
to at most 8 hops, and a slice that already carries a marker at the ceiling is
refused even with ``--user-asked-hop``.

Standard library only.
"""

from __future__ import annotations

import argparse
import email.header
import html
import json
import os
import re
import secrets
import subprocess
import sys
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PROTOCOL_VERSION = 1
CLIENT_INFO = {"name": "grokbot-slip-launcher", "title": "grokbot-slip launcher", "version": "0.1.0"}
# No filesystem capabilities. Every file change goes through the harness's own
# tools, so it passes the harness's own approval gate. This launcher never reads
# or writes a file on the harness's behalf.
CLIENT_CAPABILITIES = {"fs": {"readTextFile": False, "writeTextFile": False}}

IDENTITY_HEADER = "Tailscale-User-Login"
ALLOWLIST_ENV = "SLIP_APPROVER_LOGIN"
LOOPBACK = ("127.0.0.1", "::1")
# 8787 is the Grok Bot desktop app's loopback login callback. Do not bind there.
DEFAULT_BIND = "127.0.0.1"
DEFAULT_PORT = 9473
# A ceiling on hops, so a caller cannot ask for an unbounded chain.
MAX_HOPS_CEILING = 8

# A hop marker travels inside the slice, so the called side can see it.
HOP_MARKER = re.compile(r"^Slip-Hop:\s*(\d+)\s*/\s*(\d+)\s+from\s+(\S+)\s*$", re.MULTILINE)
HOP_REFUSED = 3


def read_hop_marker(text: str) -> tuple[int, int, str] | None:
    """Return the highest (hops, limit, origin) the slice already carries, or None."""
    found = HOP_MARKER.findall(text)
    if not found:
        return None
    return max(((int(a), int(b), c) for a, b, c in found), key=lambda t: t[0])


def stamp_hop_marker(text: str, hops: int, limit: int, caller: str) -> str:
    return f"Slip-Hop: {hops}/{limit} from {caller}\n\n{text}"


def hop_limit(max_hops: int) -> tuple[int, bool]:
    """Clamp --max-hops into 1..MAX_HOPS_CEILING. Returns (limit, was_clamped)."""
    limit = max(1, max_hops)
    if limit > MAX_HOPS_CEILING:
        return MAX_HOPS_CEILING, True
    return limit, False


def log(message: str) -> None:
    print(f"[slip] {message}", file=sys.stderr, flush=True)


# --------------------------------------------------------------------------- transcript


class Transcript:
    """Append-only JSONL record of every message in and out. Optional."""

    def __init__(self, path: str | None) -> None:
        self._lock = threading.Lock()
        self._fh = None
        if path:
            parent = os.path.dirname(os.path.abspath(path))
            os.makedirs(parent, exist_ok=True)
            self._fh = open(path, "a", encoding="utf-8")

    def write(self, direction: str, payload: object) -> None:
        if self._fh is None:
            return
        line = json.dumps({"t": round(time.time(), 3), "dir": direction, "msg": payload}, ensure_ascii=False)
        with self._lock:
            self._fh.write(line + "\n")
            self._fh.flush()

    def close(self) -> None:
        if self._fh is not None:
            self._fh.close()
            self._fh = None


# --------------------------------------------------------------------------- transport


class _Slot:
    def __init__(self) -> None:
        self.event = threading.Event()
        self.result: object = None
        self.error: object = None

    def settle(self, msg: dict) -> None:
        if "error" in msg:
            self.error = msg.get("error")
        else:
            self.result = msg.get("result")
        self.event.set()


class AcpStdio:
    """Newline-delimited JSON-RPC 2.0 over a child process's stdin and stdout.

    The reader thread never blocks on a person. A server-to-client request is
    handed to ``on_request`` and answered later, from whichever thread holds the
    decision, so an approval can arrive while the prompt call is still open.
    """

    def __init__(self, command: list[str], cwd: str, transcript: Transcript, on_notification) -> None:
        self._command = command
        self._cwd = cwd
        self._transcript = transcript
        self._on_notification = on_notification
        self._on_request = None

        self._lock = threading.Lock()
        self._write_lock = threading.Lock()
        self._pending: dict[object, _Slot] = {}
        self._next = 0
        self._proc: subprocess.Popen[str] | None = None
        self._stderr_tail: list[str] = []

    def set_request_handler(self, handler) -> None:
        """Set before start(). Called from the reader thread, and must return promptly."""
        self._on_request = handler

    def start(self) -> None:
        self._proc = subprocess.Popen(
            self._command, cwd=self._cwd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, encoding="utf-8", errors="replace", bufsize=1,
        )
        threading.Thread(target=self._read_stdout, daemon=True).start()
        threading.Thread(target=self._read_stderr, daemon=True).start()

    @property
    def alive(self) -> bool:
        return self._proc is not None and self._proc.poll() is None

    @property
    def stderr_tail(self) -> str:
        return "\n".join(self._stderr_tail[-20:]).strip()

    def _read_stdout(self) -> None:
        assert self._proc and self._proc.stdout
        for line in self._proc.stdout:
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except json.JSONDecodeError:
                log(f"non-JSON line from harness ignored: {line[:200]!r}")
                continue
            self._transcript.write("in", msg)
            self._route(msg)

    def _read_stderr(self) -> None:
        assert self._proc and self._proc.stderr
        for line in self._proc.stderr:
            self._stderr_tail.append(line.rstrip())
            del self._stderr_tail[:-200]

    def _route(self, msg: dict) -> None:
        if "method" in msg:
            if "id" in msg:
                if self._on_request is None:
                    self.respond_error(msg.get("id"), -32601, "no request handler installed")
                else:
                    self._on_request(msg)  # must return promptly
            else:
                self._on_notification(msg)
            return
        with self._lock:
            slot = self._pending.pop(msg.get("id"), None)
        if slot is not None:
            slot.settle(msg)

    def _send(self, payload: dict) -> None:
        if not self.alive:
            raise RuntimeError("harness process is not running")
        self._transcript.write("out", payload)
        line = json.dumps(payload, ensure_ascii=False)
        with self._write_lock:
            assert self._proc and self._proc.stdin
            self._proc.stdin.write(line + "\n")
            self._proc.stdin.flush()

    def request(self, method: str, params: dict, timeout: float) -> object:
        with self._lock:
            self._next += 1
            mid = self._next
            slot = _Slot()
            self._pending[mid] = slot
        self._send({"jsonrpc": "2.0", "id": mid, "method": method, "params": params})
        if not slot.event.wait(timeout):
            with self._lock:
                self._pending.pop(mid, None)
            raise TimeoutError(f"no response to {method} within {timeout:g}s")
        if slot.error is not None:
            raise RuntimeError(f"{method} failed: {json.dumps(slot.error, ensure_ascii=False)}")
        return slot.result

    def respond(self, mid: object, result: dict) -> None:
        self._send({"jsonrpc": "2.0", "id": mid, "result": result})

    def respond_error(self, mid: object, code: int, message: str) -> None:
        self._send({"jsonrpc": "2.0", "id": mid, "error": {"code": code, "message": message}})

    def close(self) -> None:
        if self._proc is None:
            return
        try:
            if self._proc.stdin:
                self._proc.stdin.close()
        except OSError:
            pass
        try:
            self._proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            self._proc.kill()


# --------------------------------------------------------------------------- approvals


class Ask:
    """One pending ``session/request_permission``, kept until the harness gives up."""

    def __init__(self, ask_id: str, mid: object, params: dict) -> None:
        self.ask_id = ask_id
        self.mid = mid
        self.session_id = str(params.get("sessionId") or "")
        self.tool_call = params.get("toolCall") or {}
        self.options = [o for o in (params.get("options") or []) if isinstance(o, dict)]
        self.option_ids = [str(o.get("optionId")) for o in self.options if o.get("optionId") is not None]
        self.created = time.time()
        self.decided: str | None = None
        self.stale = False
        self.claiming = False

    def title(self) -> str:
        return str(self.tool_call.get("title") or self.tool_call.get("toolCallId") or "tool call")

    def detail(self) -> str:
        """The command or diff text the harness attached, for the user to read."""
        parts: list[str] = []
        for block in self.tool_call.get("content") or []:
            if not isinstance(block, dict):
                continue
            inner = block.get("content") if isinstance(block.get("content"), dict) else block
            text = inner.get("text") if isinstance(inner, dict) else None
            if text:
                parts.append(str(text))
        raw = self.tool_call.get("rawInput")
        if raw:
            parts.append(json.dumps(raw, ensure_ascii=False, indent=2))
        return "\n".join(parts).strip()


class ApprovalManager:
    """Escalates asks, and answers them only with an option id the harness offered."""

    def __init__(self, acp: AcpStdio, channel_ready: bool, base_url: str) -> None:
        self.acp = acp
        self.channel_ready = channel_ready
        self.base_url = base_url
        self._lock = threading.Lock()
        self._asks: dict[str, Ask] = {}

    # called from the reader thread: must not block
    def escalate(self, msg: dict) -> None:
        mid = msg.get("id")
        params = msg.get("params") or {}
        options = params.get("options") or []
        if not self.channel_ready:
            log("permission request arrived with no decision channel: denying at once")
            self._deny(mid)
            return
        if not options:
            log("permission request offered no options: denying at once")
            self._deny(mid)
            return
        ask = Ask(secrets.token_urlsafe(12), mid, params)
        with self._lock:
            self._asks[ask.ask_id] = ask
        log(f"approval needed: {ask.title()}")
        log(f"  decide at {self.base_url}/ask/{ask.ask_id}")
        log(f"  options: {', '.join(ask.option_ids)}")

    def _deny(self, mid: object) -> None:
        try:
            self.acp.respond(mid, {"outcome": {"outcome": "cancelled"}})
        except Exception as exc:  # the harness is gone; nothing left to answer
            log(f"could not send denial: {exc}")

    def get(self, ask_id: str) -> Ask | None:
        with self._lock:
            return self._asks.get(ask_id)

    def pending(self) -> list[Ask]:
        with self._lock:
            return sorted(self._asks.values(), key=lambda a: a.created)

    def decide(self, ask_id: str, option_id: str) -> tuple[int, str]:
        with self._lock:
            ask = self._asks.get(ask_id)
            if ask is None:
                return 404, "no such ask"
            if ask.stale:
                return 409, "this ask is closed"
            if ask.decided is not None:
                return 409, "this ask was already answered"
            if ask.claiming:
                # Another answer is already on its way to the harness. The
                # harness must receive one answer per request, so this one is
                # refused instead of racing it.
                return 409, "this ask is already being answered"
            if option_id not in ask.option_ids:
                # Never forward an id the harness did not offer. The ask stays open.
                return 400, "not one of the offered options"
            # Claim it inside the lock, so two posts cannot both answer.
            ask.claiming = True
        try:
            self.acp.respond(ask.mid, {"outcome": {"outcome": "selected", "optionId": option_id}})
        except Exception as exc:
            with self._lock:
                ask.claiming = False  # the ask stays open
            return 502, f"could not reach the harness: {exc}"
        with self._lock:
            ask.decided = option_id
            ask.claiming = False
        log(f"answered {ask.title()} with {option_id}")
        return 200, "recorded"

    def mark_all_stale(self) -> None:
        """The turn is over, so any ask still open can no longer be answered."""
        with self._lock:
            for ask in self._asks.values():
                ask.stale = True


# --------------------------------------------------------------------------- listener


class Identity:
    def __init__(self, approver: str, rehearsal_login: str | None) -> None:
        self.approver = approver
        self.rehearsal_login = rehearsal_login


def decode_header_value(raw: str) -> str:
    """Serve may RFC2047 Q-encode a non-ASCII identity value."""
    try:
        parts = email.header.decode_header(raw)
    except Exception:
        return raw.strip()
    out: list[str] = []
    for chunk, encoding in parts:
        if isinstance(chunk, bytes):
            out.append(chunk.decode(encoding or "utf-8", "replace"))
        else:
            out.append(chunk)
    return "".join(out).strip()


def listener_policy(bind: str, port: int, extra_hosts=(), extra_origins=()) -> tuple[set[str], set[str]]:
    """The Host and Origin values this listener answers to.

    The listener serves its own bind address and the loopback names. Any other
    name, including one a reverse proxy in front of it serves, has to be named
    with ``--allowed-host`` or ``--allowed-origin``. An unnamed name is refused.
    """
    own = {f"{bind}:{port}", f"127.0.0.1:{port}", f"localhost:{port}", f"[::1]:{port}"}
    hosts = set(own)
    hosts.update(h.strip().lower() for h in extra_hosts if h and h.strip())
    # Only the listener's own names derive an origin. A name added for a proxy
    # does not, so a proxied page has to name its origin, scheme included.
    origins = {f"http://{h}" for h in own}
    origins.update(o.strip().lower().rstrip("/") for o in extra_origins if o and o.strip())
    return hosts, origins


def make_handler(manager: ApprovalManager, identity: Identity, allowed_hosts: set[str], allowed_origins: set[str]):
    class Handler(BaseHTTPRequestHandler):
        server_version = "slip-launcher"

        def log_message(self, format: str, *args) -> None:  # keep stderr for our own lines
            return

        def _send(self, status: int, body: str, content_type: str = "text/html; charset=utf-8") -> None:
            data = body.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def _host_ok(self) -> bool:
            host = (self.headers.get("Host") or "").strip().lower()
            if host in allowed_hosts:
                return True
            log(f"refused {self.path}: Host {host!r} is not a name this listener serves")
            return False

        def _origin_ok(self) -> bool:
            origin = (self.headers.get("Origin") or "").strip().lower().rstrip("/")
            if not origin:
                return True  # no Origin header: identity alone decides
            if origin in allowed_origins:
                return True
            log(f"refused {self.path}: Origin {origin!r} is not served here")
            return False

        def _identity(self) -> str:
            raw = self.headers.get(IDENTITY_HEADER)
            if raw:
                return decode_header_value(raw)
            if identity.rehearsal_login and self.client_address[0] in LOOPBACK:
                return identity.rehearsal_login
            return ""

        def _authorized(self) -> bool:
            who = self._identity()
            if not who:
                log(f"refused {self.path}: no {IDENTITY_HEADER} header")
                return False
            if who != identity.approver:
                log(f"refused {self.path}: {who!r} is not the approver")
                return False
            return True

        def do_GET(self) -> None:
            path = urllib.parse.urlparse(self.path).path
            if not self._host_ok() or not self._origin_ok():
                self._send(403, "<h1>Refused</h1><p>This listener does not serve that request.</p>")
                return
            if path == "/healthz":
                self._send(200, '{"ok": true}', "application/json")
                return
            if not self._authorized():
                self._send(403, "<h1>Refused</h1><p>No approver identity on this request.</p>")
                return
            if path == "/pending":
                body = json.dumps(
                    [{"id": a.ask_id, "title": a.title(), "created": round(a.created, 3),
                      "stale": a.stale, "decided": a.decided, "options": a.option_ids}
                     for a in manager.pending()],
                    ensure_ascii=False,
                )
                self._send(200, body, "application/json")
                return
            if path.startswith("/ask/"):
                ask = manager.get(path[len("/ask/"):])
                if ask is None:
                    self._send(404, "<h1>No such ask</h1>")
                    return
                self._send(200, self._render(ask))
                return
            self._send(404, "<h1>Not found</h1>")

        def do_POST(self) -> None:
            path = urllib.parse.urlparse(self.path).path
            if not self._host_ok() or not self._origin_ok():
                self._send(403, "<h1>Refused</h1><p>This listener does not serve that request.</p>")
                return
            if not self._authorized():
                self._send(403, "<h1>Refused</h1><p>No approver identity on this request.</p>")
                return
            if not path.startswith("/decide/"):
                self._send(404, "<h1>Not found</h1>")
                return
            length = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(length).decode("utf-8", "replace")
            if "application/json" in (self.headers.get("Content-Type") or ""):
                try:
                    option_id = str(json.loads(raw or "{}").get("optionId") or "")
                except json.JSONDecodeError:
                    self._send(400, "<h1>Bad request</h1>")
                    return
            else:
                option_id = urllib.parse.parse_qs(raw).get("optionId", [""])[0]
            status, message = manager.decide(path[len("/decide/"):], option_id)
            self._send(status, f"<h1>{html.escape(message)}</h1><p><a href=\"/\">Back</a></p>")

        @staticmethod
        def _render(ask: Ask) -> str:
            buttons = "\n".join(
                f'<button name="optionId" value="{html.escape(str(o.get("optionId")))}">'
                f'{html.escape(str(o.get("name") or o.get("optionId")))}</button>'
                for o in ask.options
            )
            state = "closed" if ask.stale else ("answered: " + ask.decided if ask.decided else "waiting")
            return f"""<!doctype html>
<html><head><meta charset="utf-8"><title>Tool approval</title>
<style>body{{font-family:system-ui,sans-serif;max-width:52rem;margin:2rem auto;padding:0 1rem}}
pre{{background:#f4f4f5;padding:1rem;overflow:auto;white-space:pre-wrap;word-break:break-word}}
button{{font-size:1rem;margin:0 .5rem .5rem 0;padding:.5rem 1rem}}</style></head>
<body>
<h1>Tool approval</h1>
<p><strong>{html.escape(ask.title())}</strong></p>
<p>state: {html.escape(state)} &middot; session: {html.escape(ask.session_id)}</p>
<pre>{html.escape(ask.detail() or "(the harness attached no text)")}</pre>
<form method="post" action="/decide/{html.escape(ask.ask_id)}">
{buttons}
</form>
<p>The harness offered exactly these options. The launcher returns the option id you pick, and nothing else.</p>
</body></html>"""

    return Handler


# --------------------------------------------------------------------------- main


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Run one slice on a harness over ACP, with human tool approval.")
    parser.add_argument("--cwd", default=".", help="working directory for the harness session")
    parser.add_argument("--slice", help="path to a file holding the slice text to send as the prompt")
    parser.add_argument("--prompt", help="slice text, instead of --slice")
    parser.add_argument("--bind", default=DEFAULT_BIND, help="decision listener bind address")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="decision listener port")
    parser.add_argument("--timeout", type=float, default=900.0, help="seconds to wait for each of our own requests")
    parser.add_argument("--transcript", help="append a JSONL record of every message to this path")
    parser.add_argument("--rehearsal-login", help="rehearsal only: treat loopback requests as this identity")
    parser.add_argument("--caller", required=True, help="the calling harness: grokbot, grok-build, hermes, openclaw")
    parser.add_argument("--max-hops", type=int, default=1, help=f"hops allowed in one turn (default 1, ceiling {MAX_HOPS_CEILING})")
    parser.add_argument("--allowed-host", action="append", default=[],
                        help="an extra Host value to serve, for a reverse proxy in front of this listener")
    parser.add_argument("--allowed-origin", action="append", default=[],
                        help="an extra Origin value to serve, for a page a reverse proxy serves")
    parser.add_argument("--user-asked-hop", action="store_true", help="the user asked for another hop")
    parser.add_argument("command", nargs=argparse.REMAINDER, help="-- then the harness command, e.g. hermes acp")
    args = parser.parse_args(argv)

    command = list(args.command)
    if command and command[0] == "--":
        command = command[1:]
    if not command:
        parser.error("no harness command given; put it after --")
    if bool(args.slice) == bool(args.prompt):
        parser.error("give exactly one of --slice or --prompt")
    slice_text = args.prompt if args.prompt is not None else open(args.slice, encoding="utf-8").read()

    marker = read_hop_marker(slice_text)
    hops_used = marker[0] if marker else 0
    limit, clamped = hop_limit(args.max_hops)
    if clamped:
        log(f"--max-hops {args.max_hops} is above the ceiling {MAX_HOPS_CEILING}; using {MAX_HOPS_CEILING}")
    if marker and hops_used >= limit and not args.user_asked_hop:
        log(f"hop refused: the slice already carries 'Slip-Hop: {marker[0]}/{marker[1]} from {marker[2]}', "
            f"and the limit is {limit}")
        log("nothing was started. If the user asked for another hop, pass --user-asked-hop.")
        return HOP_REFUSED
    if marker and args.user_asked_hop:
        limit = max(limit, hops_used + 1)
        if limit > MAX_HOPS_CEILING:
            log(f"hop refused: the slice already carries 'Slip-Hop: {marker[0]}/{marker[1]} from {marker[2]}', "
                f"and {MAX_HOPS_CEILING} hops is the ceiling even when the user asked for another")
            log("nothing was started.")
            return HOP_REFUSED
        log(f"the user asked for another hop: limit raised to {limit}")
    slice_text = stamp_hop_marker(slice_text, hops_used + 1, limit, args.caller)
    log(f"hop {hops_used + 1}/{limit} from {args.caller}")

    approver = os.environ.get(ALLOWLIST_ENV, "").strip()
    rehearsal = (args.rehearsal_login or "").strip() or None
    if rehearsal and args.bind not in LOOPBACK:
        parser.error("--rehearsal-login only works when --bind is a loopback address")

    transcript = Transcript(args.transcript)
    channel_ready = bool(approver or rehearsal)
    text_parts: list[str] = []

    def on_notification(msg: dict) -> None:
        update = (msg.get("params") or {}).get("update") or {}
        if not isinstance(update, dict):
            return
        if update.get("sessionUpdate") == "agent_message_chunk":
            content = update.get("content")
            if isinstance(content, dict) and content.get("text"):
                text_parts.append(str(content["text"]))

    acp = AcpStdio(command, args.cwd, transcript, on_notification)
    manager: ApprovalManager | None = None
    server: ThreadingHTTPServer | None = None

    if channel_ready:
        identity = Identity(approver or rehearsal or "", rehearsal)
        server = ThreadingHTTPServer((args.bind, args.port), BaseHTTPRequestHandler)
        port = server.server_address[1]
        base_url = f"http://{args.bind}:{port}"
        manager = ApprovalManager(acp, True, base_url)
        hosts, origins = listener_policy(args.bind, port, args.allowed_host, args.allowed_origin)
        server.RequestHandlerClass = make_handler(manager, identity, hosts, origins)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        if rehearsal:
            log(f"REHEARSAL: loopback requests are treated as {rehearsal!r}; do not run this on a real channel")
        log(f"decision listener: {base_url}/healthz ; an open ask is at {base_url}/ask/<id>")
        log(f"serving Host: {', '.join(sorted(hosts))}")
        log("this listener stays on loopback. Tailscale is not started.")
    else:
        log(f"no {ALLOWLIST_ENV} and no --rehearsal-login: no decision channel, every ask will be denied at once")

    def on_request(msg: dict) -> None:
        method = msg.get("method")
        if method == "session/request_permission":
            if manager is None:
                log("permission request arrived with no decision channel: denying at once")
                try:
                    acp.respond(msg.get("id"), {"outcome": {"outcome": "cancelled"}})
                except Exception as exc:
                    log(f"could not send denial: {exc}")
                return
            manager.escalate(msg)
            return
        log(f"unsupported client method {method!r}: refusing")
        try:
            acp.respond_error(msg.get("id"), -32601, f"{method} is not supported by this launcher")
        except Exception as exc:
            log(f"could not refuse {method}: {exc}")

    acp.set_request_handler(on_request)

    try:
        acp.start()
        acp.request("initialize", {
            "protocolVersion": PROTOCOL_VERSION,
            "clientCapabilities": CLIENT_CAPABILITIES,
            "clientInfo": CLIENT_INFO,
        }, args.timeout)
        session = acp.request("session/new", {"cwd": os.path.abspath(args.cwd), "mcpServers": []}, args.timeout) or {}
        session_id = str(session.get("sessionId") or "").strip() if isinstance(session, dict) else ""
        if not session_id:
            log("harness did not return a sessionId")
            return 1
        log(f"session {session_id}")
        result = acp.request(
            "session/prompt",
            {"sessionId": session_id, "prompt": [{"type": "text", "text": slice_text}]},
            args.timeout,
        )
        if manager is not None:
            manager.mark_all_stale()
        stop_reason = result.get("stopReason") if isinstance(result, dict) else None
        log(f"stop reason: {stop_reason}")
        print("".join(text_parts))
        return 0
    except Exception as exc:
        log(f"failed: {exc}")
        if acp.stderr_tail:
            log("harness stderr tail:\n" + acp.stderr_tail)
        return 1
    finally:
        if manager is not None:
            manager.mark_all_stale()
        acp.close()
        if server is not None:
            server.shutdown()
        transcript.close()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
