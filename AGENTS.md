# Agent rules

Read [README.md](README.md), then [docs/STACK.md](docs/STACK.md).

This repo is the layout, the skill contracts, and one experimental launcher. Do not install the skills. `launcher/slip_launch.py` is already here. Do not add more application code unless a task says so. Leave that launcher experimental until the blocking spikes for items 2 and 3 in [docs/OPEN.md](docs/OPEN.md) are done and it has had a security review.

Match the existing style: plain words, short sections, one job per part. A later change belongs in the part that already owns that job.

## Trust

- One hop unless the user asks for another.
- Do not turn on always-approve. The called harness asks the user before it edits or runs a command.
- Do not put secrets in git. That includes tokens, `.env` values, OAuth files, and auth files. Do not print them. `.gitignore` already names the common filenames.
- Do not copy a key out of one harness to call another.
- Do not send slip traffic through Discord.
- The slip never starts or touches a Hermes agent on any other host unless a later decision opens item 12 in [docs/OPEN.md](docs/OPEN.md). Do not touch `<other-host>`. Do not move a Hermes install between machines. Do not edit `<openclaw-home>` for `<openclaw-agent>` until a later task says so.

## Public text

Use the placeholders in the README. Do not write personal names, email addresses, hostnames, home directory paths, or account ids into the docs.
