# Stack

Eight parts. Each part has one job. A later change belongs in the part that already owns that job.

Names in angle brackets are placeholders. They are defined in [README.md](../README.md).

## 1. Transport

Speak [Agent Client Protocol](https://agentclientprotocol.com/) to the other harness. Do not call MiniMax, OpenRouter, or xAI with a key copied out of the other agent.

On `<host>`:

| Direction | Process | Role |
| --- | --- | --- |
| Into Hermes | `hermes acp` | ACP server on stdio, on `<host>`. Uses `<hermes-profile>`'s own provider. The slice names no model. Do not pass `--accept-hooks`. Do not wrap the command in SSH. |
| Into Hermes, candidate only | `ssh <hermes-host> hermes acp` | Item 12 in [OPEN.md](OPEN.md). Later and optional. Not the proof of concept. The same stdio session carried over SSH, only if a later decision opens item 12. No port, no shared secret. |
| Into Grok Build | `grok agent stdio` | ACP server on stdio. This process belongs to Grok Build. |
| Into Grok Build, later | `grok agent serve --bind <bind>:<port> --secret <secret>` | Same protocol over a localhost WebSocket. `<bind>` stays on localhost. The secret never enters git. |
| Into OpenClaw | `openclaw acp` | OpenClaw as an ACP server. |
| Out of OpenClaw | `/acp spawn`, `sessions_spawn` with `runtime: "acp"` | OpenClaw as an ACP client of another harness. |

Grok Bot is not an ACP server, so it has no row here. It starts `grok agent stdio` or plain local `hermes acp` on `<host>`, through its approved per-command shell access. That job is the Grok Bot skill. It does not start a Hermes agent on any other host unless a later decision opens item 12.

`grok -p` is a one-shot fallback on Grok Build. It is not the harness path. It does not keep a session, tools, or approval state the way `grok agent` does.

The proof of concept is plain local `hermes acp` on `<host>`, and `grok agent stdio` on `<host>`. Each of those answered one prompt that forbade tools. See items 2 and 3 in [OPEN.md](OPEN.md). A slice that uses tools is still waiting. SSH to `<hermes-host>` is a candidate under item 12, later and optional.

`hermes acp` being a local process does not make the profile's tools local. Read `terminal.backend` before a tool-using slice. If it is not `local`, the tools run on that backend's target. Do not send the slice, and do not print the target.

Discord is the Hermes profile's own messaging channel when the profile has one. It is not a row in this table. Grok Build and Grok Bot do not join that chat.

## 2. Grok Build skill

Source: `skills/grok-build/slip/`. Install target, later: the Grok Build skills directory for this user.

This is the main Grok-side harness. Hermes and OpenClaw call it over ACP. It is also a Grok-side coder in its own right. Give it equal or greater weight than Grok Bot.

`grok agent stdio` and `grok agent serve` belong to this part.

## 3. Grok Bot skill

Source: `skills/grokbot/slip/`. Install target, later: the Grok Bot skills directory for this user.

Grok Bot plans and reviews. It keeps the plan, the acceptance check, and the decision to hop. It starts `hermes acp` or `grok agent stdio` on `<host>` through its approved per-command shell access. It is not an ACP server.

## 4. Hermes skill

Source: `skills/hermes/slip/`. Install target, later: `<hermes-home>/skills/slip/` for `<hermes-profile>`. No second Hermes profile.

Hermes uses it when a slice should run on the Grok Build harness.

The contract names no model. A slice that runs on this profile uses whatever `<hermes-profile>` serves, online or local, and the skill hardcodes neither a model id nor a provider. A paid model still needs a written spend cap before the call. Do not edit `<hermes-home>/config.yaml` to force names to match.

## 5. OpenClaw skill

Source: `skills/openclaw/slip/`. Install target is not chosen. See [OPEN.md](OPEN.md).

OpenClaw is a secondary harness. Its skill mirrors the Hermes skill: the slice names no model, and the called harness keeps its own approvals. Hermes is the first priority.

OpenClaw uses the skill to call Grok Build. It may already reach Grok Build through its ACP client. If that harness id exists, this skill only names it. If it does not, the skill grows a small launcher. That choice is a later measurement, not a guess.

A hop from OpenClaw into Hermes, when that hop is allowed, follows the same rule: name no model, and start plain local `hermes acp` on `<host>`. Do not start a Hermes agent on any other host unless a later decision opens item 12.

## 6. Project ledger

This week the ledger is [THIS-WEEK.md](THIS-WEEK.md). Hermes may already have `<hermes-home>/kanban.db` and `<hermes-home>/projects.db`. Do not add another task database until someone checks whether those databases can hold these slices.

A slice has an owner harness, a done check, and a list of files it may touch. The slip does not invent extra scope.

## 7. Subscription routing

| Spend | Where it runs | Rule |
| --- | --- | --- |
| Whatever `<hermes-profile>` serves, online or local | Hermes harness on `<host>` | The slice names no model. The Hermes side uses its own profile. A paid model there needs a written spend cap before the call. Another host waits on item 12. |
| A paid model, such as OpenRouter | Hermes harness | Needs a written spend cap before the call. The cap is a number of requests or a dollar ceiling, written down before the call. OpenRouter also waits on a provider entry. Tests. Not the default coder. |
| Grok subscription | Grok Build harness | A coder in its own right. Hermes and OpenClaw call this harness over ACP. Equal or greater weight than Grok Bot. |
| None | Grok Bot | Plans and reviews. Starts `hermes acp` or `grok agent stdio` on `<host>` through its approved per-command shell access. Not an ACP server. |

The Hermes side hardcodes neither a model nor a provider. Do not change `<hermes-home>/config.yaml` to force a match. The pin is in [OPEN.md](OPEN.md).

## 8. Trust

- One hop unless the user asks for another. Grok Bot to Hermes to Grok Build in the same turn is a loop, not a plan.
- The called harness keeps its own approvals. Do not pass `--always-approve` to `grok agent`. Do not pass `--accept-hooks` to `hermes acp`.
- Do not print tokens, `.env` values, or OAuth files. Do not copy them into this repo. Do not read the Grok Bot desktop auth store.
- Discord is the Hermes profile's own messaging channel. Grok Build and Grok Bot do not need access to it. Do not send slip traffic through it.
- Tailscale is on hold. The decision listener binds to loopback. Do not install Tailscale until a later decision says that is not enough.
- The slip never starts or touches a Hermes agent on any other host unless a later decision opens item 12 in [OPEN.md](OPEN.md). Do not touch `<other-host>`. Do not move a Hermes install between machines. Do not edit `<openclaw-home>` for `<openclaw-agent>` until a later task says so.
