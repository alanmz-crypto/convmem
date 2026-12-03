# Handoff: Kiro reviews and tests the Trail-Code wiring (flag form, all four clients)

**Date:** 2026-11-26
**Author:** Claude (Sonnet 5.5)
**For:** a Kiro session (Kiro CLI, Sonnet 5.5), started in `~/Projects/convmem`
**Arc: none (ad-hoc)**: tooling work outside the ConvMem product arcs.
**Authorization:** Ryan, chat, 2026-11-26: "create a prompted handoff review for Kiro to evaluate your work". Earlier: Trail-Code in Claude Code, Codex, Kiro and Crush with every combination of raw/normal, convmem and Trail; then the flag form ("[client] --flags is fine; you can use rc for the agent").
**Follows:** `CLAUDE-2026-11-25-trail-auto-launch-status.md` (the status of everything), `CLAUDE-2026-11-24-trail-auto-launch-kiro-review-handoff.md` and `CLAUDE-2026-11-24-rc-front-door-kiro-test-handoff.md` (your two earlier reviews; their findings F1-F11 and R1-R4 were fixed).

## Resume state

| Field | Value |
|---|---|
| **State** | `READY_FOR_REVIEW`: built, reviewed in small pieces by DeepSeek Flash (pack 1: R1-R8, pack 2: F1-F7), nothing half-applied |
| **Push status** | `local-only`: `~/raw` is a git repo with no remote (10 commits, head `b61b25f`); a bundle copy of its history is at `~/.config/convmem/raw-bundle/raw-launchers.bundle`. These handoffs are untracked in the ConvMem repo |
| **PR** | `not opened` |
| **Where the work lives** | `~/raw/bin/` (`rc`, `rc-check`, `trail-checkup`, `trail-*`, `raw-trail-*`, `crush-trail-cfg`, `raw-convmem-trail.sh`, `raw-trail-mcp`), `~/raw/shell/trail-auto.zsh` (sourced from the end of `~/.zshrc`), `~/raw/trail/` (steering, exclusions), `~/raw/README.md` |
| **Backups** | `~/raw/.backup/2026-11-24-*` and `2026-11-25-*` (pre-change copies) |
| **Health check** | `~/raw/bin/rc-check`: 86 passed, 0 failed, 0 skipped (no model calls) |

## 1. What was built

The Trail code graph (a sealed, read-only MCP server, `raw-trail-mcp`) wired into four clients. Names: Claude Code 2.1.332, codex-cli 0.171.0, Kiro CLI, Crush.

**The flag form.** Type the client, then add only what you want; the three flags must be the first arguments, in any order:

