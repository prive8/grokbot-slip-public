# grokbot-slip

A slip so Grok Build, Grok Bot, Hermes, and OpenClaw can hand a slice of work to each other's harness over the [Agent Client Protocol](https://agentclientprotocol.com/).

The caller does not take the other side's key. It starts that side's own agent. That agent spends its own subscription, tools, and skills.

Grok Build (`grok agent stdio`, and later `grok agent serve`) is the Grok-side harness and a coder in its own right. Give it equal or greater weight than Grok Bot. Grok Bot is not an ACP server. It plans and reviews, and starts `hermes acp` or `grok agent stdio` on `<host>` through approved per-command shell access.

## Status

This repository is the layout and the contracts. The skills under `skills/` are not installed. No keys, tokens, or OAuth files are included.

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

- One machine, written `<host>` in these docs, where the harnesses you use are installed.
- A Hermes profile, written `<hermes-profile>`, with its files under `<hermes-home>`.
- Grok Build, for `grok agent stdio`. Grok Bot, if you use it, with approved per-command shell access on `<host>`.
- OpenClaw, if you use it. Its home is `<openclaw-home>`.
- Each harness already has its own subscription. This repo does not hold those credentials.
- The first check is stdio on `<host>`. Binding a port comes later. That secret stays out of git.

## Trust

- One hop unless the user asks for another. Grok Bot to Hermes to Grok Build in the same turn is a loop, not a plan.
- The called harness keeps its own approvals. Do not turn on always-approve as a default.
- Do not print tokens, `.env` values, or OAuth files. Do not copy them into this repo.
- Do not send slip traffic through Discord.
- Do not touch `<other-host>`. Do not move a Hermes install from there onto `<host>`. Do not edit `<openclaw-home>` for `<openclaw-agent>` until a later task says so.

## Names in these docs

| Placeholder | Meaning |
| --- | --- |
| `<host>` | The machine where this slip runs. |
| `<hermes-profile>` | The Hermes profile on `<host>`. |
| `<hermes-home>` | That profile's Hermes home directory. |
| `<other-host>` | Any other machine. Leave it alone. |
| `<openclaw-home>` | The OpenClaw home on `<host>`. |
| `<openclaw-agent>` | An OpenClaw agent that is not this slip. |

## Read this order

1. [docs/STACK.md](docs/STACK.md) — the parts
2. [docs/THIS-WEEK.md](docs/THIS-WEEK.md) — what is in progress, and what waits
3. [docs/OPEN.md](docs/OPEN.md) — facts to pin before anyone codes a part

## License

No license is set.
