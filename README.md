# grokbot-slip

Two slips, both over the [Agent Client Protocol](https://agentclientprotocol.com/).

1. **Grok Build with Grok Bot, on one account.** Grok Build on `<host>` works directly with the Grok Bots on the same account.
2. **Grok Bot to a Hermes agent, wherever it runs.** A Grok Bot hands a slice to a Hermes agent that may be in the cloud or in a home lab. The slice names no model. The Hermes side answers with whatever its own profile serves, online or local.

In both, the caller does not take the other side's key. It starts that side's own agent. That agent spends its own subscription, tools, and skills.

Grok Build (`grok agent stdio`, and later `grok agent serve`) is the Grok-side harness and a coder in its own right. Give it equal or greater weight than Grok Bot. Grok Bot is not an ACP server. It plans and reviews, and starts a harness through approved per-command shell access. How Grok Build reaches a Grok Bot is an open item in [docs/OPEN.md](docs/OPEN.md).

## Status

This repository is the layout, the contracts, and one launcher. The skills under `skills/` are not installed. No keys, tokens, or OAuth files are included.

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
| `launcher/slip_launch.py` | Harness-agnostic ACP launcher that never answers a tool approval itself. |

## Prerequisites

- A machine, written `<host>`, where the calling harness runs the slip.
- Grok Build, for `grok agent stdio`. Grok Bot, if you use it, with approved per-command shell access on `<host>`.
- A Hermes agent on `<hermes-host>`, which may be `<host>`, a home lab machine, or a cloud host. Its profile is written `<hermes-profile>`, with its files under `<hermes-home>`.
- OpenClaw, if you use it. Its home is `<openclaw-home>`.
- Each harness already has its own subscription or its own local model. This repo does not hold those credentials.
- The first check is stdio. Reaching a Hermes agent that is not on `<host>` is an open item in [docs/OPEN.md](docs/OPEN.md). A secret, if one is ever needed, stays out of git.

## Trust

- One hop unless the user asks for another. Grok Bot to Hermes to Grok Build in the same turn is a loop, not a plan.
- The called harness keeps its own approvals. Do not turn on always-approve as a default.
- Do not print tokens, `.env` values, or OAuth files. Do not copy them into this repo.
- Do not send slip traffic through Discord.
- Do not touch `<other-host>`. `<hermes-host>` is the one remote machine the slip may start a harness on. Do not move a Hermes install between machines. Do not edit `<openclaw-home>` for `<openclaw-agent>` until a later task says so.

## Names in these docs

| Placeholder | Meaning |
| --- | --- |
| `<host>` | The machine where the calling harness runs the slip. |
| `<hermes-host>` | The machine where the Hermes agent runs. It may be `<host>`, a home lab machine, or a cloud host. |
| `<hermes-profile>` | The Hermes profile on `<hermes-host>`. |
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
