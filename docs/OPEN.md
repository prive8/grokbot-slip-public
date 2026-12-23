# Open items

A row marked blocking stops the coding slices in [THIS-WEEK.md](THIS-WEEK.md). The others can wait until the part that needs them. Resolved rows do not block.

Names in angle brackets are placeholders. They are defined in [README.md](../README.md).

## Resolved

1. **Model name.** Resolved 2026-12-13, and restated the same day: the Hermes side names no model. A slice carries no model id and no provider, and the Hermes side answers with whatever `<hermes-profile>` serves, online or local. An earlier draft treated M3 as the default. That default is withdrawn on purpose. The Hermes side stays model-agnostic. Do not edit `<hermes-home>/config.yaml` to force names to match.

## Blocking

2. **Hermes ACP on `<host>`.** No-tool portion measured 2026-12-15. Plain `hermes acp`, with no `--accept-hooks` and no SSH in the command, answered one prompt that forbade tools. The launcher sent `initialize`, `session/new`, and `session/prompt`. Protocol version 1. Stop reason `end_turn`. The reply was the single word `pong`. No `session/request_permission` arrived. The turn took about 21 seconds. `hermes acp --check` had already printed its success line. The transcript stays out of git.

   Still blocking for any slice that uses tools. This spike did not raise a permission request, so the open-ask window is unmeasured. The profile has no `approvals.timeout` set. The harness default for that setting is 300 seconds. That number was read from the harness, not from an ask left open. Do not treat 300 as a measured window.

   The same profile's `terminal.backend` is `ssh`. The ACP process was local, and no tool ran. A later slice that uses tools on that setting runs them on the SSH target. That is item 12 even though the command line is local `hermes acp`. Do not send that slice. Do not print the target. Do not edit `<hermes-home>/config.yaml` to change the backend unless the user asks. Do not create a second profile to get around it.

   The live Hermes permission-window spike is deferred while `terminal.backend` is `ssh`. That spike would spend another paid call, can run a command over SSH, and opens another desktop chat. It does not unblock anything while the backend stays `ssh`. Until the backend is local, Hermes is a no-tool reviewer only.

   Any future `hermes acp` spike uses a kept directory, never `/tmp`. The Hermes desktop chat bound to `--cwd` is expected. Do not delete that directory out from under the chat. Leave that chat, or delete it in the Hermes app.

   No further paid call, and no tool-using slice, until a spend cap is written into this file.

3. **Grok Build ACP on `<host>`.** No-tool portion measured 2026-12-15. The command was `grok agent stdio` with no other flags. `--always-approve` belongs to `grok agent`, before the `stdio` subcommand. It was not passed. Protocol version 1. Stop reason `end_turn`. The reply was the single word `pong`. No `session/request_permission` arrived. The turn took about 4 seconds. The session also emits private notifications that are not part of the ACP prompt. Do not commit a transcript, and do not copy those notifications into git.

   Still blocking for any slice that uses tools, until a permission request is held open and the window is written down from that run. This row stays open pending that `grok agent stdio` permission-window measurement on `<host>`.

   When that run happens, set `--timeout` above any expected window. The launcher default is 900 seconds. That timeout also bounds the wait for the human's answer, and when it expires the launcher kills the harness. A run left at the default can measure the launcher timeout rather than the harness window.

   No further paid call, and no tool-using slice, until a spend cap is written into this file. Grok Build does not get a tool-using slice until that cap is written down and this window is measured.

