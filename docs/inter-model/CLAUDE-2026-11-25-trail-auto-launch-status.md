# Status: Trail by default in git folders, and the `rc` front door (Claude, Codex, Kiro)

**Date:** 2026-11-25
**Author:** Claude (Sonnet 5.5)
**Arc: none (ad-hoc)**: tooling outside the ConvMem product arcs. Nothing in the ConvMem tree changed except the untracked handoff files in this folder.
**Authorization:** Ryan, chat, 2026-11-24/25 (aliases, "any folder with a git", every mode x convmem x Trail combination, Claude and Codex first, Kiro next, "proceed according to my request and your judgement").
**Supersedes:** option C ("leave plain clients alone") in `CLAUDE-2026-11-23-trail-code-initiation-handoff.md`.

| Field | Value |
|---|---|
| **State** | `DONE_WITH_KNOWN_GAPS` |
| **Push / PR** | none; the work is outside the repo, in `~/raw`, `~/.zshrc` (one line), `~/.kiro/agents/trail.json` |
| **User guide** | `~/raw/README.md`, section "Trail by default, and the `rc` front door" (the table of all combinations is there) |
| **Backups** | `~/raw/.backup/2026-11-24-trail-auto-shell/`, `2026-11-24-kiro-review-fixes/`, `2026-11-25-rc-review-fixes/`, `2026-11-25-kiro-rc/` |
| **Ryan GATE** | whether `LATEST.md` / `STATUS.md` get a line, and whether anything is committed (neither done) |

## What exists

