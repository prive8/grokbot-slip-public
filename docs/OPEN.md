# Open items

A row marked blocking stops the coding slices in [THIS-WEEK.md](THIS-WEEK.md). The others can wait until the part that needs them. Resolved rows do not block.

Names in angle brackets are placeholders. They are defined in [README.md](../README.md).

## Resolved

1. **Model name.** Resolved 2026-12-13, and restated the same day: the Hermes side names no model. A slice carries no model id and no provider, and the Hermes side answers with whatever `<hermes-profile>` serves, online or local. An earlier draft treated M3 as the default. That default is withdrawn on purpose. The Hermes side stays model-agnostic. Do not edit `<hermes-home>/config.yaml` to force names to match.

## Blocking

2. **Hermes ACP on `<host>`.** Confirm plain local `hermes acp` starts, opens a session, and answers one prompt with `<hermes-profile>`'s own provider. No SSH. The profile is on the same machine as Grok Build and Grok Bot. Record the exact command, the working directory, and whether the session can see the Hermes tools. Also record how long a permission request can stay open before the session or the turn is killed, because the async proposal in item 4 depends on it. Keep that note out of git if it contains a home path or account data. This is the spike, not a design guess. A Hermes agent on any other host is item 12, later and optional.

3. **Grok Build ACP on `<host>`.** Confirm `grok agent stdio` starts a session and answers one prompt. Record the exact flags. Do not add `--always-approve` in that spike.

4. **Who may approve tool use.** Proposed 2026-12-13: the user, asynchronously, for every request. The calling skill never answers a permission request itself. Tailscale as the approval channel is not decided. This row stays open, and it stays blocking until the channel is decided and the window below is written down.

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

   Tailscale is proposed, not decided. It is not installed on `<host>` or on the approver's devices. Installing it waits until this row is decided.

   Still open: the window number; the channel for the ping that says an ask is waiting, since Tailscale has no push primitive, so the ping carries no command text and goes over a channel that already exists; and whether the profile used for slices keeps its `command_allowlist`. An empty allowlist means every dangerous rule asks, which is what "the user can approve or disapprove elevated commands" requires, at the cost of more asks.

   The experimental launcher has known issues, listed in [THIS-WEEK.md](THIS-WEEK.md). This row stays open until the channel is decided and those issues have had a security review.

## Needed before that part, not before the spike

5. **OpenRouter entry.** This item only matters when `<hermes-profile>` is attached to a paid model. Before any OpenRouter call, `<hermes-profile>` needs a provider entry. Pin the provider name, the model id, and a spend cap. The cap is a number of requests or a dollar ceiling, written down before the call. The same written cap is required before any paid model.

6. **OpenClaw harness id.** Read the installed `acpx` catalog and see whether `grok` or `hermes` is already a target. `grok` means the Grok Build harness (`grok agent stdio`). Grok Bot has no harness id. The OpenClaw skill either names that id or launches the process itself. Do not write both.

7. **OpenClaw install path.** Choices are a skill under the OpenClaw workspace, a user skill, or only an `acpx` config entry with no skill file. Pick after item 6.

8. **Ledger.** Hermes may already have `<hermes-home>/kanban.db` and `<hermes-home>/projects.db`. Decide whether this week's slices stay in `docs/THIS-WEEK.md` or move into one of those databases. Do not create a third store in this pass.

9. **Loop bound.** Marker picked 2026-12-13: a `Slip-Hop: <n>/<max> from <caller>` line at the start of the slice. `launcher/slip_launch.py` stamps one on every slice it sends, and refuses to start anything when the slice already carries a marker at or above the limit, so a reply cannot hop back by itself. `--user-asked-hop` is the only way past it, and it raises the limit by one. Measured: a marked slice is refused with exit code 3 before the harness process starts. The called side still has to honour the marker, which is why all four skill contracts name it. This row stays open until those skills are implemented. The marker stops an accidental loop, not a deliberate one: an agent that rewrites the slice without the marker can still hop.

10. **Localhost serve.** Port, bind address, and where the `grok agent serve` secret lives (not in git) are required only if stdio is not enough. Stdio is enough for the first spike. That process belongs to Grok Build. The bind address stays on localhost.

11. **Git credential on `<host>`.** A push from `<host>` needs a credential that already lives on that machine. Do not copy a token into the repo to solve that.

12. **Reaching a Hermes agent that is not on `<host>`.** Later and optional. The proof of concept does not use it. Part 2 is local `<hermes-profile>` on `<host>`. Candidate: carry the same stdio session over SSH, `ssh <hermes-host> hermes acp`, which needs no port and no shared secret. Measure whether the session behaves the same over an SSH pipe, including a permission request left open for a long time, only after a later decision opens this item. A tailnet WebSocket is a later candidate, with node identity instead of a shared secret. Until then the slip never starts or touches a Hermes agent on any other host.

13. **Grok Build to Grok Bot.** Part 1 is Grok Build working directly with the Grok Bots on the same account, and Grok Bot is not an ACP server. Measure what a Grok Build slice can start to reach a Grok Bot: a process on the same account, an existing harness id, or nothing yet. Do not write a launcher for it before that measurement.
