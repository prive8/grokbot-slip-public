#!/usr/bin/env python3
"""Grok Build slip guards.

This skill is not installed. Do not copy this directory into the live Grok
Build skills folder until a tool-using spike has a transcript.

Grok Build is the called harness. These checks read a slice, keep work inside
the paths it may touch, refuse a second hop, and refuse the flags and commands
the contract forbids. They do not start a live harness, do not answer a tool
approval, and do not name a model.

Standard library only.
"""

from __future__ import annotations

import argparse
import os
import re
import shlex
import sys
from dataclasses import dataclass

# Same marker the launcher stamps. The called side honours it.
HOP_MARKER = re.compile(r"^Slip-Hop:\s*(\d+)\s*/\s*(\d+)\s+from\s+(\S+)\s*$", re.MULTILINE)

SLICE_FIELD = re.compile(
    r"^(Goal|Done when|May touch|Do not):\s*(.*)$",
    re.MULTILINE,
)

FORBIDDEN_FLAGS = ("--always-approve", "--accept-hooks")
MODEL_FLAGS = (
    "--model",
    "--provider",
    "--api-key",
    "--api_key",
    "--openai-api-key",
    "--xai-api-key",
)
AUTH_NAMES = (
    "auth.json",
    "credentials.json",
    ".env",
    "oauth",
)
AUTH_PATH_MARKERS = (
    "grok bot desktop auth",
    "desktop auth store",
    "/.grok/",
    "credentials/",
)

REFUSED = 2
HOP_REFUSED = 3


@dataclass(frozen=True)
class HopMarker:
    hops: int
    limit: int
    caller: str


@dataclass(frozen=True)
class Slice:
    goal: str
    done_when: str
    may_touch: tuple[str, ...]
    do_not: str
    hop: HopMarker | None
    raw: str


@dataclass(frozen=True)
class Decision:
    allowed: bool
    reason: str
    code: int = 0

    @staticmethod
    def ok(reason: str = "allowed") -> "Decision":
        return Decision(True, reason, 0)

    @staticmethod
    def refuse(reason: str, code: int = REFUSED) -> "Decision":
        return Decision(False, reason, code)


def read_hop_marker(text: str) -> HopMarker | None:
    """Return the highest Slip-Hop marker the slice already carries, or None."""
    found = HOP_MARKER.findall(text)
    if not found:
        return None
    hops, limit, caller = max(
        ((int(a), int(b), c) for a, b, c in found),
        key=lambda item: item[0],
    )
    return HopMarker(hops, limit, caller)


def parse_may_touch(value: str) -> tuple[str, ...]:
    parts = [part.strip() for part in value.split(",")]
    return tuple(part for part in parts if part)


def parse_slice(text: str) -> Slice:
    fields = {name: "" for name in ("Goal", "Done when", "May touch", "Do not")}
    for match in SLICE_FIELD.finditer(text):
        fields[match.group(1)] = match.group(2).strip()
    return Slice(
        goal=fields["Goal"],
        done_when=fields["Done when"],
        may_touch=parse_may_touch(fields["May touch"]),
        do_not=fields["Do not"],
        hop=read_hop_marker(text),
        raw=text,
    )


def _clean_relpath(path: str) -> str | None:
    raw = path.strip().replace("\\", "/")
    if not raw or raw.startswith("/") or raw.startswith("~"):
        return None
    parts: list[str] = []
    for part in raw.split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            return None
        parts.append(part)
    if not parts:
        return None
    return "/".join(parts)


def path_allowed(path: str, may_touch: tuple[str, ...] | list[str]) -> Decision:
    """Stay inside the paths the slice named. Fail closed."""
    cleaned = _clean_relpath(path)
    if cleaned is None:
        return Decision.refuse(f"path {path!r} is not a relative path inside the slice")
    allowed: list[str] = []
    for entry in may_touch:
        item = _clean_relpath(entry.rstrip("/"))
        if item is None:
            return Decision.refuse(f"May touch entry {entry!r} is not a relative path")
        allowed.append(item)
    if not allowed:
        return Decision.refuse("the slice names no paths it may touch")
    for item in allowed:
        if cleaned == item or cleaned.startswith(item + "/"):
            return Decision.ok(f"{cleaned} is inside {item}")
    return Decision.refuse(f"{cleaned} is outside the paths this slice may touch")


