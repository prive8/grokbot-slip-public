# Agent rules

Read [README.md](README.md), then [docs/STACK.md](docs/STACK.md).

This repo is the layout, the skill contracts, and one experimental launcher. Do not install the skills. `launcher/slip_launch.py` is already here. Do not add more application code unless a task says so. Items 2 and 3 in [docs/OPEN.md](docs/OPEN.md) answered a no-tool prompt. Leave the launcher experimental until a tool-using spike has measured the permission window and the known issues in [docs/THIS-WEEK.md](docs/THIS-WEEK.md) have had a security review.

Match the existing style: plain words, short sections, one job per part. A later change belongs in the part that already owns that job.

## Trust

- One hop unless the user asks for another.
- Do not turn on always-approve. Do not pass `--always-approve` to `grok agent`, and do not pass `--accept-hooks` to `hermes acp`. The called harness asks the user before it edits or runs a command.
- Do not put secrets in git. That includes tokens, `.env` values, OAuth files, and auth files. Do not print them. `.gitignore` already names the common filenames. Do not read the Grok Bot desktop auth store.
- Do not copy a key out of one harness to call another.
- Discord is the Hermes profile's own messaging channel. Do not connect Grok Build or Grok Bot to it, and do not send slip traffic through it.
- Do not install Tailscale. It is on hold until a later decision says the loopback listener is not enough.
- Before a slice that uses tools, read the profile's terminal backend. If it is not local, do not send the slice, and do not print the target.
- The slip never starts or touches a Hermes agent on any other host unless a later decision opens item 12 in [docs/OPEN.md](docs/OPEN.md). Do not touch `<other-host>`. Do not move a Hermes install between machines. Do not edit `<openclaw-home>` for `<openclaw-agent>` until a later task says so.
- Edit this repository only. An earlier private copy is not the design and is expected to be removed.

## Public text

Use the placeholders in the README. Do not write personal names, email addresses, hostnames, home directory paths, or account ids into the docs.
