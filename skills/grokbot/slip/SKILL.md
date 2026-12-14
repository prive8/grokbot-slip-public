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

Not installed. Do not copy this directory into the live Grok Bot skills folder until the Hermes ACP spike and the Grok Build ACP spike in `docs/OPEN.md` each have a real transcript.

When this skill is installed, Grok Bot plans and reviews for this repository. It starts one harness through its approved per-command shell access. It does not serve ACP.

Names in angle brackets are placeholders. They are defined in the repo README.

## Do this

1. Read `docs/THIS-WEEK.md` and `docs/OPEN.md` in the `grokbot-slip` checkout.
2. Refuse the hop when a blocking row is still open, or when this turn already hopped once. Say which row, or that the hop was already used.
3. Write the slice in the handoff shape below. Include only the files the slice may touch.
4. Start one harness on `<host>` through approved per-command shell access. One command. Do step 5 or step 6.
5. When the harness is Hermes, start plain local `hermes acp` on `<host>` against `<hermes-profile>`. No SSH. Do not set a provider or API key. The profile already has its own model. Put no model in the handoff. Do not start or touch a Hermes agent on any other host unless a later decision opens item 12 in `docs/OPEN.md`.
6. When the harness is Grok Build, start `grok agent stdio` in the `grokbot-slip` checkout. Do not pass `--always-approve`, a model override, or an API key.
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
- Use Discord as the transport.
- Name a model or a provider in a handoff. The Hermes side decides, and a paid model there needs a written spend cap in `docs/OPEN.md`.