- **Default behavior:** `claude` and `codex` shell functions (`~/raw/shell/trail-auto.zsh`): git folder -> normal client + Trail (`trail-claude`, `trail-codex`); `~/Projects/convmem` -> `raw-convmem-* --follow`; non-git, `$HOME`/`/` root, subcommands, or `RAW_TRAIL_AUTO=0` -> plain.
- **`rc <claude|codex|kiro>` with `--raw|--normal`, `--convmem|--no-convmem`, `--trail|--no-trail`**: 8 combinations for Claude and Codex, 6 for Kiro (normal mode without convmem is not built: it would need hard-coded server lists).
- **New launchers:** `raw-trail-claude`, `raw-trail-codex`, `raw-trail-kiro`, `trail-claude`, `trail-codex`, `trail-kiro`, `rc`. **New agents:** `raw-trail` (kiro-convmem-trail home), `trail` (`~/.kiro/agents`). **New steering copy:** `~/raw/trail/steering/trail-shell.md`.
- **Fixes to existing code** from two independent Kiro reviews (reports `/tmp/kiro-scratch/REPORT.md`, `REPORT-rc.md`): per-client subcommand skip lists, bare repo and `.git/`, `$HOME`/`/` git root, wider secret filter in `raw-trail-mcp`, accurate fallback wording, `--version` scan, git-only `trail-*`, `rc --rc-print` (not Claude's `--print`), `--last` translation in normal mode, Codex convmem override only when defined.

## Verified

- All `rc --rc-print` mappings (24: three clients x 8); Codex `mcp list` for all 8 combinations; Claude raw combinations by the `init` event; Claude `--disallowedTools=mcp__convmem` (7 -> 0 tools); Kiro `raw-trail-kiro` and `trail-kiro` by real calls (Trail tool loaded and called, correct callers; MCP log shows trail connected, no convmem for the raw one).
- **Ryan, interactive, 2026-11-25:** plain `claude` in a git repo called Trail with no approval prompt and `/mcp` listed trail, convmem and his servers; Codex called Trail and listed it; `rc claude --no-convmem` had no convmem tools; `RAW_TRAIL_AUTO=0 claude` had no trail. The startup banner flashes by (the full-screen UI covers it); `/mcp` is the proof.

## Known gaps

- Not tested: interactive Kiro. Checked 2026-11-25: Ctrl-C and Ctrl-Z through the plain-client subshell (pty test with a stand-in command: the child ends, the shell survives, Ctrl-Z suspends); cold graph builds of 5 to 10 s on the three biggest repos (Ryan's own `trail-checkup`: 8.7 to 10.2 s, 40/40 `rc-check`). No repo big enough to approach the 180 s limit exists under ~/Projects.
- Claude's `init` event lists a varying number of servers in normal mode (timing, about 2.25 s); test by counting `mcp__*` tools after `init`, not server count.
- `trail_trace_calls` can still miss importing callers of names defined twice in other repos (use `trail_find_all`); fixed for ConvMem by the exclusion above. Trail's snapshot is taken at launch from git-tracked files.
- `--last` in `raw-trail-claude` and `raw-trail-kiro` can resume a convmem session (shared home). "Convmem off" hides tools only; its startup instructions and the CLI remain.
- **Added later 2026-11-25:** `rc-check` (40 no-model checks, also run by `raw-selftest`), `trail-checkup`, and per-repo snapshot exclusions (`~/raw/trail/exclude/convmem` skips `docs/chatgpt-pack/*`; the duplicate-name caller blind spot is fixed for ConvMem: `build_ledger_index` callers are now all listed). Cold graph builds on the three biggest repos under ~/Projects (all ConvMem copies, ~1,600 files) take 5 to 10 s, far below the 180 s limit.
- **Crush added 2026-11-25:** `trail-crush`, `raw-trail-crush`, `crush-trail-cfg`, a `crush` shell function, `rc crush` (4 combinations; no convmem launcher exists for Crush; its user config keeps convmem disabled). Tested with real `crush run` calls through both launchers (Trail tool called, config removed afterwards; raw session records show 2 Trail calls) and `rc-check` (now 50 checks, incl. the Crush subcommand drift check). Not tested: the interactive Crush UI (whether Trail tool calls prompt for approval; `permissions.allowed_tools` is set).
- Non-git folders: normal mode never builds a graph; the raw launchers still do (Ryan's call: leave it, git folders are the target).
- Plain `kiro-cli` has no auto function (use `rc kiro` / `trail-kiro`).
- The Kiro review handoffs (`...trail-auto-launch-kiro-review-handoff.md`, `...rc-front-door-kiro-test-handoff.md`) describe the state before the review fixes; the user guide above is current.

## Update 2026-11-25 (late): small-piece reviews and professional pass

- Eight small reviews by DeepSeek Flash (`CLAUDE-2026-11-25-trail-work-small-reviews-pack.md`, R1-R8), each finding verified before acting. Real findings: R7 (secret filter missed ecdsa/dsa keys, `.tfstate.backup`, `.envrc`, `.htpasswd`, `.ppk`, `.s3cfg`) and R8 (`rc-check` started a model client in a bare repo; no cleanup trap). Both fixed; backups in `~/raw/.backup/2026-11-25-r7-secret-filter/`, `...-r8-rc-check/`, `...-professional-pass/`. Rejected as wrong or harmless: R1 `claude help`/`codex mcp-server` skip words; R4 "bare `codex` can hit a shell function" (zsh functions do not reach child bash; the suggested `exec command codex` would fail).
- `rc-check` is now 55 checks: adds the secret-filter-by-name check and a shellcheck run. Still open: interactive Crush UI (approval prompts, `.crush/crush.json` clean after quit); R7 silent `tar` errors (low value); git mode has no file cap by design (180 s build timeout bounds it).
- **Version control (2026-11-25):** `~/raw` is now a local git repo (allowlist `.gitignore`, 3 commits, no remote, secret-pattern scan clean). Non-git test fixtures moved to `/tmp` (rc-check, raw-selftest). These handoffs in `docs/inter-model` stay uncommitted in the ConvMem repo (unrelated to that branch).
- **Crush, interactive (Ryan, 2026-11-25, in ConvMem):** `raw-trail-crush` and plain `crush` (via `trail-crush`) both called Trail with no approval prompt. Remaining untested: interactive Kiro.
- **Kiro, interactive (Ryan, 2026-11-25, in ConvMem):** `rc kiro --trail` called Trail with no approval prompt. All four clients now confirmed interactively; nothing known-untested remains except very large repos.

## Updates 2026-11-25 to 2026-11-26 (appended; the working-tree copy of this file held only these lines)

- **Scale (2026-11-25):** synthetic 20,000-file git repo: cold build 37 s, 150 MB; limit is 180 s.
- **Flag form (2026-11-25):** `claude --raw --trail` etc. (any order; `rc` is the agent entry; no flags = ordinary client). rc-check 86 checks. See ~/raw/README.md, "The flag form".
- **Flag-form reviews (2026-11-25, DeepSeek Flash, pack `CLAUDE-2026-11-25-trail-flag-form-small-reviews-pack.md`, F1-F7):** F1-F5 clean (rc mapping and arguments, normal-mode convmem checks, shell-function flags, no-terminal guard). F6 fixes: skipped checks now counted, failure messages name the command, 10 s timeout on the help probe. F7 fixes (README only): `kiro-cli` has no smart default; old spellings `--no-convmem`/`--no-trail`/`--normal` work only through `rc`; the three flags must be the first arguments; Trail falls back to convmem alone when it cannot build. `rc-check`: 86 passed, 0 failed, 0 skipped.
- **Kiro review of the flag form (2026-11-26, report /tmp/kiro-review/REPORT.md):** K1 (concurrent crush-trail-cfg corrupted crush.json), K2 (two sessions: first exit removed Trail), K3 (own mcp.trail overwritten), K4 (kill -9 left entries), K5 (secret filter gaps), K6 (comment), K7 (--rc-print after client args), K8 (2-day snapshot cleanup) fixed; rc-check 93 passed. Open for Ryan: K9 (Crush without the bash holder, not observed to fail), design questions e1, e5, e6.
- **Decision (Ryan, 2026-11-26):** no content scan of allowed file types; Trail-Code stays local. Name-based deny-list unchanged.
