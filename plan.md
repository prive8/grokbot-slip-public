# Safer route for grokbot-slip

## Where things stand

`main` on `prive8/grokbot-slip-public` is `9f39a76`, merge of pull request #2 from `hermes/launcher-hardening`. The hardening commit `cdde4da` is on `main`. The local clone is still at `3fc5ff1` until it is fast-forwarded. Do not rewrite either commit.

The merged work changes three files: `launcher/slip_launch.py`, `launcher/test_slip_launch.py`, and `docs/THIS-WEEK.md`. The hardening commit itself is `prive8 <prive8@users.noreply.github.com>`. The merge commit is `prive8 <prive8@users.noreply.github.com>`.

That commit does four things:

- Every listener request must carry a `Host` this process serves. `POST /decide/<id>` also refuses a foreign `Origin`. A request with no `Origin` is still decided by identity alone.
- `--max-hops` is clamped to 1..8. A marker already at 8 is refused even with `--user-asked-hop`. The default stays 1.
- An ask is claimed before the answer is sent, so two posts cannot both reach the harness. A failed send clears the claim.
- The week notes say this was the author's own review, the proxy flags are untested against a real proxy, a browser that omits `Origin` was not tested, and the ceiling of 8 was not decided by anyone else.

## Second read of that branch

The checks match the commit message. A page that rebinds some other name to loopback fails the `Host` check. A cross-site browser post fails the `Origin` check. Tests cover the ceiling, a second answer, a foreign host, a foreign origin, a client with no origin, rehearsal still needing a served host, and a named proxy host plus origin.

Three gaps stay. None of them need a launcher change:

- `--rehearsal-login` still treats a loopback request with no identity header as the approver. Do not pass that flag. Do not publish the listener.
- A request with no `Origin` is allowed on purpose. That is safe only while the listener stays on loopback and a real approver header is required.
- `Content-Length` is still uncapped. On loopback that is the person at the machine. Leave it noted. Do not block the merge on it.

This read is the second reader the week notes asked for. The notes on `main` still say the review was the author's own, because that sentence was written before this read. Record the second read in a small follow-up on `main`. Do not add more launcher behavior in that follow-up.

## Goals, and what is already done

The project is two slips. Hermes is first. OpenClaw is secondary. The caller starts the other harness and does not take its key.

1. Grok Build works with the Grok Bots on the same account. Measured: there is no supported send path. Do not build one.
2. A Grok Bot hands a slice to the local Hermes profile with plain `hermes acp`, no model id, no SSH in the command.

Done and staying done:

- Public layout, MIT license, four skill contracts, none installed.
- Hermes side names no model. Do not edit `config.yaml` to force a name.
- Both no-tool spikes answered `pong`. Hermes took about 21 seconds. Grok Build took about 4 seconds. Neither raised a permission request.
- Listener default is loopback port 9473. Six fail-closed tests were already on `main`. The branch adds the rest.
- Discord stays the Hermes profile's own channel. Tailscale stays uninstalled.

## Restraints the next route has to keep

- Do not create a second Hermes profile.
- Do not edit `config.yaml`, including `terminal.backend`, unless a later decision says so.
- That backend is `ssh`. A tool-using slice on this profile runs commands on the SSH target. Do not print the target. Do not send that slice.
- Do not pass `--accept-hooks` or `--always-approve`.
- Do not install Tailscale, and do not install the skills.
- Do not read the Grok Bot auth store or invent a sender.
- Do not touch the other host, move dad-hermes, or edit the OpenClaw agent.
- Edit the public repo only. The private repo is expected to be deleted.
- No spend cap is written down. The two spikes were the approved prompts. No further paid call until a cap is written into `docs/OPEN.md`.
- `hermes acp` creates a real Hermes desktop chat bound to `--cwd`. The `pong` chat is that spike. Deleting `/tmp/slip-spikes` is why later messages in it were refused. Leave that chat, or delete it in the Hermes app. Do not recreate `/tmp/slip-spikes` in order to keep using it.

## The route change

The old next step was a live permission-window spike on Hermes, then tool-using slices. That step spends another paid call, can run a command over SSH, and opens another desktop chat. It does not unblock anything while the terminal backend stays `ssh`. Drop it from this week.

Until the terminal backend is local, Hermes is a no-tool reviewer only. It does not code. Grok Build is the only harness whose tools stay on this machine, and even Grok Build does not get a tool-using slice until a spend cap is written down and its own permission window is measured with a harmless local file. Part 1, OpenClaw, and the kanban-versus-repo ledger wait. They do not unblock the slip.

The one decision that reopens Hermes as the coder is changing this profile's `terminal.backend` to `local`. That would also change where Discord-driven Hermes commands run. It is not part of this route. A second profile is not the workaround.

## Work in this route

The user asked to add this plan to the repo. That replaces the separate docs-only commit.

1. Fast-forward the local clone of `prive8/grokbot-slip-public` to `9f39a76`.
2. Add `plan.md` at the repository root, the text of this plan. In that copy, replace the merge-commit author line that contains a personal name and a GitHub account id with `prive8 <prive8@users.noreply.github.com>`. The public-text rule already forbids that name and id. Leave the rest of the plan as written.
3. Commit `plan.md` only and push it to `main`. No force-push. Do not change the launcher, `docs/THIS-WEEK.md`, or `docs/OPEN.md` in this commit.
4. Stop. No new spike, no skill install, no Tailscale, no config edit.

## Not in this route

- Holding a Hermes permission request open.
- A tool-using slice on the current profile.
- A Grok Bot sender, an OpenClaw harness measurement, a new task database, or another paid prompt.
- Rewriting the `3fc5ff1` author line.
