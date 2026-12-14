---
name: slip
description: >
  Hand a slice to the Grok Build harness on this machine and use Grok
  Build's own subscription and tools. Use when the user says slip, asks
  Hermes to run work on Grok Build or grokbot, or a grokbot-slip slice
  is assigned to Grok Build. A slice that runs on this profile names
  its model.
---

# slip (Hermes side)

Not installed. Do not copy this directory into `<hermes-home>/skills/` until the Grok Build ACP spike in `docs/OPEN.md` has a real transcript.

Names in angle brackets are placeholders. They are defined in the repo README.

## Do this

1. Read `docs/OPEN.md`. Refuse the hop when the Grok Build spike is still blocking, or when this turn already arrived from Grok Bot or Grok Build. The arrival is the `Slip-Hop:` line the launcher stamps on the slice. Pass `--caller hermes` so the marker names this side.
2. Write the slice with a goal, a done check, and the paths it may touch.
3. Start `grok agent stdio` in the `grokbot-slip` checkout. Do not pass `--always-approve`, a model override, or an API key.
4. Send the slice. If Grok Build asks to edit or run a command, show that ask to the user.
5. Return the result. Do not start another hop.

## Model for a slice on this profile

The contract takes a model as a per-slice choice. Expose every model `<hermes-profile>` can serve.

1. List models from the profile. Do not hardcode them in this skill.
2. Default is M3 when the slice names none.
3. A slice may name M4 or another model the profile serves.
4. A slice may name an OpenRouter model once a provider entry exists.
5. A paid or OpenRouter model needs a written spend cap before the call. The cap is a number of requests or a dollar ceiling, written down in `docs/OPEN.md`.
6. Do not edit `<hermes-home>/config.yaml` to force names to match. Do not set a provider or API key on the command.

## Do not

- Read Grok Build's auth files to mint a token.
- Bind `grok agent serve` until the localhost row in `docs/OPEN.md` is filled in.
- Treat `<openclaw-agent>` as this skill. The OpenClaw contract is `skills/openclaw/slip/`.
- Treat Grok Bot as the ACP server. Grok Bot plans and reviews.
- Start a hop from a slice that already carries a `Slip-Hop:` marker at or above its limit.
