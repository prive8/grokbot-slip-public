# This week

This project is two parts. Part 1 is Grok Build working directly with the Grok Bots on the same account. Part 2 is a Grok Bot handing a slice to local `<hermes-profile>` on `<host>`, with plain `hermes acp` and no model id. Hermes is the first priority. OpenClaw stays as a secondary harness, and its skill mirrors the Hermes skill.

Items 2 and 3 each answered one prompt that forbade tools. See [OPEN.md](OPEN.md). A slice that uses tools is still blocked: the permission window is unmeasured, and the profile used for the Hermes spike has `terminal.backend: ssh`. The live Hermes permission-window spike is deferred while that backend stays `ssh`. No further paid call, and no tool-using slice, until a spend cap is written into [OPEN.md](OPEN.md). Discord is that profile's messaging channel. Grok Build and Grok Bot do not join it. Tailscale is on hold. Edit this repository only. An earlier private copy is not the design and is expected to be removed.

Grok Build is a coder in its own right, with equal or greater weight than Grok Bot. Grok Bot plans and reviews.

Names in angle brackets are placeholders. They are defined in [README.md](../README.md).

## Now

| Part | Work | Owner |
| --- | --- | --- |
| Repo | This repository, with this layout | Grok Bot, this session |
| Stack | Eight parts in [STACK.md](STACK.md) | Grok Bot, this session |
| Skills | Contracts only, under `skills/grok-build`, `skills/grokbot`, `skills/hermes`, and `skills/openclaw`. Not installed | Grok Bot, this session |
| Open items | [OPEN.md](OPEN.md). Item 1 is resolved. Items 2 and 3 answered a no-tool prompt. Tool use, the permission window, and part 1 stay open. | Grok Bot, this session |
| Launcher | `launcher/slip_launch.py`, experimental. Default listen port is 9473. Fail-closed tests are in `launcher/test_slip_launch.py`. Known issues are below. | Grok Bot, this session |
| Spikes | One no-tool prompt each through `hermes acp` and `grok agent stdio`. Transcripts stayed out of git. | Grok Bot, this session |

## Known launcher issues

`launcher/slip_launch.py` stays experimental until a slice that uses tools has a measured permission window. A second reader has now reviewed the file. Run the tests with `python3 -m unittest discover -s launcher -p 'test_*.py'` from the repository root. They do not start a live harness.

Changed with the no-tool spikes:

- The default port is 9473. Port 8787 is the Grok Bot desktop app's loopback login callback.
- The startup log names `/healthz` and `/ask/<id>`. It does not tell anyone to run `tailscale serve`.

Changed 2026-12-15, after a review of the three issues that were listed here:

- Every request now checks its `Host`, and `POST /decide/<id>` now checks its `Origin`. A request is served only when the `Host` is a name this listener serves, and, when an `Origin` is present, only when that origin is served here. The listener serves its own bind address and the loopback names. A reverse proxy in front of it needs `--allowed-host` and `--allowed-origin` for the name that proxy serves.
- `--rehearsal-login` still treats a loopback request with no identity header as that login. The `Host` and `Origin` checks stop a page in a browser on this machine from reaching it only when the request carries `Origin`. Do not publish that listener. Tailscale is on hold, and Serve would connect to the local bind address.
- `--max-hops` is clamped to 8. Values below 1 are raised to 1. A slice that already carries a marker at the ceiling is refused even with `--user-asked-hop`.
- An ask is answered once. A second answer that arrives while the first is on its way to the harness is refused with 409, so the harness receives one answer per request.

A second reader reviewed `launcher/slip_launch.py` at `be17f05` / `cdde4da` on 2026-12-23. For the documented loopback setup there are no High issues. The 18 unit tests passed. That review does not change the launcher.

Three gaps stay noted. None of them need a launcher change in this follow-up:

- `--rehearsal-login` still treats a loopback request with no identity header as the approver. Do not pass that flag. Do not publish the listener.
- A request with no `Origin` is allowed on purpose. That is safe only while the listener stays on loopback and a real approver header is required. The `Host` and `Origin` checks stop a page in a browser on this machine only when the request carries `Origin`.
- `Content-Length` is still uncapped. On loopback that is the person at the machine. Leave it noted.