def split_command(command: str | list[str] | tuple[str, ...]) -> list[str]:
    if isinstance(command, str):
        return shlex.split(command)
    return [str(part) for part in command]


def _flag_name(token: str) -> str:
    if token.startswith("--") and "=" in token:
        return token.split("=", 1)[0]
    return token


def _has_flag(argv: list[str], names: tuple[str, ...]) -> str | None:
    wanted = set(names)
    for token in argv:
        flag = _flag_name(token)
        if flag in wanted:
            return flag
    return None


def _basename(argv: list[str]) -> str:
    if not argv:
        return ""
    return os.path.basename(argv[0])


def _joined(argv: list[str]) -> str:
    return " ".join(argv).lower()


def check_command(command: str | list[str] | tuple[str, ...]) -> Decision:
    """Refuse flags and commands the Grok Build contract forbids."""
    argv = split_command(command)
    if not argv:
        return Decision.refuse("no command given")

    flag = _has_flag(argv, FORBIDDEN_FLAGS)
    if flag == "--always-approve":
        return Decision.refuse(
            "refused --always-approve. That flag belongs on grok agent, "
            "before the stdio subcommand. grok agent --always-approve stdio is refused."
        )
    if flag == "--accept-hooks":
        return Decision.refuse(
            "refused --accept-hooks. hermes acp keeps its own approvals."
        )

    model_flag = _has_flag(argv, MODEL_FLAGS)
    if model_flag:
        return Decision.refuse(
            f"refused {model_flag}. This skill names no model and passes no model override."
        )

    text = _joined(argv)
    name = _basename(argv)

    if name == "grok" and "-p" in argv:
        return Decision.refuse("refused grok -p. It is not the harness path.")

    if name == "grok" and "agent" in argv and "serve" in argv:
        return Decision.refuse(
            "refused grok agent serve. Do not bind it until the localhost row is filled in."
        )

    if name == "hermes" or "hermes acp" in text:
        return Decision.refuse(
            "refused a hop to hermes acp. Grok Bot and OpenClaw own those launches."
        )

    if name == "openclaw" or "openclaw acp" in text:
        return Decision.refuse("refused a hop to OpenClaw. This skill does not start another hop.")

    if name == "ssh" or text.startswith("ssh "):
        return Decision.refuse("refused ssh. The slip does not start a harness on another host.")

    if "discord" in text:
        return Decision.refuse(
            "refused Discord. This skill does not join the Hermes profile's messaging channel."
        )

    if "tailscale" in text:
        return Decision.refuse("refused Tailscale. It is on hold.")

    if any(marker in text for marker in AUTH_PATH_MARKERS) or any(
        token in text for token in AUTH_NAMES
    ):
        return Decision.refuse(
            "refused a read of another agent's auth files. Do not copy a key into the command."
        )

    if "grokbot" in text and any(word in text for word in ("send", "impersonat", "auth")):
        return Decision.refuse(
            "refused a Grok Bot send path. Item 13 found none. Do not impersonate a bot."
        )

    if "config.yaml" in text and ("terminal.backend" in text or "hermes" in text):
        return Decision.refuse("refused an edit of Hermes config.yaml.")

    return Decision.ok("command is allowed")


