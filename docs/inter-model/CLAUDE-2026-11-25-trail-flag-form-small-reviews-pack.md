# Review pack 2: the flag form (`claude --raw --convmem --trail`, `rc`) — for DeepSeek Flash
**Date:** 2026-11-25 · **Author:** Claude (Sonnet 5.5) · **Arc: none (ad-hoc)**
**Authorization:** Ryan, chat, 2026-11-25: keep the flag form and have it reviewed in small pieces by DeepSeek Flash.
**Follows:** `CLAUDE-2026-11-25-trail-work-small-reviews-pack.md` (pack 1, R1-R8). Work under review: `~/raw/bin/rc`, `~/raw/shell/trail-auto.zsh`, new tests in `~/raw/bin/rc-check`, README section "The flag form". `~/raw` is a git repo; `git -C ~/raw log` shows the change.
## How to use
One fresh DeepSeek session per piece. Paste the whole block, save the answer, paste it back. I verify every NO and UNSURE before changing anything (pack 1: 2 of 5 NOs were wrong). Order: F1 to F7.
| # | Piece | Files |
|---|---|---|
| F1 | rc: flag parsing and mapping | ~/raw/bin/rc (about 75 lines) |
| F2 | rc: client arguments after the flags | ~/raw/bin/rc |
| F3 | rc: normal-mode convmem handling | ~/raw/bin/rc (functions conv_configured, codex_has_convmem and the normal-mode branch) |
| F4 | the shell function flags | ~/raw/shell/trail-auto.zsh (lines for _trail_flagged and the four functions) |
| F5 | the no-terminal guard | ~/raw/shell/trail-auto.zsh (_trail_auto_tty_ok and how claude, codex and crush use it) |
| F6 | the new tests | ~/raw/bin/rc-check (sections 1b, 1c and 5b only, about 45 lines) |
| F7 | README claims | ~/raw/README.md, section "The flag form" (last 20 lines) |

## F1: rc: flag parsing and mapping

```
You are reviewing someone else's shell scripts, read-only.
- Do not edit, create (outside your scratchpad), commit or push anything.
- Never read ~/.claude.json, ~/.codex/config.toml, ~/.kiro/settings/mcp.json, ~/.claude/settings.json, or anything under ~/raw/.homes except trail-cache directory names.
- Never start claude, codex, kiro-cli or crush, and make no model calls. The ONLY way to run ~/raw/bin/rc is with --rc-print (it prints a command and starts nothing). Do not run any launcher in ~/raw/bin other than rc --rc-print and `bash -n`.
- Use bash, not zsh, for loops over several values (zsh does not split an unquoted variable).
- Answer ONLY the numbered questions: YES / NO / UNSURE, file:line, and the exact line or command output you relied on. No general advice.
- Before you answer NO, run the command that proves it and quote its output. A NO without quoted output will be discarded.
- Say "not checked" for anything you did not run or read.
Output format: table | # | answer | file:line | evidence |, then "Findings" (a NO needs one sentence on what goes wrong and a one-line fix).

Piece F1. Read ~/raw/bin/rc. Behavior to check (use `~/raw/bin/rc <client> <flags> --rc-print` and quote the printed line):
1. With no flags, does `rc claude`, `rc codex`, `rc kiro`, `rc crush` print the plain client (claude may be prefixed by `env -u SSH_AUTH_SOCK -u SSH_AGENT_PID`; kiro prints `kiro-cli`)?
2. Is the result identical for `--raw --convmem --trail`, `--trail --raw --convmem` and `--convmem --trail --raw`, for claude, codex and kiro? Expected: raw-convmem-<client>.
3. Does `--raw --convmem` (no --trail) print `env RAW_CONVMEM_TRAIL=0 .../raw-convmem-<client>` for claude, codex and kiro?
4. Does `rc crush --convmem --rc-print` and `rc crush --raw --convmem --trail --rc-print` print an error and print no command?
5. Does `--trail` alone give trail-<client> for claude, codex, kiro, crush, and `--raw --trail` give raw-trail-<client>?
```

