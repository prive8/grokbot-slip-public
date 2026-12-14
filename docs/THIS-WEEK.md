# This week

Layout is the work that is happening now. Coding the slip is the work the Hermes-side MiniMax subscription takes after the open items that block it are pinned. Grok Build is a coder in its own right, with equal or greater weight than Grok Bot. Grok Bot plans and reviews. OpenRouter pays for one named test, not for the whole build.

Names in angle brackets are placeholders. They are defined in [README.md](../README.md).

## Now

| Part | Work | Owner |
| --- | --- | --- |
| Repo | This repository, with this layout | Grok Bot, this session |
| Stack | Eight parts in [STACK.md](STACK.md) | Grok Bot, this session |
| Skills | Contracts only, under `skills/grok-build`, `skills/grokbot`, `skills/hermes`, and `skills/openclaw`. Not installed | Grok Bot, this session |
| Open items | [OPEN.md](OPEN.md). Item 1 is resolved. | Grok Bot, this session |

## Next, after the blocking pins

These are the large slices. They wait on the rows marked blocking in [OPEN.md](OPEN.md). Until the transport spike exists, start `hermes acp` or `grok agent stdio` by hand. The skill cannot call them yet.

| Part | Work | Spend |
| --- | --- | --- |
| Transport | One stdio session into `hermes acp` that answers a prompt on the harnessed model. One stdio session into `grok agent stdio` that answers a prompt. Save the transcripts outside this repo if they contain account data. | Hermes subscription for the Hermes side. Grok Build for the Grok Build side. |
| Grok Build skill | Implement the contract in `skills/grok-build/slip/`. Install it only after the `grok agent stdio` transcript is real. | Hermes subscription codes it, or Grok Build when the slice names that harness. Grok Bot reviews it. |
| Grok Bot skill | Implement the launcher: `hermes acp` or `grok agent stdio`, through approved per-command shell access. Install it only after both stdio transcripts are real. | Hermes subscription codes it, or Grok Build when the slice names that harness. Grok Bot reviews it. |
| Hermes skill | Implement the launcher into `grok agent stdio`. The contract takes a model per slice and lists models from the profile. | Hermes subscription codes it, or Grok Build when the slice names that harness. Grok Bot reviews it. |
| OpenClaw skill | Measure whether `acpx` already has a Grok Build harness id. Install or write the smaller of the two. | Hermes subscription codes the result of that measurement, or Grok Build when the slice names that harness. Grok Bot reviews it. |
| Ledger | Read the Hermes kanban and projects databases enough to choose: use them, or keep slices in this repo. | Read-only first. No schema change. |

## Later

Not this week.

- OpenRouter as a Hermes provider, then one paid test prompt with a spend cap.
- `grok agent serve` on localhost, with a secret that never enters git.
- A hop from OpenClaw into Hermes, if OpenClaw cannot already do that.
- Installing skills on `<other-host>`, or moving a Hermes install from there.
- Discord as a front end to the slip.
- A second Hermes profile.
- Always-approve, or any shared secret, as a default.
- A new task database.
