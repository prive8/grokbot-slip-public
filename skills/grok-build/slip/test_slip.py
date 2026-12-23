"""Contract guards for the Grok Build slip skill.

Run from the repository root:

    python3 -m unittest discover -s skills/grok-build/slip -p 'test_*.py'

These tests never start grok, hermes, or a live harness.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import slip  # noqa: E402

SLICE = """\
Goal: add the Grok Build slip guards
Done when: python3 -m unittest discover -s skills/grok-build/slip -p 'test_*.py'
May touch: skills/grok-build/slip/
Do not: hop again, print secrets, pass --always-approve
"""

MARKED = "Slip-Hop: 1/1 from hermes\n\n" + SLICE

# Tokens that would mean this skill picked a model. Built from pieces so the
# test file itself does not become a default.
_MODEL_MARKERS = (
    "DEFAULT" + "_MODEL",
    "default" + "_model",
    "grok" + "-4",
    "grok" + "-3",
    "gpt" + "-4",
    "claude" + "-",
    "Mini" + "Max",
)


def _read(name: str) -> str:
    return (HERE / name).read_text(encoding="utf-8")


class SliceTests(unittest.TestCase):
    def test_parse_reads_the_handoff_shape(self) -> None:
        parsed = slip.parse_slice(SLICE)
        self.assertEqual(parsed.goal, "add the Grok Build slip guards")
        self.assertTrue(parsed.done_when.startswith("python3 -m unittest"))
        self.assertEqual(parsed.may_touch, ("skills/grok-build/slip/",))
        self.assertIsNone(parsed.hop)

    def test_slice_without_may_touch_is_refused(self) -> None:
        text = "Goal: x\nDone when: y\n"
        decision = slip.check_slice(text)
        self.assertFalse(decision.allowed)
        self.assertIn("may touch", decision.reason)

    def test_ready_slice_is_allowed(self) -> None:
        decision = slip.check_slice(SLICE)
        self.assertTrue(decision.allowed, decision.reason)


class PathTests(unittest.TestCase):
    def test_path_inside_may_touch_is_allowed(self) -> None:
        decision = slip.path_allowed("skills/grok-build/slip/slip.py", ("skills/grok-build/slip/",))
        self.assertTrue(decision.allowed, decision.reason)

    def test_path_outside_may_touch_is_refused(self) -> None:
        decision = slip.check_work(SLICE, path="launcher/slip_launch.py")
        self.assertFalse(decision.allowed)
        self.assertIn("outside", decision.reason)

    def test_parent_escape_is_refused(self) -> None:
        decision = slip.path_allowed("skills/grok-build/slip/../../OPEN.md", ("skills/grok-build/slip/",))
        self.assertFalse(decision.allowed)

    def test_absolute_path_is_refused(self) -> None:
        decision = slip.path_allowed("/tmp/outside.py", ("skills/grok-build/slip/",))
        self.assertFalse(decision.allowed)


class HopTests(unittest.TestCase):
    def test_marker_means_the_hop_was_used(self) -> None:
        decision = slip.check_hop(MARKED)
        self.assertTrue(decision.allowed, decision.reason)
        self.assertIn("hop already used", decision.reason)
        self.assertIn("Slip-Hop: 1/1 from hermes", decision.reason)

    def test_marked_slice_cannot_start_another_hop(self) -> None:
        decision = slip.check_work(MARKED, start_hop=True)
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, slip.HOP_REFUSED)
        self.assertIn("the hop was used", decision.reason)

    def test_unmarked_slice_still_cannot_start_a_hop(self) -> None:
        decision = slip.check_work(SLICE, start_hop=True)
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, slip.HOP_REFUSED)

    def test_marked_slice_cannot_launch_hermes(self) -> None:
        decision = slip.check_work(MARKED, command=["hermes", "acp"])
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.code, slip.HOP_REFUSED)
        self.assertIn("the hop was used", decision.reason)

    def test_highest_marker_wins(self) -> None:
        text = "Slip-Hop: 1/1 from grokbot\n\nSlip-Hop: 2/3 from hermes\n" + SLICE
        marker = slip.read_hop_marker(text)
        self.assertIsNotNone(marker)
        assert marker is not None
        self.assertEqual((marker.hops, marker.limit, marker.caller), (2, 3, "hermes"))


class CommandGuardTests(unittest.TestCase):
    def test_plain_grok_agent_stdio_is_allowed(self) -> None:
        decision = slip.check_command(["grok", "agent", "stdio"])
        self.assertTrue(decision.allowed, decision.reason)

    def test_unittest_module_flag_is_not_treated_as_a_model(self) -> None:
        decision = slip.check_command(
            ["python3", "-m", "unittest", "discover", "-s", "skills/grok-build/slip"]
        )
        self.assertTrue(decision.allowed, decision.reason)

    def test_always_approve_before_stdio_is_refused(self) -> None:
        decision = slip.check_command(["grok", "agent", "--always-approve", "stdio"])
        self.assertFalse(decision.allowed)
        self.assertIn("--always-approve", decision.reason)

    def test_always_approve_anywhere_is_refused(self) -> None:
        decision = slip.check_command("grok agent stdio --always-approve")
        self.assertFalse(decision.allowed)
        self.assertIn("--always-approve", decision.reason)

    def test_accept_hooks_is_refused(self) -> None:
        decision = slip.check_command(["hermes", "acp", "--accept-hooks"])
        self.assertFalse(decision.allowed)
        self.assertIn("--accept-hooks", decision.reason)

    def test_grok_dash_p_is_refused(self) -> None:
        decision = slip.check_command(["grok", "-p", "hello"])
        self.assertFalse(decision.allowed)
        self.assertIn("grok -p", decision.reason)

    def test_grok_agent_serve_is_refused(self) -> None:
        decision = slip.check_command(["grok", "agent", "serve", "--bind", "127.0.0.1:9"])
        self.assertFalse(decision.allowed)
        self.assertIn("serve", decision.reason)

    def test_hermes_acp_is_refused(self) -> None:
        decision = slip.check_command(["hermes", "acp"])
        self.assertFalse(decision.allowed)
        self.assertIn("hermes", decision.reason)

    def test_discord_is_refused(self) -> None:
        decision = slip.check_command(["discord", "send", "hello"])
        self.assertFalse(decision.allowed)
        self.assertIn("Discord", decision.reason)

    def test_model_override_is_refused(self) -> None:
        decision = slip.check_command(["grok", "agent", "stdio", "--model", "something"])
        self.assertFalse(decision.allowed)
        self.assertIn("model", decision.reason)

    def test_auth_file_read_is_refused(self) -> None:
        decision = slip.check_command(["cat", "auth.json"])
        self.assertFalse(decision.allowed)
        self.assertIn("auth", decision.reason)

    def test_ssh_is_refused(self) -> None:
        decision = slip.check_command(["ssh", "<other-host>", "hermes", "acp"])
        self.assertFalse(decision.allowed)


class SourceGuardTests(unittest.TestCase):
    def test_implementation_names_no_model(self) -> None:
        source = _read("slip.py")
        for marker in _MODEL_MARKERS:
            self.assertNotIn(marker, source)
        self.assertNotRegex(source, r"(?i)model\s*=")

    def test_skill_stays_uninstalled(self) -> None:
        text = _read("SKILL.md")
        self.assertIn("Not installed", text)
        self.assertIn("live Grok Build skills folder", text)
        self.assertIn("tool-using spike has a transcript", text)

    def test_install_is_refused(self) -> None:
        decision = slip.install_allowed()
        self.assertFalse(decision.allowed)
        self.assertIn("not installed", decision.reason)

    def test_skill_forbids_always_approve_and_accept_hooks(self) -> None:
        text = _read("SKILL.md")
        self.assertIn("--always-approve", text)
        self.assertIn("--accept-hooks", text)
        self.assertIn("Slip-Hop:", text)
        self.assertIn("grok -p", text)
        self.assertIn("grok agent serve", text)


class CliTests(unittest.TestCase):
    def test_cli_refuses_always_approve(self) -> None:
        code = slip.main(["--prompt", SLICE, "--", "grok", "agent", "--always-approve", "stdio"])
        self.assertEqual(code, slip.REFUSED)

    def test_cli_allows_a_path_inside_the_slice(self) -> None:
        code = slip.main(["--prompt", SLICE, "--path", "skills/grok-build/slip/slip.py"])
        self.assertEqual(code, 0)

    def test_cli_refuses_a_second_hop(self) -> None:
        code = slip.main(["--prompt", MARKED, "--start-hop"])
        self.assertEqual(code, slip.HOP_REFUSED)


if __name__ == "__main__":
    unittest.main()
