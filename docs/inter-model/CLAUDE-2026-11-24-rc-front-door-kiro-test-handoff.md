# Handoff: Kiro tests the `rc` front door (mode x convmem x Trail, Claude and Codex)

**Date:** 2026-11-24
**Author:** Claude (Sonnet 5.5)
**For:** a Kiro session (Kiro CLI, Sonnet 5.5), started in `~/Projects/convmem`
**Arc: none (ad-hoc)**: tooling work outside the ConvMem product arcs.
**Authorization:** Ryan, chat, 2026-11-24: wants "raw, raw+convmem, raw+convmem+Trail, raw+Trail, normal+convmem, normal+Trail, normal+convmem+Trail" in every folder; said "forget the non-git rule", "make this work for codex and claude first", "build it before we decide the names"; then asked for this handoff.
**Follows:** `CLAUDE-2026-11-24-trail-auto-launch-kiro-review-handoff.md` (your earlier review; its findings F1-F11 were fixed, see section 2).

> **Update 2026-11-25:** the test was done (Kiro, report `/tmp/kiro-scratch/REPORT-rc.md`) and its findings R1-R4 fixed. Question 1 is answered: normal-mode Claude does get the user servers; the `init` count varies with timing. Current state: `CLAUDE-2026-11-25-trail-auto-launch-status.md`.

## Resume state

| Field | Value |
|---|---|
| **State** | `READY_FOR_TEST` (built and partly verified; nothing half-applied) |
| **Push status** | `local-only`: this file is untracked; the work is outside the ConvMem repo |
| **PR** | `not opened` |
| **Where the work lives** | `~/raw/bin/rc` (new), `raw-trail-claude` (new), `raw-trail-codex` (new), `trail-claude` and `trail-codex` (gained `RC_NO_CONVMEM`), `raw-convmem-trail.sh` and `raw-trail-mcp` (fixes from your last review), `~/raw/shell/trail-auto.zsh` |
| **Backups** | `~/raw/.backup/2026-11-24-trail-auto-shell/` (`~/.zshrc`), `~/raw/.backup/2026-11-24-kiro-review-fixes/` (before the review fixes) |
| **Kiro** | not covered by `rc` yet; Claude and Codex first, by Ryan's choice |

## 1. What was built

`rc` is one front door for 8 combinations per client (Claude Code 2.1.332, codex-cli 0.171.0):

```
rc <claude|codex> [--raw|--normal] [--convmem|--no-convmem] [--trail|--no-trail] [--follow] [--last] [--print] [--] CLIENT-ARGS...
```

Defaults `--normal --convmem --trail`; `--print` prints the command instead of running it. Everything after the switches goes to the client unchanged.

| mode | convmem | Trail | runs |
|---|---|---|---|
| raw | no | no | `raw-claude` / `raw-codex` |
| raw | yes | no | `RAW_CONVMEM_TRAIL=0 raw-convmem-claude` / `-codex` |
| raw | yes | yes | `raw-convmem-claude` / `-codex` |
| raw | no | yes | `raw-trail-claude` / `-codex` (new) |
| normal | yes | no | plain client |
| normal | yes | yes | `trail-claude` / `trail-codex` |
| normal | no | yes | `RC_NO_CONVMEM=1 trail-claude` / `trail-codex` |
| normal | no | no | Claude: `claude --disallowedTools=mcp__convmem`; Codex: `codex -c mcp_servers.convmem.enabled=false` |

"Normal" = your ordinary client (your rules, hooks, plugins, user-level MCP servers; the user-level config already has `convmem`). "Raw" = the launchers that hide those. Convmem is switched off in normal mode by hiding its tools (Claude) or disabling the server (Codex); the server config stays in the user's file.

The zsh functions `claude` and `codex` (`~/raw/shell/trail-auto.zsh`) are **unchanged by this step**: git folder -> `trail-*` (ConvMem folder -> `raw-convmem-* --follow`), subcommands and non-git -> plain. `rc` is separate; names are not decided.

## 2. State of verification (author's own results; re-run what you can)

Verified:
- All 16 client x combination `rc --print` mappings are as the table says.
- Codex, all 8 combinations, `rc codex ... mcp list` in a scratch git repo: raw rows show no user servers, normal rows keep them; convmem `enabled` / `disabled` / absent and `trail` `enabled` / absent as expected.
- Claude, the 4 raw combinations, one `-p` call each, `init` event: servers `connected` and tool counts as expected (convmem 7 tools, Trail 6 tools).
- Claude `--disallowedTools=mcp__convmem` with convmem supplied inline: convmem tools offered 7 -> 0, twice, still `connected`.
- Your earlier findings F1-F11 were fixed (per-client skip lists, bare repo and `.git/`, `$HOME` or `/` as git root, wider secret filter in `raw-trail-mcp`, fallback wording, scan of all args, `local snap`, `timeout -k 5 180`, git-only `trail-*`); F12 left as is.

