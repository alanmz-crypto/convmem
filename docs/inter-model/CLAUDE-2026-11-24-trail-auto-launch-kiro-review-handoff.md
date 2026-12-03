# Handoff: Kiro reviews the Trail auto-launch wiring (read-only review)

**Date:** 2026-11-24
**Author:** Claude (Sonnet 5.5)
**For:** a Kiro session (Kiro CLI, Sonnet 5.5), started in `~/Projects/convmem`
**Arc: none (ad-hoc)**: tooling work outside the ConvMem product arcs.
**Authorization:** Ryan, chat, 2026-11-24: "Shell aliases" for ConvMem, then "any folder with a git to launch Trail-Code with an opt out option, not just convmem", then "give kiro a handoff with prompt to review your work".
**Follows:** `CLAUDE-2026-11-23-trail-code-initiation-handoff.md` (Ryan chose option C there; this work replaces C for git folders).

> **Update 2026-11-25:** the review was done (Kiro, 12 findings) and its fixes applied; the current state is in `CLAUDE-2026-11-25-trail-auto-launch-status.md`. This file describes the code before those fixes.

## Resume state

| Field | Value |
|---|---|
| **State** | `READY_FOR_REVIEW` (work finished and lightly tested; nothing half-applied) |
| **Push status** | `local-only`: this file is untracked; the work is outside the ConvMem repo |
| **PR** | `not opened` |
| **Where the work lives** | `~/raw/shell/trail-auto.zsh`, `~/raw/bin/trail-claude`, `~/raw/bin/trail-codex`, one line appended to `~/.zshrc` |
| **Backup** | `~/raw/.backup/2026-11-24-trail-auto-shell/zshrc` (the pre-change `~/.zshrc`) |

## 1. What was built

Goal: in any git folder, plain `claude` and `codex` start with the Trail code graph without Ryan choosing a launcher. Opt-out available.

