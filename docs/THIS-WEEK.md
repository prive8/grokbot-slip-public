# This week

This project is two parts. Part 1 is Grok Build working directly with the Grok Bots on the same account. Part 2 is a Grok Bot handing a slice to local `<hermes-profile>` on `<host>`, with plain `hermes acp` and no SSH, and without naming a model. Hermes is the first priority. OpenClaw stays as a secondary harness, and its skill mirrors the Hermes skill. The work now is the blocking spikes for items 2 and 3 against local Hermes and `grok agent stdio`, then hardening the launcher. Coding the rest of the slip waits on those spikes. Grok Build is a coder in its own right, with equal or greater weight than Grok Bot. Grok Bot plans and reviews.

Names in angle brackets are placeholders. They are defined in [README.md](../README.md).

## Now

| Part | Work | Owner |
| --- | --- | --- |
| Repo | This repository, with this layout | Grok Bot, this session |
| Stack | Eight parts in [STACK.md](STACK.md) | Grok Bot, this session |
| Skills | Contracts only, under `skills/grok-build`, `skills/grokbot`, `skills/hermes`, and `skills/openclaw`. Not installed | Grok Bot, this session |
| Open items | [OPEN.md](OPEN.md). Item 1 is resolved. | Grok Bot, this session |
| Launcher | `launcher/slip_launch.py`, experimental. It waits on the blocking spikes for items 2 and 3, then a security review. Known issues are below. | Grok Bot, this session |

## Known launcher issues

`launcher/slip_launch.py` stays. It is experimental. It waits on the blocking spikes for items 2 and 3 in [OPEN.md](OPEN.md), then a security review. These issues are written down only. The file is unchanged.

- The approve POST has no cross-site origin check. `POST /decide/<id>` checks who is asking and that the option id was offered. It does not check the request's `Origin`.
- `--rehearsal-login` trusts local requests with no identity. A loopback client with no `Tailscale-User-Login` header is treated as that login. Publishing that listener through Tailscale Serve is unsafe, because Serve connects to the local bind address.
- `--max-hops` is not capped. Values below 1 are raised to 1. There is no ceiling.
- The log line for the decision page points at `/`. A GET of `/` returns 404. An open ask is at `/ask/<id>`.

## Next, after the blocking pins

These are the large slices. They wait on the rows marked blocking in [OPEN.md](OPEN.md). Until the transport spike exists, start `hermes acp` or `grok agent stdio` by hand. The skill cannot call them yet.

| Part | Work | Spend |
| --- | --- | --- |
| Transport | Blocking spikes: local `hermes acp` on `<host>` (item 2) and `grok agent stdio` (item 3). No SSH. Each session answers one prompt. The Hermes side uses whatever `<hermes-profile>` serves. Save the transcripts outside this repo if they contain account data. | Whatever `<hermes-profile>` serves for the Hermes side. Grok Build for the Grok Build side. |
| Grok Build skill | Implement the contract in `skills/grok-build/slip/`. Install it only after the `grok agent stdio` transcript is real. | Hermes subscription codes it, or Grok Build when the slice names that harness. Grok Bot reviews it. |
| Grok Bot skill | Implement the launcher: `hermes acp` or `grok agent stdio`, through approved per-command shell access. Install it only after both stdio transcripts are real. | Hermes subscription codes it, or Grok Build when the slice names that harness. Grok Bot reviews it. |
| Hermes skill | Implement the launcher into `grok agent stdio`. The contract names no model. | Hermes codes it, or Grok Build when the slice names that harness. Grok Bot reviews it. |
| Part 1 | Measure how a Grok Build slice reaches a Grok Bot on the same account. See item 13. | Read-only first. |
| Part 2 | Local `<hermes-profile>` on `<host>`, plain `hermes acp`, no SSH, no model in the slice. Hermes is first. | Whatever `<hermes-profile>` serves, online or local. |
| Launcher | After items 2 and 3, review the known issues above, then harden `launcher/slip_launch.py`. It stays experimental until that review is done. | Review first. The file is unchanged until a later task says otherwise. |
| OpenClaw skill | Measure whether `acpx` already has a Grok Build harness id. Install or write the smaller of the two. | Hermes subscription codes the result of that measurement, or Grok Build when the slice names that harness. Grok Bot reviews it. |
| Ledger | Read the Hermes kanban and projects databases enough to choose: use them, or keep slices in this repo. | Read-only first. No schema change. |

## Later

Not this week.

- OpenRouter as a Hermes provider, then one paid test prompt with a spend cap.
- `grok agent serve` on localhost, with a secret that never enters git.
- A hop from OpenClaw into Hermes, if OpenClaw cannot already do that.
- Remote Hermes over SSH, item 12, if a later decision opens it.
- Installing skills on `<other-host>`, or moving a Hermes install from there.
- Discord as a front end to the slip.
- A second Hermes profile.
- Always-approve, or any shared secret, as a default.
- A new task database.