| you type | you get |
|---|---|
| `claude` (also `codex`, `crush`) | at a terminal: the smart default (Trail in git folders, convmem folder uses `raw-convmem-* --follow`); without a terminal: the real binary |
| `kiro-cli` | always the plain client |
| `claude --trail` | ordinary client + Trail (convmem as the user's own config has it) |
| `claude --raw` | a clean client (no rules, hooks, plugins or other MCP servers) |
| `claude --raw --convmem` / `--raw --trail` / `--raw --convmem --trail` | clean client plus what is named |

- Agents and scripts use `rc <client> <same flags>`; `rc ... --rc-print` prints the command and starts nothing. `rc claude` with no flags is the ordinary client.
- Normal mode cannot add convmem (the user's config supplies it): `--convmem` there only checks that the config has it. Crush has no convmem launcher (`--convmem` is refused). Old spellings (`--no-convmem`, `--no-trail`, `--normal`) work only through `rc`.
- Launchers behind it (names unchanged): `raw-claude`, `raw-convmem-claude`, `raw-trail-claude`, `trail-claude` and the same for codex/kiro/crush where they exist.
- The smart default runs only with a terminal on stdin and stdout, so an agent or script calling `claude` gets the real binary.
- Trail falls back to the plain/convmem-only client with a notice where the graph cannot be built (home or `/` as git root, bare repo, failure, 180 s timeout).
- Crush: `trail-crush` and `raw-trail-crush` add Trail through the folder's `.crush/crush.json` for the life of the session (`crush-trail-cfg add/remove`, trap on exit) and remove it afterwards.

## 2. Verified so far (author's results; re-run what you can)

- `rc-check`: 86 no-model checks: all `rc --rc-print` mappings for four clients and the flag form in any order; Codex `mcp list` for the 8 combinations; shell-function routing in scratch repos; no-terminal guard (stand-in client, no real call); fallbacks (bare repo, non-git, `--version`); `crush-trail-cfg` round trip; secret filter by name (22 names); `shellcheck` clean; no client defines `--raw`, `--convmem` or `--trail`.
- Interactive, by Ryan: plain `claude` and `codex` called Trail with no approval prompt; `raw-trail-crush` and plain `crush` (in ConvMem) called Trail with no approval prompt; `rc kiro --trail` called Trail with no approval prompt.
- Scale: a synthetic 20,000-file git repo built a cold graph in 37 s (150 MB); the real repos build in 7-10 s.
- Reviews: DeepSeek found 2 real defects in pack 1 (secret filter missed `id_ecdsa`, `id_dsa`, `*.tfstate.*`, `.envrc`, `.htpasswd`, `*.ppk`, `.s3cfg`; `rc-check` started a model client) and 3 test/documentation weaknesses in pack 2; all fixed. About a third of its NO answers were wrong and were rejected after checking.

**Not verified, and these matter most:**
1. **The typed flag form in a real terminal.** Only `--rc-print` and stand-in clients have exercised `claude --raw --trail` etc. Nobody has typed them into an interactive zsh and started a real session. Includes: TTY and signals through the functions, `kiro-cli` as a new shell function, flag handling when the user adds their own client flags after ours.
2. Interactive behavior with the raw launchers (`raw-trail-claude` etc.) under the real `raw-mask` (Crush's masked files once changed the snapshot fingerprint; fixed and tested, but only through `rc-check`).
3. Large real repos (only a synthetic 20,000-file repo).
4. Concurrency: several sessions at once in the same folder (Crush config entries; Trail cache directories).

## 3. Your job: independent testing and review

Report only: do not edit anything under `~/raw`, `~/.zshrc`, the ConvMem tree, or any client config. Scratch work goes in your scratchpad.

1. **Re-run the no-model checks:** `~/raw/bin/rc-check` (about 2 minutes, no model calls). Report the last line and any FAIL or SKIP.
2. **Test the typed flag form in a real interactive zsh** (this is the most valuable part): in a scratch git repo, start a new `zsh -i`, then with `--rc-print` first (`claude --raw --trail --rc-print`, `kiro-cli --trail --rc-print`, `codex --trail --rc-print`, `crush --trail --raw --rc-print`), then at most **one real session per client** (4 model calls total): `claude --trail`, `codex --trail`, `kiro-cli --trail`, `crush --trail`, each asked "Who calls helper()? Use your code-graph tools, not grep." Report whether Trail was called, whether any approval prompt appeared, and the exit state after `/quit` or Ctrl-D. For Crush, check `.crush/crush.json` is clean afterwards.
3. **Try to break the no-terminal guard:** run `claude --version`-style calls from a non-interactive shell (`zsh -c`, `bash -c`, through a pipe) and confirm nothing is routed (use stand-in clients on PATH, not real model calls).
4. **Review the code** with fresh eyes (DeepSeek covered it in small pieces; you cover interactions): `~/raw/bin/rc`, `~/raw/shell/trail-auto.zsh`, `~/raw/bin/crush-trail-cfg` (what if Crush is killed with SIGKILL, or two sessions start in one folder?), `~/raw/bin/raw-trail-mcp` (secret filter: name any common credential file it misses), `~/raw/bin/raw-convmem-trail.sh`.
5. **Check the claims** in section 1 and section 2 against the files, and the README section "The flag form".
6. Anything that surprises you about the *design* (naming, flag order, defaults, the three known limits in `CLAUDE-2026-11-25-trail-auto-launch-status.md`) belongs in the report as a question, not a fix.

## 4. Gotchas

- **Secrets.** `~/.claude.json`, `~/.codex/config.toml`, `~/.kiro/settings/mcp.json`, `~/.claude/settings.json` hold plaintext API keys. Never read or print them. Server names only: `python3 -I ~/tmp/codex-review/tools/plain-config-names.py`. `grep -q` for a key name is fine.
- **Never start a client in `$HOME` or `~/tmp/kiro-tester/`.** `git init` a tiny repo (two Python files) in your scratchpad. `~/raw` is itself a git repo now, so a "non-git" fixture must live outside it (for example `/tmp`).
- **Inherited environment.** Starting `claude` from inside another Claude session: unset `CLAUDE*` and `ANTHROPIC*` with `env -u`, or MCP servers get dropped silently. Claude's `init` event may list a varying number of servers (timing); count `mcp__*` tools instead.
- **Model calls:** at most 4 (step 2). Do not run `raw-selftest` (about 20 calls). ConvMem `ask` can send corpus text to an outside model: do not call it.
- **Shell quirk:** zsh does not split an unquoted variable; use `bash -c` for loops. A glob with no match aborts zsh.
- **Never call the shell functions without `--rc-print` unless you mean to start the real client.**
- A DeepSeek reviewer ran `codex exec hi` and similar by mistake; if you see a stray Codex session around 2026-11-26 00:07, that is the likely source.

## 5. Output contract

One report file in your scratchpad (path in your final message): (a) findings table: id, severity (`bug` / `risk` / `nit`), file:line, what is wrong, evidence (command and output), suggested fix; (b) the section 3 step 2 results per client (Trail called yes/no, approval prompt yes/no, clean exit yes/no); (c) section 1 and 2 claims you could not confirm; (d) state you changed (should be only scratch files and Trail cache entries; list them); (e) questions about the design. Mark guesses as guesses and say what you did not test.

## 6. Prompt to give Kiro

```
You are testing and reviewing someone else's work. Do not edit anything under ~/raw, ~/.zshrc or the ConvMem repo, do not commit or push, and do not read ~/.claude.json, ~/.codex/config.toml, ~/.kiro/settings/mcp.json or ~/.claude/settings.json.

Start in ~/Projects/convmem. Read docs/inter-model/CLAUDE-2026-11-26-flag-form-kiro-review-handoff.md completely, then docs/inter-model/CLAUDE-2026-11-25-trail-auto-launch-status.md. Follow section 3 in order and section 4 (gotchas). Run ~/raw/bin/rc-check first (no model calls). The most valuable result is section 3 step 2: the typed flag form in a real interactive zsh, with at most one real session per client (four model calls in total). Test in a scratch git repo in your scratchpad, never in $HOME.

Do not trust the handoff's own results: re-run what you can, and say plainly what you did not test. Write the report in the format of section 5 to a file in your scratchpad.
```
