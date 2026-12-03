# Review pack: Trail-Code wiring, in small pieces (for DeepSeek Flash)

**Date:** 2026-11-25 · **Author:** Claude (Sonnet 5.5) · **Arc: none (ad-hoc)**
**Authorization:** Ryan, chat, 2026-11-25: have DeepSeek Flash review the Trail work, in smaller pieces, until all of it is checked.
**Context:** `CLAUDE-2026-11-25-trail-auto-launch-status.md` (what exists).

## How to use

Give the reviewer ONE piece at a time (paste the "Common rules" block, then the piece). Save its answer as `R<n>.md`; paste it back. Each piece is 1-2 files of 11-140 lines and 3-5 yes/no questions.

Note on Trail: the files live in `~/raw`, which is not a git repo, so plain Trail does not index them. They are small; reading them is faster. Trail helps only for the ConvMem repo (piece 8).

## Common rules (paste first, every time)

```
You are reviewing someone else's shell scripts, read-only.
- Do not edit, create (outside your scratchpad), commit or push anything.
- Never read ~/.claude.json, ~/.codex/config.toml, ~/.kiro/settings/mcp.json, ~/.claude/settings.json, or anything under ~/raw/.homes except trail-cache directory names.
- Do not start claude, codex, kiro-cli or crush. Do not make model calls.
- Answer ONLY the numbered questions. For each: YES / NO / UNSURE, the file:line, and the exact line(s) you relied on. No general advice.
- If you did not run or read something, say "not checked". Do not guess.
- A NO is a finding: add one sentence on what goes wrong and a one-line fix.
Output format: a table | # | answer | file:line | evidence | then a list "Findings".
```

## The pieces

| # | Piece | Files | Why it matters |
|---|---|---|---|
| R1 | zsh routing functions | `~/raw/shell/trail-auto.zsh` | runs on every `claude`/`codex`/`crush` |
| R2 | `rc` dispatcher | `~/raw/bin/rc` | maps 4 clients x modes |
| R3 | shared Trail setup | `~/raw/bin/raw-convmem-trail.sh` | all launchers use it |
| R4 | Claude/Codex launchers | `trail-claude`, `trail-codex`, `raw-trail-claude`, `raw-trail-codex` | flags, fallbacks |
| R5 | Kiro/Crush launchers | `trail-kiro`, `raw-trail-kiro`, `trail-crush`, `raw-trail-crush` | |
| R6 | Crush config helper | `~/raw/bin/crush-trail-cfg` | edits a JSON file in the user's repo |
| R7 | sealed Trail server | `~/raw/bin/raw-trail-mcp` | secret filter, exclusions |
| R8 | test scripts | `rc-check`, `trail-checkup` (and are the checks real?) | |

### R1: `trail-auto.zsh` (47 lines)

Files: `~/raw/shell/trail-auto.zsh`.
1. Does `_trail_auto_mode` return empty for every case where the folder is not inside a git work tree?
2. Does it return empty when the git root is `$HOME` or `/`?
3. When `RAW_TRAIL_AUTO=0`, do all three functions (`claude`, `codex`, `crush`) run the plain client?
4. Is every skip-list word a real subcommand of that client? Check with `claude --help`, `codex --help`, `crush --help` (help only, no starting).
5. Is every `"$@"` quoted, so an argument with spaces survives?

### R2: `rc` (67 lines)

Files: `~/raw/bin/rc`.
1. Does an unknown first word (not claude/codex/kiro/crush) print usage and exit non-zero?
2. Is everything after `--` passed to the client untouched?
3. Does `--convmem` for crush fail with a message (not silently run)?
4. Does `--no-convmem` for kiro in normal mode fail with a message?
5. Does `--rc-print` print a command that, when pasted, would run the same thing? Run `rc claude --rc-print` and the 3 other clients, quote the output.

### R3: `raw-convmem-trail.sh` (82 lines)