def check_hop(slice_text: str, command: str | list[str] | tuple[str, ...] | None = None) -> Decision:
    """One hop unless the user asks for another. This side never starts the next hop."""
    marker = read_hop_marker(slice_text)
    if command is not None:
        command_decision = check_command(command)
        if not command_decision.allowed and (
            "hop" in command_decision.reason or "hermes" in command_decision.reason
        ):
            if marker is not None:
                return Decision.refuse(
                    f"the hop was used: the slice already carries "
                    f"'Slip-Hop: {marker.hops}/{marker.limit} from {marker.caller}'",
                    HOP_REFUSED,
                )
            return Decision.refuse(command_decision.reason, HOP_REFUSED)
    if marker is not None and command is not None:
        argv = split_command(command)
        name = _basename(argv)
        if name in {"hermes", "openclaw", "ssh"}:
            return Decision.refuse(
                f"the hop was used: the slice already carries "
                f"'Slip-Hop: {marker.hops}/{marker.limit} from {marker.caller}'",
                HOP_REFUSED,
            )
    if marker is not None:
        return Decision.ok(
            f"hop already used: Slip-Hop: {marker.hops}/{marker.limit} from {marker.caller}. "
            "Code on this harness. Do not start another hop."
        )
    return Decision.ok("no hop marker. This skill still does not start another hop.")


def check_slice(text: str) -> Decision:
    parsed = parse_slice(text)
    if not parsed.goal:
        return Decision.refuse("the slice has no Goal line")
    if not parsed.done_when:
        return Decision.refuse("the slice has no Done when line")
    if not parsed.may_touch:
        return Decision.refuse("the slice names no paths it may touch")
    for entry in parsed.may_touch:
        if _clean_relpath(entry.rstrip("/")) is None:
            return Decision.refuse(f"May touch entry {entry!r} is not a relative path")
    hop = check_hop(text)
    if parsed.hop is not None:
        return Decision.ok(hop.reason)
    return Decision.ok("slice is ready to code on this harness")


def check_work(
    slice_text: str,
    path: str | None = None,
    command: str | list[str] | tuple[str, ...] | None = None,
    start_hop: bool = False,
) -> Decision:
    slice_decision = check_slice(slice_text)
    if not slice_decision.allowed:
        return slice_decision
    parsed = parse_slice(slice_text)
    if path is not None:
        path_decision = path_allowed(path, parsed.may_touch)
        if not path_decision.allowed:
            return path_decision
    if command is not None:
        command_decision = check_command(command)
        if not command_decision.allowed:
            hop_decision = check_hop(slice_text, command)
            if hop_decision.code == HOP_REFUSED:
                return hop_decision
            return command_decision
    if start_hop:
        marker = parsed.hop
        if marker is not None:
            return Decision.refuse(
                f"the hop was used: the slice already carries "
                f"'Slip-Hop: {marker.hops}/{marker.limit} from {marker.caller}'",
                HOP_REFUSED,
            )
        return Decision.refuse(
            "refused another hop. Grok Bot and OpenClaw own those launches.",
            HOP_REFUSED,
        )
    return Decision.ok(slice_decision.reason)


def install_allowed() -> Decision:
    return Decision.refuse(
        "not installed. Do not copy this directory into the live Grok Build "
        "skills folder until a tool-using spike has a transcript."
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Check a Grok Build slip slice. Does not start a live harness."
    )
    parser.add_argument("--slice", help="path to a file holding the slice text")
    parser.add_argument("--prompt", help="slice text, instead of --slice")
    parser.add_argument("--path", help="a path the slice wants to touch")
    parser.add_argument("--start-hop", action="store_true", help="ask to start another hop")
    parser.add_argument(
        "command",
        nargs=argparse.REMAINDER,
        help="optional -- then a command to check",
    )
    args = parser.parse_args(argv)

    if bool(args.slice) == bool(args.prompt):
        parser.error("give exactly one of --slice or --prompt")
    slice_text = args.prompt if args.prompt is not None else open(args.slice, encoding="utf-8").read()

    command = list(args.command)
    if command and command[0] == "--":
        command = command[1:]

    decision = check_work(
        slice_text,
        path=args.path,
        command=command or None,
        start_hop=args.start_hop,
    )
    stream = sys.stdout if decision.allowed else sys.stderr
    print(decision.reason, file=stream)
    return decision.code


if __name__ == "__main__":
    raise SystemExit(main())
