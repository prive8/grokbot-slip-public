# Open items

A row marked blocking stops the coding slices in [THIS-WEEK.md](THIS-WEEK.md). The others can wait until the part that needs them. Resolved rows do not block.

Names in angle brackets are placeholders. They are defined in [README.md](../README.md).

## Resolved

1. **Model name.** Resolved 2026-12-13. M3 is the default. M4 is an option a slice can name. The model id comes from `<hermes-profile>`. Do not edit `<hermes-home>/config.yaml` to force the names to match.

## Blocking

2. **Hermes ACP on `<host>`.** Confirm `hermes acp` starts, opens a session, and answers one prompt with the profile's own provider. Record the exact command, the working directory, and whether the session can see the Hermes tools. Keep that note out of git if it contains a home path or account data. This is the spike, not a design guess.

3. **Grok Build ACP on `<host>`.** Confirm `grok agent stdio` starts a session and answers one prompt. Record the exact flags. Do not add `--always-approve` in that spike.

4. **Who may approve tool use.** Each harness asks before it edits or runs commands. The slip has to surface that ask to the user, or refuse the tool. Pick one for the first coding slice. Always-approve is not the pick.

## Needed before that part, not before the spike

5. **OpenRouter entry.** Before any OpenRouter call, `<hermes-profile>` needs a provider entry. Pin the provider name, the model id, and a spend cap. The cap is a number of requests or a dollar ceiling, written down before the call. The same written cap is required before any paid model.

6. **OpenClaw harness id.** Read the installed `acpx` catalog and see whether `grok` or `hermes` is already a target. `grok` means the Grok Build harness (`grok agent stdio`). Grok Bot has no harness id. The OpenClaw skill either names that id or launches the process itself. Do not write both.

7. **OpenClaw install path.** Choices are a skill under the OpenClaw workspace, a user skill, or only an `acpx` config entry with no skill file. Pick after item 6.

8. **Ledger.** Hermes may already have `<hermes-home>/kanban.db` and `<hermes-home>/projects.db`. Decide whether this week's slices stay in `docs/THIS-WEEK.md` or move into one of those databases. Do not create a third store in this pass.

9. **Loop bound.** The contract says one hop per user turn. Confirm the calling skill and the called skill enforce that with a marker the other side can see, so a reply does not hop back by itself.

10. **Localhost serve.** Port, bind address, and where the `grok agent serve` secret lives (not in git) are required only if stdio is not enough. Stdio is enough for the first spike. That process belongs to Grok Build. The bind address stays on localhost.

11. **Git credential on `<host>`.** A push from `<host>` needs a credential that already lives on that machine. Do not copy a token into the repo to solve that.
