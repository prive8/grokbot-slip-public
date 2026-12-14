---
name: slip
description: >
  Hand a slice to the Grok Build harness, or to Hermes when OpenClaw
  cannot already do that, using that harness's own subscription. Use
  when the user says slip, asks OpenClaw to run work on Grok Build or
  grokbot, or a grokbot-slip slice is assigned across agents.
---

# slip (OpenClaw side)

Not installed. Do not copy this directory into an OpenClaw skill path until item 6 and item 7 in `docs/OPEN.md` are answered.

Names in angle brackets are placeholders. They are defined in the repo README.

## Do this

1. If the `acpx` catalog already has a Grok Build harness id, use that id. Do not also start `grok agent stdio` yourself.
2. If it does not, start `grok agent stdio` in the `grokbot-slip` checkout with no `--always-approve`, no model override, and no API key.
3. Send one slice: goal, done check, paths it may touch.
4. Show any tool approval to the user.
5. When the slice should run on Hermes, use an existing harness id if the catalog has one, otherwise `hermes acp` with no provider and no API key. Include the model from the rule below. Skip that hop until the Hermes spike is real. Do not also call Grok Build in that turn.

## Hop marker

One hop per user turn. The launcher stamps `Slip-Hop: <n>/<max> from <caller>` on the first line of every slice it sends, and refuses to start anything when a slice already carries a marker at or above the limit. Pass `--caller openclaw` so the marker names this side. Pass `--user-asked-hop` only when the user asked for another hop.

## Model, when the harness is Hermes

Default is M3 when the slice names none. A slice may name M4 or another model `<hermes-profile>` serves, or an OpenRouter model once a provider entry exists.

List models from `<hermes-profile>`. Expose every model that profile can serve. Do not hardcode that list in this skill. Do not edit `<hermes-home>/config.yaml` to force names to match.

A paid or OpenRouter model needs a written spend cap in `docs/OPEN.md` before the call. The cap is a number of requests or a dollar ceiling.

## Do not

- Edit `<openclaw-home>` for `<openclaw-agent>` as part of installing this skill.
- Register a second launcher when a harness id already exists.
- Pass `--always-approve`, a model override, or an API key to `grok agent stdio`.
