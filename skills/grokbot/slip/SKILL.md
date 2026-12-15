---
name: slip
description: >
  Plan and review a slice, then start Hermes or Grok Build on this
  machine through approved per-command shell access. Use when the user says
  slip, asks Grok Bot to run work on Hermes, MiniMax, OpenRouter, or
  Grok Build, or asks the project skill to assign a grokbot-slip slice.
  Grok Bot is not an ACP server. Do not use this for Discord.
---

# slip (Grok Bot side)

Not installed. The no-tool Hermes and Grok Build spikes in `docs/OPEN.md` have results. Do not copy this directory into the live Grok Bot skills folder until a tool-using spike has a transcript.

When this skill is installed, Grok Bot plans and reviews for this repository. It starts one harness through its approved per-command shell access. It does not serve ACP.

Names in angle brackets are placeholders. They are defined in the repo README.

## Do this

1. Read `docs/THIS-WEEK.md` and `docs/OPEN.md` in this repository.
2. Refuse a slice that uses tools while items 2, 3, or 4 still block tool use. Refuse the hop when this turn already hopped once. A no-tool prompt may use the measured commands. Say which row you are refusing, or that the hop was already used.
3. Write the slice in the handoff shape below. Include only the files the slice may touch.
4. Start one harness on `<host>` through approved per-command shell access. One command. Do step 5 or step 6.
5. When the harness is Hermes, start plain local `hermes acp` on `<host>` against `<hermes-profile>`. Do not pass `--accept-hooks`. Do not wrap the command in SSH. Do not set a provider or API key. The profile already has its own model. Put no model in the handoff. If `terminal.backend` is not `local`, refuse a slice that uses tools. Do not print the target. Do not start or touch a Hermes agent on any other host unless a later decision opens item 12 in `docs/OPEN.md`.
6. When the harness is Grok Build, start `grok agent stdio` in this repository. Do not pass `--always-approve` to `grok agent`. Do not pass a model override or an API key.
7. Send the slice. Wait for the harness to finish or to ask for approval.
8. If the harness asks to edit or run a command, show that ask to the user. Do not approve it yourself.
9. Bring the result back. Check it against the slice's done line. Update `docs/THIS-WEEK.md` only when the user asked for the ledger to change.

## Model, when the harness is Hermes

Name no model. `<hermes-profile>` is local on `<host>` for the proof of concept. It may be attached to an online subscription or to a local model. The slice carries no model id and no provider, and the Hermes side answers with whatever that profile serves.

Do not hardcode a model or a provider in this skill. Do not edit `<hermes-home>/config.yaml` to force names to match.

When `<hermes-profile>` is attached to a paid model, a written spend cap is required in `docs/OPEN.md` before the call. The cap is a number of requests or a dollar ceiling.

## Hop marker

One hop per user turn. The launcher stamps `Slip-Hop: <n>/<max> from <caller>` on the first line of every slice it sends, and refuses to start anything when a slice already carries a marker at or above the limit. Pass `--caller grokbot` so the marker names this side. Pass `--user-asked-hop` only when the user asked for another hop.

## Handoff shape

```
Goal: <one outcome>
Done when: <a check a person can run>
May touch: <paths>
Do not: change Hermes config, move a Hermes install off <other-host>, edit <openclaw-home>, print secrets, hop again
```

## Do not

- Serve ACP. `grok agent stdio` and `grok agent serve` belong to Grok Build.
- Call MiniMax or OpenRouter with a key of your own.
- Create a second Hermes profile.
- Use Discord as the transport. Discord is the Hermes profile's own channel. This skill does not join it.
- Pass `--accept-hooks` to `hermes acp`.
- Read the Grok Bot desktop auth store, or invent a send path to a Grok Bot. Item 13 found none.
- Name a model or a provider in a handoff. The Hermes side decides, and a paid model there needs a written spend cap in `docs/OPEN.md`.