## F2: rc: client arguments after the flags

```
You are reviewing someone else's shell scripts, read-only.
- Do not edit, create (outside your scratchpad), commit or push anything.
- Never read ~/.claude.json, ~/.codex/config.toml, ~/.kiro/settings/mcp.json, ~/.claude/settings.json, or anything under ~/raw/.homes except trail-cache directory names.
- Never start claude, codex, kiro-cli or crush, and make no model calls. The ONLY way to run ~/raw/bin/rc is with --rc-print (it prints a command and starts nothing). Do not run any launcher in ~/raw/bin other than rc --rc-print and `bash -n`.
- Use bash, not zsh, for loops over several values (zsh does not split an unquoted variable).
- Answer ONLY the numbered questions: YES / NO / UNSURE, file:line, and the exact line or command output you relied on. No general advice.
- Before you answer NO, run the command that proves it and quote its output. A NO without quoted output will be discarded.
- Say "not checked" for anything you did not run or read.
Output format: table | # | answer | file:line | evidence |, then "Findings" (a NO needs one sentence on what goes wrong and a one-line fix).

Piece F2. Read ~/raw/bin/rc. Check with `--rc-print` (quote output):
1. `rc claude --trail --rc-print --model sonnet hello` : does the printed command end with `--model sonnet hello` unchanged?
2. `rc claude --trail --rc-print -- --raw` : does `--raw` after `--` reach the client as a plain argument (not re-read as our flag)?
3. `rc claude --rc-print --trail` (--rc-print first): same result as `--trail --rc-print`?
4. `rc claude --last --rc-print` and `rc codex --last --rc-print` and `rc kiro --last --rc-print`: what is printed for each? (Expected: claude `--continue`, codex `resume --last`, kiro `--resume`.)
5. `rc claude --raw --follow --rc-print`: is `--follow` passed to raw-claude? And `rc claude --follow --rc-print` (normal mode): does it print a message that --follow only applies to --raw?
```

## F3: rc: normal-mode convmem handling

```
You are reviewing someone else's shell scripts, read-only.
- Do not edit, create (outside your scratchpad), commit or push anything.
- Never read ~/.claude.json, ~/.codex/config.toml, ~/.kiro/settings/mcp.json, ~/.claude/settings.json, or anything under ~/raw/.homes except trail-cache directory names.
- Never start claude, codex, kiro-cli or crush, and make no model calls. The ONLY way to run ~/raw/bin/rc is with --rc-print (it prints a command and starts nothing). Do not run any launcher in ~/raw/bin other than rc --rc-print and `bash -n`.
- Use bash, not zsh, for loops over several values (zsh does not split an unquoted variable).
- Answer ONLY the numbered questions: YES / NO / UNSURE, file:line, and the exact line or command output you relied on. No general advice.
- Before you answer NO, run the command that proves it and quote its output. A NO without quoted output will be discarded.
- Say "not checked" for anything you did not run or read.
Output format: table | # | answer | file:line | evidence |, then "Findings" (a NO needs one sentence on what goes wrong and a one-line fix).

Piece F3. Read ~/raw/bin/rc. Do NOT read any config file. Check by reading code and by `--rc-print` runs:
1. In normal mode, does `--convmem` add anything to the command, or only check that the client's own config has convmem? Quote the lines.
2. Which exact test does conv_configured use for claude, codex and kiro? Quote each line, and say whether any of them prints file contents (it must not: look for -q / -s).
3. `rc claude --no-convmem --rc-print` : does it print the plain client with `--disallowedTools=mcp__convmem`? `rc kiro --no-convmem --rc-print` : does it print an error and no command?
4. `rc claude --raw --no-convmem --rc-print` : which launcher is printed? (Expected raw-claude.)
5. Is there any path in normal mode where a missing config file makes the script exit with an unhelpful error (a stack trace or no message)? Quote the line, or say none found.
```

## F4: the shell function flags

