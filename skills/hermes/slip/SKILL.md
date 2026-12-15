---
name: slip
description: >
  Hand a slice to the Grok Build harness on this machine and use Grok
  Build's own subscription and tools. Use when the user says slip, asks
  Hermes to run work on Grok Build or grokbot, or a grokbot-slip slice
  is assigned to Grok Build. A slice names no model.
---

# slip (Hermes side)

Not installed. The no-tool Grok Build spike in `docs/OPEN.md` has a result. Do not copy this directory into `<hermes-home>/skills/` until a tool-using spike has a transcript.

Names in angle brackets are placeholders. They are defined in the repo README.

## Do this

1. Read `docs/OPEN.md`. Refuse a slice that uses tools while item 3 still blocks tool use. Refuse the hop when this turn already arrived from Grok Bot or Grok Build. The arrival is the `Slip-Hop:` line the launcher stamps on the slice. Pass `--caller hermes` so the marker names this side.
2. Write the slice with a goal, a done check, and the paths it may touch.
3. Start `grok agent stdio` in this repository. Do not pass `--always-approve` to `grok agent`. Do not pass a model override or an API key.
4. Send the slice. If Grok Build asks to edit or run a command, show that ask to the user.
5. Return the result. Do not start another hop.

## Model on this profile

The slice names no model, and this skill does not choose one. Run on whatever `<hermes-profile>` serves, online or local.

1. Do not hardcode a model id or a provider in this skill.
2. Do not set a provider or an API key on the command.
3. Do not edit `<hermes-home>/config.yaml` to force names to match.
4. When this profile is attached to a paid model, a written spend cap is required in `docs/OPEN.md` before the call. The cap is a number of requests or a dollar ceiling.

## Do not

- Read Grok Build's auth files to mint a token.
- Bind `grok agent serve` until the localhost row in `docs/OPEN.md` is filled in.
- Treat `<openclaw-agent>` as this skill. The OpenClaw contract is `skills/openclaw/slip/`.
- Treat Grok Bot as the ACP server. Grok Bot plans and reviews.
- Start a hop from a slice that already carries a `Slip-Hop:` marker at or above its limit.
- Join a Discord chat, or send the slice through one. Discord is this profile's own messaging channel.
- Read the Grok Bot desktop auth store, or invent a send path to a Grok Bot. Item 13 found none.