Files: `~/raw/bin/raw-convmem-trail.sh`.
1. Does it return with `TRAIL_ON` empty for `--version`, `--help`, `-h`, `-V`, `-v` anywhere in the args?
2. Does it return with `TRAIL_ON` empty when `RAW_CONVMEM_TRAIL=0`?
3. Does it refuse a bare repo, a git root of `$HOME`, and a git root of `/`?
4. Is `--prepare` run from the repo root, with a timeout?
5. Does every early `return 0` print a message that names the right fallback (`$TRAIL_FALLBACK`)?

### R4: Claude and Codex launchers (4 files, 16-24 lines each)

Files: `trail-claude`, `trail-codex`, `raw-trail-claude`, `raw-trail-codex` in `~/raw/bin`.
1. Does each source `raw-convmem-trail.sh` and, when `TRAIL_ON` is empty, start the plain client with the user's arguments unchanged?
2. Do the `trail-*` ones export `RAW_TRAIL_NONGIT=0`, and do the `raw-trail-*` ones not?
3. Is each `"$@"` quoted and each array expansion safe when empty?
4. Does `RC_NO_CONVMEM=1` change anything in `trail-claude` / `trail-codex`, and where?
5. Is there any path where the launcher calls a function or alias named `claude`/`codex` (recursion into the zsh function)?

### R5: Kiro and Crush launchers (4 files, 11-22 lines each)

Files: `trail-kiro`, `raw-trail-kiro`, `trail-crush`, `raw-trail-crush`.
1. Does `trail-crush` / `raw-trail-crush` remove its config changes on exit, interrupt and hangup (look for the `trap`)?
2. Is Crush run as a child, not with `exec` (so the trap can run)?
3. When `TRAIL_ON` is empty do both Crush launchers run plain Crush without touching any config?
4. Does `trail-kiro` pass `--agent trail` (or equivalent) and the user's arguments?
5. Does any of the four write a file inside the user's repo other than `.crush/`?

### R6: `crush-trail-cfg` (54 lines)

Files: `~/raw/bin/crush-trail-cfg`.
1. After `add` then `remove` on a folder that had a `crush.json` with other keys, are those keys restored exactly? (Run it in a scratch folder: make `crush.json` with `{"a":1}`, add, remove, `diff`.)
2. After `add` then `remove` on a folder with no `crush.json`, is nothing left behind except what the helper says it leaves?
3. Does it exit non-zero and change nothing when the server command contains `$`?
4. Does it refuse or survive a `crush.json` that is not valid JSON?
5. Does it use `python3 -I`, and write the file in a way that cannot leave it half-written (temp file + rename), or is that "not checked"?

### R7: `raw-trail-mcp` (108 lines)

Files: `~/raw/bin/raw-trail-mcp`.
1. Does the deny list include `.env*`, private keys (`*.pem`, `id_rsa*`), `.npmrc`, `.netrc`, `.git-credentials`, `*.tfstate`, `credentials.json`? List any common secret file name you think is missing.
2. Does the exclusion `case` skip the per-repo list in `~/raw/trail/exclude/<name>` correctly when the file is absent (empty array, no error under `set -u`)?
3. Does the server run with no network (look for `--unshare-net` or similar) and a read-only view of the repo?
4. Does `--prepare` print the snapshot directory and exit non-zero on failure?
5. Does the snapshot key depend on the visible file list only (so the same repo gives the same key each launch)?

### R8: tests (`rc-check` 140 lines, `trail-checkup` 36 lines)

Files: `~/raw/bin/rc-check`, `~/raw/bin/trail-checkup`.
1. List 5 checks that could pass even when the thing they test is broken (for example: a grep that matches the wrong line, or `|| true`). Quote each.
2. Does `rc-check` start a client or make a model call anywhere? (It should not.)
3. Does it clean up every cache entry and fixture it creates, even on failure (trap)?
4. Does it exit non-zero when any check fails?
5. Does `trail-checkup` run only no-model checks and timed graph builds?

## Order and stop rule

R1 -> R2 -> R3 -> R4 -> R5 -> R6 -> R7 -> R8. After each, paste the answer back; I verify each NO and UNSURE myself before changing anything, because Flash's findings need checking.