```
You are reviewing someone else's shell scripts, read-only.
- Do not edit, create (outside your scratchpad), commit or push anything.
- Never read ~/.claude.json, ~/.codex/config.toml, ~/.kiro/settings/mcp.json, ~/.claude/settings.json, or anything under ~/raw/.homes except trail-cache directory names.
- Never start claude, codex, kiro-cli or crush, and make no model calls. The ONLY way to run ~/raw/bin/rc is with --rc-print (it prints a command and starts nothing). Do not run any launcher in ~/raw/bin other than rc --rc-print and `bash -n`.
- Use bash, not zsh, for loops over several values (zsh does not split an unquoted variable).
- Answer ONLY the numbered questions: YES / NO / UNSURE, file:line, and the exact line or command output you relied on. No general advice.
- Before you answer NO, run the command that proves it and quote its output. A NO without quoted output will be discarded.
- Say "not checked" for anything you did not run or read.
Output format: table | # | answer | file:line | evidence |, then "Findings" (a NO needs one sentence on what goes wrong and a one-line fix).

Piece F4. Read ~/raw/shell/trail-auto.zsh. You may run `zsh -f -c ". ~/raw/shell/trail-auto.zsh; claude --raw --trail --rc-print"` (the --rc-print makes it print instead of start; never run a function without --rc-print).
1. Does each of claude, codex, crush and kiro-cli check `_trail_flagged "$1"` first and call ~/raw/bin/rc with all the original arguments ("$@")? Quote the four lines.
2. Does `_trail_flagged` match exactly --raw, --convmem and --trail (and not, for example, --trailing or --raw-x)? Run it with `zsh -f -c '. ~/raw/shell/trail-auto.zsh; for a in --raw --convmem --trail --trailing --raw-x --rawr -x ""; do _trail_flagged "$a" && echo "$a: yes" || echo "$a: no"; done'` and quote the output.
3. Run `claude --trail --rc-print`, `codex --raw --rc-print`, `kiro-cli --trail --rc-print`, `crush --raw --trail --rc-print` (each inside zsh -f -c with the file sourced) and quote what each prints.
4. When the first argument is NOT one of our flags (for example `claude --model x`), does the function fall through to the old routing without calling rc? Quote the lines.
5. Is the `kiro-cli` function's fall-through `command kiro-cli "$@"` (so it cannot call itself)? Quote it.
```

## F5: the no-terminal guard

```
You are reviewing someone else's shell scripts, read-only.
- Do not edit, create (outside your scratchpad), commit or push anything.
- Never read ~/.claude.json, ~/.codex/config.toml, ~/.kiro/settings/mcp.json, ~/.claude/settings.json, or anything under ~/raw/.homes except trail-cache directory names.
- Never start claude, codex, kiro-cli or crush, and make no model calls. The ONLY way to run ~/raw/bin/rc is with --rc-print (it prints a command and starts nothing). Do not run any launcher in ~/raw/bin other than rc --rc-print and `bash -n`.
- Use bash, not zsh, for loops over several values (zsh does not split an unquoted variable).
- Answer ONLY the numbered questions: YES / NO / UNSURE, file:line, and the exact line or command output you relied on. No general advice.
- Before you answer NO, run the command that proves it and quote its output. A NO without quoted output will be discarded.
- Say "not checked" for anything you did not run or read.
Output format: table | # | answer | file:line | evidence |, then "Findings" (a NO needs one sentence on what goes wrong and a one-line fix).

Piece F5. Read ~/raw/shell/trail-auto.zsh. Do not start any client.
1. Is the terminal test (`[[ -t 0 && -t 1 ]]`) evaluated BEFORE any `$( )` capture, in claude, codex and crush? Quote the three lines. (Inside `$( )` stdout is a pipe, so a test placed there would always fail.)
2. With no terminal and no flags, do the three functions end in the plain client (`command claude`/`command codex`/`command crush`)? Quote each.
3. Is the escape hatch RAW_TRAIL_AUTO_FORCE=1 read only inside `_trail_auto_tty_ok`? Quote it.
4. Explicit flags (`claude --trail`) are honored even without a terminal. Quote the line that does this and say whether that happens before the terminal test.
5. Does `RAW_TRAIL_AUTO=0` still make a no-flag `claude` run the plain client? Quote the line in `_trail_auto_mode`.
```