Two Medium findings from that review stay open:

- `--timeout` defaults to 900 seconds and also bounds the wait for the human's answer. When it expires the launcher kills the harness. That matters for the item 3 measurement: set `--timeout` above any expected window, or the measured number is the launcher timeout.
- `SLIP_APPROVER_LOGIN` without `--rehearsal-login` starts a listener that returns 403 to every loopback browser request. The person at the machine cannot answer. This fails closed. It is not an approval bypass.

Still open:

- The `--allowed-host` and `--allowed-origin` path for a published listener is written and tested against a fake client, not against a real proxy. Tailscale is on hold, so there is nothing to test it against yet.
- A request with no `Origin` header is answered on its identity alone. That is right for a client that is not a browser. It was not tested against a browser that omits `Origin`.
- The ceiling of 8 hops was picked by the author. Nobody has decided that number.

## Working folder

Any future `hermes acp` spike uses a kept directory, never `/tmp`. The Hermes desktop chat bound to `--cwd` is expected. Do not delete that directory out from under the chat. Leave that chat, or delete it in the Hermes app.

## Next, after the blocking pins

These are the large slices. A no-tool prompt may use the measured commands in [OPEN.md](OPEN.md). A slice that uses tools waits on the still-blocking parts of items 2, 3, and 4. Another paid call, and any tool-using slice, waits on a spend cap written into [OPEN.md](OPEN.md). The two spikes were one prompt each. The live Hermes permission-window spike is deferred while `terminal.backend` is `ssh`.

| Part | Work | Spend |
| --- | --- | --- |
| Transport | No-tool spikes are done. Item 3 stays open pending the `grok agent stdio` permission-window measurement on `<host>`. When that run happens, set `--timeout` above any expected window. The live Hermes permission-window spike is deferred while `terminal.backend` is `ssh`. Do not send a tool-using slice. | No further paid call until a cap is written down. |
| Grok Build skill | Implement the contract in `skills/grok-build/slip/`. Install it only after a tool-using spike has a transcript. The no-tool spike is done. | No further paid call until a cap is written down. |
| Grok Bot skill | Implement the launcher: `hermes acp` or `grok agent stdio`, through approved per-command shell access. Install it only after a tool-using spike has a transcript. Do not pass `--accept-hooks` or `--always-approve`. | No further paid call until a cap is written down. |
| Hermes skill | Implement the launcher into `grok agent stdio`. The contract names no model. | No further paid call until a cap is written down. |
| Part 1 | Item 13 is measured: no supported send path. Do not write a sender. Do not read the desktop auth store. | None. |
| Part 2 | Local `hermes acp` answered a no-tool prompt. A tool-using slice waits while `terminal.backend` is `ssh`. The live Hermes permission-window spike is deferred while that backend stays `ssh`. | No further paid call until a cap is written down. |
| Launcher | A second reader has reviewed the file. The gaps and Medium findings above stay noted. It stays experimental until a tool-using spike has a measured window. | Review is recorded. |
| OpenClaw skill | Measure whether `acpx` already has a Grok Build harness id. Install or write the smaller of the two. | Hermes subscription codes the result of that measurement, or Grok Build when the slice names that harness. Grok Bot reviews it. |
| Ledger | Read the Hermes kanban and projects databases enough to choose: use them, or keep slices in this repo. | Read-only first. No schema change. |

## Later

Not this week.

- OpenRouter as a Hermes provider, then one paid test prompt with a spend cap.
- `grok agent serve` on localhost, with a secret that never enters git.
- A hop from OpenClaw into Hermes, if OpenClaw cannot already do that.
- Remote Hermes over SSH, item 12, if a later decision opens it.
- Installing skills on `<other-host>`, or moving a Hermes install from there.
- Discord as a front end to the slip. It stays the Hermes profile's own channel. Grok Build and Grok Bot do not join it.
- Installing Tailscale before a later decision says the loopback listener is not enough.
- A second Hermes profile.
- Always-approve, or any shared secret, as a default.
- A new task database.
