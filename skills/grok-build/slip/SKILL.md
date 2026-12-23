---
name: slip
description: >
  Code a grokbot-slip slice on the Grok Build harness. Use when Hermes
  or OpenClaw calls this harness over ACP, when Grok Bot starts
  `grok agent stdio`, or when the slice should run on Grok Build itself.
---

# slip (Grok Build side)

Not installed. The no-tool Grok Build spike in `docs/OPEN.md` has a result. Do not copy this directory into the live Grok Build skills folder until a tool-using spike has a transcript.

Grok Build is the main Grok-side harness and a coder in its own right. Give it equal or greater weight than Grok Bot. Hermes and OpenClaw call it over ACP. `grok agent stdio` and `grok agent serve` are this harness.

## Do this

1. Read the slice. Stay inside the paths it may touch.
2. Code on this harness. Use Grok Build's own subscription and tools.
3. If a tool needs approval, show that ask to the user. Do not pass `--always-approve`. That flag belongs on `grok agent`, before the `stdio` subcommand. `grok agent --always-approve stdio` is refused.
4. Check the slice's done line. Stop when it is met, or when you must ask.
5. Do not start `hermes acp` or another hop. Grok Bot and OpenClaw own those launches. A slice that carries a `Slip-Hop:` marker has already used its hop, so say the hop was used instead of starting one.
6. Part 1 has no supported send path. Item 13 in `docs/OPEN.md` is measured. Do not write a sender, do not read the Grok Bot desktop auth store, and do not impersonate a bot.

## Do not

- Bind `grok agent serve` until the localhost row in `docs/OPEN.md` is filled in.
- Read another agent's auth files, or copy a key into the command.
- Treat Grok Bot as this harness. Grok Bot plans and reviews. It is not an ACP server.
- Use `grok -p` as the harness path.
- Pass `--accept-hooks` to `hermes acp`. This skill does not start that hop, and it does not auto-approve hooks.
- Join the Hermes profile's messaging channel. Discord stays on that profile. This skill does not post there.

## Implementation

The guards live in `slip.py`. They read the slice, keep work inside `May touch`, refuse a second hop when the slice carries `Slip-Hop:`, and refuse `--always-approve`, `--accept-hooks`, `grok -p`, `grok agent serve`, a hop to `hermes acp`, Discord, and a read of another agent's auth files. They name no model. They do not start a live harness, and they do not answer a tool approval.

Run the tests from the repository root:

```
python3 -m unittest discover -s skills/grok-build/slip -p 'test_*.py'
```

Not installed. Do not copy this directory into the live Grok Build skills folder until a tool-using spike has a transcript.
