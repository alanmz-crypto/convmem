# Issue: Trail-Code wiring is done and tested, but a few items are open or live in one place only

**Status:** Open (low to medium). Nothing is broken; these are things a later session should know or decide.
**Severity:** Low, except item 3 (a move would break the launchers).
**Discovered:** 2026-12-03, Claude (Sonnet 5.5), closing the Trail-Code session
**Arc:** none (ad-hoc); `~/raw` tooling
**Files:** `~/raw/bin/` (rc, rc-check, launchers), `~/raw/shell/trail-auto.zsh`, `~/raw/README.md`; handoffs in `docs/inter-model/CLAUDE-2026-11-2[3-6]-*` and `CLAUDE-2026-12-03-trail-session-leftovers-handoff.md`

## Where things stand (read-only facts)

- Claude Code, Codex, Kiro and Crush have Trail-Code through one flag form (`claude --raw --convmem --trail`, any order; `rc <client> <flags>` for agents). `~/raw/bin/rc-check` passed 107 of 107 on 2026-11-26 (no model calls); it was not re-run on 2026-12-03. Interactive passes (Trail called, no approval prompt): Claude and Codex (Ryan), Crush in both modes (Ryan), Kiro (Ryan and a Kiro review).
- Reviewed in small pieces by DeepSeek Flash (R1-R8, F1-F7) and by Kiro (K1-K10). Every real finding was fixed; see the status handoff.
- This branch adds the six handoff and review files that no remote had (status, both review packs, three Kiro handoffs). The earlier initiation and adversarial-review handoffs were already on `docs/2026-12-03-trail-session-leftovers`. The local-only branch `docs/2026-11-25-trail-code-handoffs` is superseded by this one.

## Open items

1. **`~/raw` has no remote.** Its history (21+ commits) lives in `~/raw/.git` and in a bundle, `~/.config/convmem/raw-bundle/raw-launchers.bundle`, which the daily guarded backup covers. The bundle is refreshed by hand after a change (`git -C ~/raw bundle create ~/.config/convmem/raw-bundle/raw-launchers.bundle --all`); an automatic post-commit hook was declined by the permission classifier and not installed. Decide: a private remote, or keep the bundle.
2. **Untested by anyone:** (a) one Claude session asked "Who calls `helper()`?" with `claude --trail` (Kiro's Claude sessions only said `hi`); (b) whether a raw Claude shows the new account's name after an account switch (the login copy follows, `.claude.json` is not synced); (c) Crush without the `bash -c` holder may hit the "Transport closed" failure Codex had (Go can retire OS threads); not observed in any run.
3. **A relocation would break the launchers.** `~/raw/RELOCATION.md` (untracked proposal) moves the checkout to `~/Projects/SubProjects/raw` and the state to `~/.local/state/raw`. The launcher code names `~/raw` or `$HOME/raw` on 169 lines in 27 files (rc, rc-check, the zsh functions sourced from `~/.zshrc`, every launcher, `raw-codex`'s login copy, the README), and the `~/.local/bin` symlinks. A move needs a path audit and a rerun of `rc-check`, not only a symlink change.
4. **Accepted gaps (decisions already made, listed so they are not rediscovered):** Kiro in normal mode cannot switch convmem off; `--last` in `raw-trail-claude` and `raw-trail-kiro` can resume a convmem session; snapshot copy errors in `raw-trail-mcp` are silent; no content scan of allowed file types (Ryan, 2026-11-26: Trail-Code stays local); old spellings `--no-convmem`, `--no-trail`, `--normal` work only through `rc`.
5. **Two incidents, for the record:** a DeepSeek reviewer ran real `codex exec hi`, `crush --help` and `kiro-cli --model y` once; the Kiro review made 8 model calls instead of 4 and Codex's weekly limit fell to 1-2% (the account has since changed).

## Not checked

The contents of the other session's branch beyond its commit titles; the live state of `~/raw/RELOCATION.md` after 2026-12-03.