| Where the client is started | What runs |
|---|---|
| `~/Projects/convmem` | `~/raw/bin/raw-convmem-claude --follow` / `raw-convmem-codex --follow` (convmem MCP + Trail; the folder's rules on, global rules off) |
| Any other git work tree | `~/raw/bin/trail-claude` / `trail-codex`: the normal client plus Trail only (`--mcp-config=` / `-c mcp_servers.trail...`); the user's own MCP servers, hooks and plugins are not hidden |
| Not a git folder, a subcommand (`mcp`, `plugin`, `update`, `login`, ...), or `RAW_TRAIL_AUTO=0` | plain client, as before |

- `~/raw/shell/trail-auto.zsh`: defines `_trail_auto_mode`, and `claude` and `codex` functions (it removes the old `claude` alias from `~/.zshrc` line 38, which only unset the SSH agent variables).
- `~/raw/bin/trail-claude`, `trail-codex`: bash launchers that source `~/raw/bin/raw-convmem-trail.sh` (existing; `raw_trail_setup` builds/prepares the graph, `raw_trail_steering` prints the steering text) and add Trail to the plain client. If the graph cannot be built they start the plain client.
- Opt-outs: `RAW_TRAIL_AUTO=0 claude`, `command claude`, `RAW_CONVMEM_TRAIL=0`.

## 2. What was tested (by the author), and what was not

Tested:
- `zsh -n` on `.zshrc` and the new file; `bash -n` on both launchers.
- `_trail_auto_mode` in a scratch git repo (-> `trail`), a non-git folder (-> empty), `mcp` as first argument (-> empty), ConvMem (-> `convmem`), `RAW_TRAIL_AUTO=0` (-> empty).
- `trail-codex mcp list` in a scratch git repo: `trail` and the user's own servers listed.
- `trail-claude -p ...` (one model call, scratch repo): `init` event shows `trail` plus all the user's servers `connected`; the model called `mcp__trail__trail_find_code`.
- Plain branch: `claude --version` in a non-git folder and with `RAW_TRAIL_AUTO=0`, `codex --version` with opt-out (after a bug was found and fixed: the first version used `env ... command claude`, and `command` is a shell builtin, so `env` could not run it).

**Not tested:** the `claude` / `codex` shell functions end to end with a real interactive session; `trail-codex` with a real model call; ConvMem path through the new functions (the launchers were tested earlier, directly); a repo with submodules or worktrees; a large repo (graph build time, the 180 s timeout); whether `--allowedTools=a,b,...` really auto-approves all six Trail tools in an interactive session (in `-p` mode the call worked); a prompt or args that start with `-`; behavior when `claude` is invoked with `--resume`/`--continue`; `trail-claude` when the user passes their own `--append-system-prompt` or `--mcp-config`.

## 3. Your job: independent, read-only review

Find what is wrong, risky or missing. **Do not edit any file, do not commit, do not touch `~/.zshrc`, `~/.claude.json`, `~/.codex/config.toml`, `~/.kiro/settings/mcp.json` or `~/.claude/settings.json`.** Report only. Scratch work goes in your scratchpad, never in the ConvMem repo.

Check at least:
1. **Shell correctness** (`trail-auto.zsh`): quoting, `$1` empty or starting with `-`, `unalias` when no alias exists, function vs alias precedence in a fresh `zsh -ic`, the subshell `( unset ...; command claude "$@" )` (does the TUI still get a TTY and signals?), recursion risk (`trail-claude` runs `claude` from PATH inside bash; confirm it never reaches the zsh function).
2. **Subcommand skip list:** is it right for Claude Code 2.1.332 and Codex 0.171.0 (run `claude --help`, `codex --help`)? Anything missing that would break (for example `codex exec`, `resume`, `review`, `--version` handling)? Does putting `-c` options before a codex subcommand work for each?
3. **Claude flag handling:** `--mcp-config=` and `--allowedTools=` are variadic flags in Claude; confirm the `=` form cannot swallow the user's prompt or later flags. Check what happens if the user passes their own `--mcp-config`, `--allowedTools` or `--append-system-prompt`.
4. **Codex:** `-c developer_instructions=...` replaces any developer instructions the user has (the current config has none: verify with `grep -c '^developer_instructions' ~/.codex/config.toml`, do not read the file); `approval_mode` per tool; JSON-in-TOML escaping of the steering text.
5. **Fallback and opt-out:** every path where `raw_trail_setup` returns without `TRAIL_ON` must end in a working plain client. The setup's messages say "starting convmem alone", which is wrong for these launchers: judge how misleading that is.
6. **Hazards from the earlier handoff** (section 4, items 1-3): start-up time (graph builds before the client opens, up to 180 s), the Codex "Transport closed" holder shell (the `TRAIL_ARGV` is reused, verify), environment (`env -i` + repo pinned).
7. **Side effects:** does a plain start in a git folder write anything into the repo? (It should not; the cache is under `~/raw/.homes/trail-cache/`.) Any new network or credentials exposure? Does `trail-claude` change which settings sources or permissions apply?
8. **Scale and safety:** a git repo that is `$HOME` (dotfiles), a repo with a huge file count, a bare repo, a worktree, a submodule.
9. **Claims:** compare the section 1 and section 2 statements above with what the files actually do.

## 4. Gotchas

- **Secrets.** `~/.claude.json`, `~/.codex/config.toml`, `~/.kiro/settings/mcp.json`, `~/.claude/settings.json` hold plaintext API keys. Never `cat`/read/print them. For server names only: `python3 -I ~/tmp/codex-review/tools/plain-config-names.py`.
- **Do not start a client in `$HOME` or `~/tmp/kiro-tester/`.** Use your scratchpad and `git init` a tiny repo there (two Python files are enough).
- **Inherited environment.** When running `claude` from inside another Claude session, unset `CLAUDE*` / `ANTHROPIC*` variables with `env -u`, or MCP servers get dropped silently.
- **Model calls:** keep them to a few (one per client at most); `codex exec` needs `</dev/null`.
- **Output filters:** do not `grep -v` words such as "sys"/"user" when reading messages.
- Do not run `raw-selftest` (about 20+ model calls); it is not needed for this review.

## 5. Output contract

Write one report to your scratchpad (path in your final message) with: (a) a findings table: id, severity (`bug` / `risk` / `nit`), file:line, what is wrong, how you know (command and its output), suggested fix; (b) the claims in section 1 and 2 that you could not confirm; (c) anything you did that changed state (should be nothing). Findings only from things you ran or read; mark guesses as guesses.

## 6. Prompt to give Kiro

```
You are reviewing someone else's work, read-only. Do not edit, commit or push anything, and do not read credential files (~/.claude.json, ~/.codex/config.toml, ~/.kiro/settings/mcp.json, ~/.claude/settings.json).

Start in ~/Projects/convmem. Read docs/inter-model/CLAUDE-2026-11-24-trail-auto-launch-kiro-review-handoff.md completely, then the three files it names: ~/raw/shell/trail-auto.zsh, ~/raw/bin/trail-claude, ~/raw/bin/trail-codex (and ~/raw/bin/raw-convmem-trail.sh, which they source). Follow section 3 (what to check) and section 4 (gotchas). Run your own tests in a scratch git repo in your scratchpad; use at most one model call per client.

Report to a file in your scratchpad in the format of section 5: findings with severity, file:line, evidence (the command you ran and its output), and a suggested fix, plus the claims you could not confirm. Say plainly what you did not test. Do not trust the handoff's own test results: re-run what you can.
```