4. **Who may approve tool use.** The user approves, for every request the harness actually raises. The calling skill never answers a permission request itself. Tailscale is on hold as of 2026-12-15: it is not installed, and it is not required to see whether the stdio spikes work. The proof of concept listener binds to loopback, for a person at the machine. Do not install Tailscale until a later decision says that is not enough. This row stays open for a remote approver, and it stays blocking for any slice that uses tools, because the open-ask window in items 2 and 3 is still unmeasured.

   The harness sends `session/request_permission` to the calling skill. The calling skill shows that ask to the user and waits. It passes on the harness's own options as they came, and returns the `option_id` the user chose. Never render or pick by `kind`: Hermes offers "Allow for session" with kind `allow_always`, because ACP has no session-scoped kind. The option set changes per request, so a protected write may offer only Allow once and Deny.

   Delivery, proposed 2026-12-13: the tailnet. The decision listener runs inside the calling skill and is published with Tailscale Serve, so it is reachable only inside the tailnet, over HTTPS, at a MagicDNS name. The command text stays inside the tailnet and never reaches a third-party service.

   The approver is identified by Tailscale, not by a secret in the request. Serve adds `Tailscale-User-Login` to the request it proxies, and removes that header when a client sends it, so it cannot be spoofed. There is no shared secret and no default secret to leak. A value with non-ASCII characters may arrive RFC2047 Q-encoded, so decode before matching.

   Rules:

   - Only the user may approve, matched on one exact `Tailscale-User-Login`. Not "anyone on the tailnet".
   - A request with no identity header: deny. That covers Funnel traffic, which carries no identity headers, and tagged devices, which do not get them.
   - Do not use Funnel for this. Do not tag the approver's devices.
   - Do not share the node. A visitor who accepts a share does get identity headers, and the exact-login rule is what stops them.
   - A grant or ACL may also limit which devices reach the decision port. That is a second layer, not the first.
   - The ask cannot be delivered: deny at once.
   - No answer inside the window: let the harness time out, so the user sees a timeout and not a denial.
   - Always-approve is not a pick. Refusing every elevated tool is not a pick either, because edits and commands are the work.
   - Elevated or not is the harness's call. The slip does not classify commands.

   What the user sees is every ask the harness makes, not every dangerous command. A harness can decide not to ask at all: `<hermes-profile>` may carry a `command_allowlist` in its config, and a user may have saved an "always" approval earlier. A command whose rule is pre-approved that way never produces a request, so the launcher never sees it. Before the first slice, read `command_allowlist` and any saved always-approvals on `<hermes-profile>`, and write down which rules are pre-approved. Measured on one Hermes install: a recursive delete ran with no request at all, because `recursive delete` was in that profile's allowlist.

   The ACP session for the proof of concept stays stdio on `<host>`. If the proposed decision channel leaves the machine, it carries the ask and the answer, never the slice payload. That channel is not part 1 and not part 2. Part 1 is Grok Build working with the Grok Bots on the same account. Part 2 is a Grok Bot handing a slice to local `<hermes-profile>`. The slip never starts or touches a Hermes agent on any other host unless a later decision opens item 12.

   Async needs a longer window than the default. `approvals.timeout` on `<hermes-profile>` is 300 s, and it is the same knob the CLI and gateway prompts use, and the bound on the human-wait and authorization-gate locks. Write the number down before the first async slice, and expect the turn to sit blocked for that long.

   The calling skill is a resident process for the life of the slice, not a one-shot. It keeps the stdio session and its own event loop alive while it waits, and the decision listener lives in that same process.

   Tailscale stays a proposal. It is not installed on `<host>` or on the approver's devices. Installing it waits until a later decision says the loopback listener is not enough. Do not start it from this repository's work.

   Still open: the window number; the channel for the ping that says an ask is waiting, since Tailscale has no push primitive, so the ping carries no command text and goes over a channel that already exists; and whether the profile used for slices keeps its `command_allowlist`. An empty allowlist means every dangerous rule asks, which is what "the user can approve or disapprove elevated commands" requires, at the cost of more asks.

   The experimental launcher has known issues, listed in [THIS-WEEK.md](THIS-WEEK.md). A second reader reviewed `launcher/slip_launch.py` at `be17f05` / `cdde4da` on 2026-12-23. For the documented loopback setup there are no High issues. The 18 unit tests passed. Three gaps stay noted: rehearsal trust, a missing `Origin`, and uncapped `Content-Length`. Two Medium findings stay open: `--timeout` can cut off the human wait and kill the harness, and `SLIP_APPROVER_LOGIN` without `--rehearsal-login` returns 403 to loopback browser requests. This row stays open until the channel is decided and the window in items 2 and 3 is measured.

## Needed before that part, not before the spike

5. **OpenRouter entry.** This item only matters when `<hermes-profile>` is attached to a paid model. Before any OpenRouter call, `<hermes-profile>` needs a provider entry. Pin the provider name, the model id, and a spend cap. The cap is a number of requests or a dollar ceiling, written down before the call. The same written cap is required before any paid model. No spend cap is written in this file yet. No further paid call, and no tool-using slice, until that cap is written here. The two no-tool spikes were the approved prompts.

6. **OpenClaw harness id.** Read the installed `acpx` catalog and see whether `grok` or `hermes` is already a target. `grok` means the Grok Build harness (`grok agent stdio`). Grok Bot has no harness id. The OpenClaw skill either names that id or launches the process itself. Do not write both.

7. **OpenClaw install path.** Choices are a skill under the OpenClaw workspace, a user skill, or only an `acpx` config entry with no skill file. Pick after item 6.

8. **Ledger.** Hermes may already have `<hermes-home>/kanban.db` and `<hermes-home>/projects.db`. Decide whether this week's slices stay in `docs/THIS-WEEK.md` or move into one of those databases. Do not create a third store in this pass.

9. **Loop bound.** Marker picked 2026-12-13: a `Slip-Hop: <n>/<max> from <caller>` line at the start of the slice. `launcher/slip_launch.py` stamps one on every slice it sends, and refuses to start anything when the slice already carries a marker at or above the limit, so a reply cannot hop back by itself. `--user-asked-hop` is the only way past it, and it raises the limit by one. Measured: a marked slice is refused with exit code 3 before the harness process starts. The called side still has to honour the marker, which is why all four skill contracts name it. This row stays open until those skills are implemented. The marker stops an accidental loop, not a deliberate one: an agent that rewrites the slice without the marker can still hop.

10. **Localhost serve.** Port, bind address, and where the `grok agent serve` secret lives (not in git) are required only if stdio is not enough. Stdio is enough for the first spike. That process belongs to Grok Build. The bind address stays on localhost.

11. **Git credential on `<host>`.** A push from `<host>` needs a credential that already lives on that machine. Do not copy a token into the repo to solve that.

12. **Reaching a Hermes agent that is not on `<host>`.** Later and optional. The proof of concept does not use it. Part 2 is local `<hermes-profile>` on `<host>`. Candidate: carry the same stdio session over SSH, `ssh <hermes-host> hermes acp`, which needs no port and no shared secret. Measure whether the session behaves the same over an SSH pipe, including a permission request left open for a long time, only after a later decision opens this item. A tailnet WebSocket is a later candidate, with node identity instead of a shared secret. Until then the slip never starts or touches a Hermes agent on any other host.

13. **Grok Build to Grok Bot.** Measured 2026-12-15: there is no supported send path from Grok Build to a Grok Bot. Grok Bot is not an ACP server. The desktop app has no send command this launcher can call, and its auth store is sealed by the app. Do not read that store. Do not impersonate a bot. Do not invent a private API client. Part 1 stays open until a supported channel exists. This row blocks part 1 only. It does not block the Hermes no-tool spike, which is item 2.
