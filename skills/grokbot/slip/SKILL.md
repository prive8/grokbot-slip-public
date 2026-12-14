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
5. When the harness is Hermes, start `hermes acp` on stdio against `<hermes-profile>`. Do not set a provider or API key. The profile already has the subscription. Put the model in the handoff, using the model rule below.
6. When the harness is Grok Build, start `grok agent stdio` in the `grokbot-slip` checkout. Do not pass `--always-approve`, a model override, or an API key.
7. Send the slice. Wait for the harness to finish or to ask for approval.
8. If the harness asks to edit or run a command, show that ask to the user. Do not approve it yourself.
9. Bring the result back. Check it against the slice's done line. Update `docs/THIS-WEEK.md` only when the user asked for the ledger to change.

## Model, when the harness is Hermes

Take the model as a per-slice choice. Default is M3 when the slice names none. A slice may name M4 or another model `<hermes-profile>` serves, or an OpenRouter model once a provider entry exists.

List models from `<hermes-profile>`. Expose every model that profile can serve. Do not hardcode that list in this skill. Do not edit `<hermes-home>/config.yaml` to force names to match.

A paid or OpenRouter model needs a written spend cap in `docs/OPEN.md` before the call. The cap is a number of requests or a dollar ceiling.

## Hop marker

One hop per user turn. The launcher stamps `Slip-Hop: <n>/<max> from <caller>` on the first line of every slice it sends, and refuses to start anything when a slice already carries a marker at or above the limit. Pass `--caller grokbot` so the marker names this side. Pass `--user-asked-hop` only when the user asked for another hop.

## Handoff shape

```
Goal: <one outcome>
Done when: <a check a person can run>
May touch: <paths>
Model: <M3, or a model the Hermes profile serves. Omit when the harness is Grok Build>
Do not: change Hermes config, move a Hermes install off <other-host>, edit <openclaw-home>, print secrets, hop again
```

## Do not

- Serve ACP. `grok agent stdio` and `grok agent serve` belong to Grok Build.
- Call MiniMax or OpenRouter with a key of your own.
- Create a second Hermes profile.
- Use Discord as the transport.
- Spend on a paid or OpenRouter model unless `docs/OPEN.md` has a written spend cap. OpenRouter also needs its provider entry there.
