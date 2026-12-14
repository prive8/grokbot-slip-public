# Agent rules

Read [README.md](README.md), then [docs/STACK.md](docs/STACK.md).

This repo is the layout, the skill contracts, and the launcher. Do not install the skills. Do not add application code unless a task says so.

Match the existing style: plain words, short sections, one job per part. A later change belongs in the part that already owns that job.

## Trust

- One hop unless the user asks for another.
- Do not turn on always-approve. The called harness asks the user before it edits or runs a command.
- Do not put secrets in git. That includes tokens, `.env` values, OAuth files, and auth files. Do not print them. `.gitignore` already names the common filenames.
- Do not copy a key out of one harness to call another.
- Do not send slip traffic through Discord.
- Do not touch `<other-host>`. `<hermes-host>` is the one remote machine the slip may start a harness on. Do not move a Hermes install between machines. Do not edit `<openclaw-home>` for `<openclaw-agent>` until a later task says so.

## Public text

Use the placeholders in the README. Do not write personal names, email addresses, hostnames, home directory paths, or account ids into the docs.
