# grokbot-slip

Two slips, both over the [Agent Client Protocol](https://agentclientprotocol.com/). Hermes is the first priority.

1. **Grok Build with Grok Bot, on one account.** Grok Build on `<host>` works directly with the Grok Bots on the same account.
2. **Grok Bot to a Hermes agent, on the same machine.** A Grok Bot hands a slice to a local Hermes profile, `<hermes-profile>`, on `<host>` with Grok Build and Grok Bot. The proof of concept starts that profile with plain local `hermes acp` and no SSH. The slice names no model. The Hermes side answers with whatever its own profile serves, online or local. A Hermes agent on another host is later and optional. That is item 12 in [docs/OPEN.md](docs/OPEN.md).

OpenClaw stays in the repo as a secondary harness. Its skill mirrors the Hermes skill.

In both, the caller does not take the other side's key. It starts that side's own agent. That agent spends its own subscription, tools, and skills.

Grok Build (`grok agent stdio`, and later `grok agent serve`) is the Grok-side harness and a coder in its own right. Give it equal or greater weight than Grok Bot. Grok Bot is not an ACP server. It plans and reviews, and starts a harness through approved per-command shell access. How Grok Build reaches a Grok Bot is an open item in [docs/OPEN.md](docs/OPEN.md).

## Status

This repository is the one to edit. An earlier private copy is not the design and is expected to be removed. Do not revive it.

The layout, the contracts, and one experimental launcher are here. Items 2 and 3 in [docs/OPEN.md](docs/OPEN.md) each answered one prompt that forbade tools. A slice that uses tools is still blocked, and the launcher stays experimental until those tool checks and a security review are done. The skills under `skills/` are not installed. No keys, tokens, or OAuth files are included.

Tailscale is not installed and is not part of this work. Discord, when a Hermes profile uses it, is that profile's own messaging channel. Grok Build and Grok Bot do not join that chat.

## Layout

| Path | Job |
| --- | --- |
| `README.md` | This page. |
| `AGENTS.md` | Rules for a coding agent in this repo. |
| `docs/STACK.md` | The parts. One job each. |
| `docs/THIS-WEEK.md` | What is in progress, and what waits. |
| `docs/OPEN.md` | Facts to pin before anyone codes a part. |
| `skills/grok-build/slip/` | Contract for the Grok Build harness. |
| `skills/grokbot/slip/` | Contract for Grok Bot. |
| `skills/hermes/slip/` | Contract for Hermes. |
| `skills/openclaw/slip/` | Contract for OpenClaw. |
| `launcher/slip_launch.py` | Experimental ACP launcher. It never answers a tool approval itself. Known issues are in [docs/THIS-WEEK.md](docs/THIS-WEEK.md). |
| `launcher/test_slip_launch.py` | Fail-closed tests. They do not start a live harness. |

## Prerequisites

- A machine, written `<host>`, where the calling harness runs the slip.
- Grok Build, for `grok agent stdio`. Grok Bot, if you use it, with approved per-command shell access on `<host>`.
- A local Hermes profile, written `<hermes-profile>`, on `<host>` with Grok Build and Grok Bot. Its files are under `<hermes-home>`. The proof of concept starts it with plain local `hermes acp` and no SSH.
- OpenClaw, if you use it. It is secondary. Its home is `<openclaw-home>`.
- Each harness already has its own subscription or its own local model. This repo does not hold those credentials.
- The first check is local stdio: `hermes acp` and `grok agent stdio` on `<host>`. Reaching a Hermes agent that is not on `<host>` is item 12 in [docs/OPEN.md](docs/OPEN.md), later and optional. A secret, if one is ever needed, stays out of git.

## Trust

- One hop unless the user asks for another. Grok Bot to Hermes to Grok Build in the same turn is a loop, not a plan.
- The called harness keeps its own approvals. Do not pass `--always-approve` to `grok agent`. That flag sits before the `stdio` subcommand. Do not pass `--accept-hooks` to `hermes acp`. It auto-approves unseen shell hooks.
- Do not print tokens, `.env` values, or OAuth files. Do not copy them into this repo. Do not read the Grok Bot desktop auth store, and do not invent a send path to a Grok Bot. That measurement is item 13 in [docs/OPEN.md](docs/OPEN.md).
- Discord is the Hermes profile's own messaging channel. Grok Build and Grok Bot do not need access to it. Do not send slip traffic through it.
- Tailscale is on hold. Do not install it until a later decision says the loopback listener is not enough.
- Before a slice that uses tools, read the profile's terminal backend. If it is not local, do not send the slice. The ACP command can be local while the profile's own tools run somewhere else. Do not print that target. Do not edit `<hermes-home>/config.yaml` to change the backend unless the user asks.
- The slip never starts or touches a Hermes agent on any other host unless a later decision opens item 12 in [docs/OPEN.md](docs/OPEN.md). Do not touch `<other-host>`. Do not move a Hermes install between machines. Do not edit `<openclaw-home>` for `<openclaw-agent>` until a later task says so.

## Names in these docs

| Placeholder | Meaning |
| --- | --- |
| `<host>` | The machine where the calling harness runs the slip. |
| `<hermes-host>` | A machine other than `<host>` where a Hermes agent might run later. Item 12. Not the proof of concept. |
| `<hermes-profile>` | The Hermes profile for this slip. The proof of concept keeps it on `<host>`. |
| `<hermes-home>` | That profile's Hermes home directory. |
| `<other-host>` | Any other machine. Leave it alone. |
| `<openclaw-home>` | The OpenClaw home on `<host>`. |
| `<openclaw-agent>` | An OpenClaw agent that is not this slip. |

## Read this order

1. [docs/STACK.md](docs/STACK.md) — the parts
2. [docs/THIS-WEEK.md](docs/THIS-WEEK.md) — what is in progress, and what waits
3. [docs/OPEN.md](docs/OPEN.md) — facts to pin before anyone codes a part

## License

MIT. See [LICENSE](LICENSE).