**Not verified, and why it matters most:**
1. **Claude, normal mode, user servers.** `-p` runs show the `init` event listing a *varying number* of servers for identical settings: 14, 19, 13, and for plain `claude` often **0**. A functional test (ask the model to call `convmem` `stats`) answered "no such tool" in all 4 normal combinations, even with convmem on. Author's reading: the user's ~20 servers connect after `init`, a race in `-p` mode, and deterministic checks must use few fast servers. This is a hypothesis; a bisect over environment variables found no culprit (results were noise: all vars gave 13 servers, none gave 19). **If you can show that normal-mode Claude in a real session does not get convmem/user servers, or does, that is the most valuable finding.**
2. Interactive behavior: whether `--allowedTools` and `approval_mode` auto-approve Trail's tools in the TUI; TTY and signals in the zsh subshell; user-passed `--append-system-prompt` / `--allowedTools` versus Trail's.
3. Normal-mode convmem off for Claude with the *real* user config (only the inline case was tested).
4. A very large git repo (build time, the 180 s timeout, the orphaned-build question).
5. Kiro: not wired.

## 3. Your job: independent testing and review

Read-only toward Ryan's config and repos; you may run the launchers. **Do not edit any file under `~/raw`, `~/.zshrc`, `~/.claude.json`, `~/.codex/config.toml`, `~/.kiro/settings/mcp.json`, `~/.claude/settings.json`, and do not touch the ConvMem tree.** Report only.

Do, in this order:
1. **Re-run the mapping and Codex tables** (no model call): `rc <client> --print` for all 16, and `rc codex --<mode> --<cm> --<trail> mcp list </dev/null` in a scratch git repo for all 8. Say where your results differ from section 2.
2. **Resolve question 1 above** with at most 6 model calls in total: decide whether the `init` count is a timing race (for example, run the same plain `claude -p ... --output-format stream-json --verbose` several times and compare counts and times; check whether `claude mcp list` shows the user servers and their status; compare `--max-turns`; try waiting for a tool call) and find a deterministic way to test "normal mode has convmem / has not". Report what is reliable and what is not.
3. **Review the code** (`rc`, `raw-trail-claude`, `raw-trail-codex`, `trail-claude`, `trail-codex`, the diff of `raw-convmem-trail.sh` against the backup): quoting and empty arrays, `--` handling, `rc` switches colliding with client flags (for example a client option named `--raw` or `--last`), `--follow`/`--last` accepted but ignored in normal mode (is the message right?), the `env` use (never `env command ...`), whether `raw-trail-claude` using the `claude-convmem` home leaks convmem permissions or anything else when convmem is absent, `raw-trail-codex` using the plain raw home, behavior when Trail cannot be built (each of the 4 Trail combinations must end in a working client with an accurate notice).
4. **Fallback matrix** (stub clients on PATH are fine, as in your last review): empty repo, bare repo, `.git/`, non-git folder, `$HOME` root, `RAW_CONVMEM_TRAIL=0`, `--version`: for each of the 4 Trail combinations x 2 clients, which client command is finally run and with what arguments.
5. Check the claims in sections 1 and 2 against the files.

## 4. Gotchas

- **Secrets.** `~/.claude.json`, `~/.codex/config.toml`, `~/.kiro/settings/mcp.json`, `~/.claude/settings.json` hold plaintext API keys. Never read or print them. Server names only: `python3 -I ~/tmp/codex-review/tools/plain-config-names.py`. `grep -c` on a key name is fine.
- **Inherited environment.** Run Claude from inside another Claude session only with `env -u` for all `CLAUDE*` / `ANTHROPIC*` variables; otherwise MCP servers are dropped silently. The `CLAUDE_CONFIG_DIR` of the outer session may point at a raw home.
- **Scratch only.** Use your own scratchpad and `git init` a tiny repo with two Python files. Not `$HOME`, not `~/tmp/kiro-tester/`, not the ConvMem repo for client starts. Trail graph snapshots land in `~/raw/.homes/trail-cache/`; list the entries you created in your report (the author deleted the earlier ones).
- **Model calls:** at most 6 (section 3 step 2) plus at most one per client for anything else. Codex `exec` needs `</dev/null`. Do not run `raw-selftest`.
- **ConvMem `ask`** can send corpus text to an outside model: do not call it.
- `claude -p` without `</dev/null` prints "no stdin data received in 3s" and waits; harmless but slow.

## 5. Output contract

One report file in your scratchpad (path in your final message): (a) findings table: id, severity (`bug` / `risk` / `nit`), file:line, what is wrong, evidence (command and output), suggested fix; (b) a short verdict on question 1 with the evidence; (c) the section 1 and 2 claims you could not confirm; (d) state you changed (should be only scratch files and cache entries; list them). Mark guesses as guesses; say what you did not test.

## 6. Prompt to give Kiro

```
You are testing and reviewing someone else's work. Do not edit anything under ~/raw, ~/.zshrc or the ConvMem repo, do not commit or push, and do not read ~/.claude.json, ~/.codex/config.toml, ~/.kiro/settings/mcp.json or ~/.claude/settings.json.

Start in ~/Projects/convmem. Read docs/inter-model/CLAUDE-2026-11-24-rc-front-door-kiro-test-handoff.md completely, then ~/raw/bin/rc, raw-trail-claude, raw-trail-codex, trail-claude, trail-codex and raw-convmem-trail.sh (all in ~/raw/bin). Follow section 3 in order and section 4 (gotchas). Test in a scratch git repo in your scratchpad, with at most the model calls the handoff allows. Do not trust the handoff's own results: re-run what you can, and say plainly what you could not confirm. The most valuable result is a verdict on question 1 in section 2 (do normal-mode Claude sessions get the user's servers and convmem, and how can that be tested reliably?).

Write the report in the format of section 5 to a file in your scratchpad.
```
