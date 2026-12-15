---
name: slip
description: >
  Hand a slice to the Grok Build harness, or to Hermes when OpenClaw
  cannot already do that, using that harness's own subscription. Use
  when the user says slip, asks OpenClaw to run work on Grok Build or
  grokbot, or a grokbot-slip slice is assigned across agents.
---

# slip (OpenClaw side)

Secondary harness. This skill mirrors the Hermes skill: the slice names no model, and the called harness keeps its own approvals. Hermes is the first priority.

Not installed. Do not copy this directory into an OpenClaw skill path until item 6 and item 7 in `docs/OPEN.md` are answered.

Names in angle brackets are placeholders. They are defined in the repo README.

## Do this

1. If the `acpx` catalog already has a Grok Build harness id, use that id. Do not also start `grok agent stdio` yourself.
2. If it does not, start `grok agent stdio` in this repository. Do not pass `--always-approve` to `grok agent`. Do not pass a model override or an API key.
3. Send one slice: goal, done check, paths it may touch.
4. Show any tool approval to the user.
5. When the slice should run on Hermes, use an existing harness id if the catalog has one, otherwise plain local `hermes acp`. Do not pass `--accept-hooks`. Do not wrap the command in SSH. Do not set a provider or an API key. Do not include a model. The Hermes side answers with whatever `<hermes-profile>` serves. A no-tool prompt may use the measured command. Refuse a slice that uses tools while `terminal.backend` is not `local` or while item 2 still blocks tool use. Do not also call Grok Build in that turn. Do not start a Hermes agent on any other host unless a later decision opens item 12 in `docs/OPEN.md`.

## Hop marker

One hop per user turn. The launcher stamps `Slip-Hop: <n>/<max> from <caller>` on the first line of every slice it sends, and refuses to start anything when a slice already carries a marker at or above the limit. Pass `--caller openclaw` so the marker names this side. Pass `--user-asked-hop` only when the user asked for another hop.

## Model, when the harness is Hermes

Name no model. `<hermes-profile>` is local on `<host>` for the proof of concept. It may be attached to an online subscription or to a local model. The slice carries no model id and no provider, and the Hermes side answers with whatever that profile serves.

Do not hardcode a model or a provider in this skill. Do not edit `<hermes-home>/config.yaml` to force names to match.

When `<hermes-profile>` is attached to a paid model, a written spend cap is required in `docs/OPEN.md` before the call. The cap is a number of requests or a dollar ceiling.

## Do not

- Edit `<openclaw-home>` for `<openclaw-agent>` as part of installing this skill.
- Register a second launcher when a harness id already exists.
- Pass `--always-approve` to `grok agent`, or `--accept-hooks` to `hermes acp`.
- Pass a model override or an API key.
- Join the Hermes profile's Discord channel. OpenClaw does not need access to it.
- Read the Grok Bot desktop auth store, or invent a send path to a Grok Bot. Item 13 found none.