## F6: the new tests

```
You are reviewing someone else's shell scripts, read-only.
- Do not edit, create (outside your scratchpad), commit or push anything.
- Never read ~/.claude.json, ~/.codex/config.toml, ~/.kiro/settings/mcp.json, ~/.claude/settings.json, or anything under ~/raw/.homes except trail-cache directory names.
- Never start claude, codex, kiro-cli or crush, and make no model calls. The ONLY way to run ~/raw/bin/rc is with --rc-print (it prints a command and starts nothing). Do not run any launcher in ~/raw/bin other than rc --rc-print and `bash -n`.
- Use bash, not zsh, for loops over several values (zsh does not split an unquoted variable).
- Answer ONLY the numbered questions: YES / NO / UNSURE, file:line, and the exact line or command output you relied on. No general advice.
- Before you answer NO, run the command that proves it and quote its output. A NO without quoted output will be discarded.
- Say "not checked" for anything you did not run or read.
Output format: table | # | answer | file:line | evidence |, then "Findings" (a NO needs one sentence on what goes wrong and a one-line fix).

Piece F6. Read only sections "1b", "1c" and "5b" of ~/raw/bin/rc-check. Do NOT run rc-check.
1. Do any of these sections start a real client or make a model call? Quote any line that could (every call to rc must carry --rc-print; the stand-in client in 5b must be tested for being first on PATH).
2. In 1b, list 3 checks that could still pass if rc were broken (for example both the expected and the actual are empty). Quote them, or say none.
3. In 5b, what happens if the stand-in is NOT found first on PATH: is the test skipped with a message, and does the script still count the skip as a pass? Quote the lines.
4. Does the clash check (1c) fail when a client's --help mentions --raw, --convmem or --trail? Quote the grep and say what happens with a word like `--trailing` (the pattern must not match it).
5. Does each pass/fail message name the exact command being tested?
```

## F7: README claims

```
You are reviewing someone else's shell scripts, read-only.
- Do not edit, create (outside your scratchpad), commit or push anything.
- Never read ~/.claude.json, ~/.codex/config.toml, ~/.kiro/settings/mcp.json, ~/.claude/settings.json, or anything under ~/raw/.homes except trail-cache directory names.
- Never start claude, codex, kiro-cli or crush, and make no model calls. The ONLY way to run ~/raw/bin/rc is with --rc-print (it prints a command and starts nothing). Do not run any launcher in ~/raw/bin other than rc --rc-print and `bash -n`.
- Use bash, not zsh, for loops over several values (zsh does not split an unquoted variable).
- Answer ONLY the numbered questions: YES / NO / UNSURE, file:line, and the exact line or command output you relied on. No general advice.
- Before you answer NO, run the command that proves it and quote its output. A NO without quoted output will be discarded.
- Say "not checked" for anything you did not run or read.
Output format: table | # | answer | file:line | evidence |, then "Findings" (a NO needs one sentence on what goes wrong and a one-line fix).

Piece F7. Read the section "The flag form (2026-11-25)" at the end of ~/raw/README.md. For each claim, check it against ~/raw/bin/rc with `--rc-print` (quote the command and output):
1. Table row `claude --trail` = ordinary client + Trail: what does `rc claude --trail --rc-print` print?
2. Row `claude --raw --convmem --trail` = clean client + both: what does it print?
3. "Any of the three flags means no smart routing": which lines in ~/raw/shell/trail-auto.zsh make that true? Quote them.
4. "Old spellings still work: --no-convmem, --no-trail, --normal": run `rc claude --normal --rc-print`, `rc claude --no-trail --rc-print`, `rc claude --no-convmem --rc-print` and quote each.
5. Is anything in the README section not true or not checkable? List each claim you could not confirm.
```
