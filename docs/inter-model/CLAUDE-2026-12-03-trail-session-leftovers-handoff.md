# Handoff: loose ends from the Trail-Code and chroma embed-identity session

**Date:** 2026-12-03
**Author:** Claude (Sonnet 5.5), the session that built the Trail-Code wiring, ranked ConvMem's open issues and briefed the chroma embed-identity session
**For:** whoever picks up the items below (any lane); nothing here is urgent
**Arc: none (ad-hoc)**
**Authorization:** Ryan, chat, 2026-12-03: asked for a light check that the session's work was taken over, completed or filed, then said "anything that needs filing or you're unsure about you can use git to record for later". This file is that record. No product code is changed.

---

## Resume state

| Field | Value |
|-------|--------|
| **State** | `NOT_STARTED` (a list of open items; nothing in progress) |
| **Branch** | `docs/2026-12-03-trail-session-leftovers`, created and pushed with `convmem work start docs ... --worktree`; based on `main` at `1eecf97` |
| **PR** | `not opened` (`AGENTS.md`: only after Ryan explicitly asks) |
| **Ryan GATE** | items 1 and 3 below need a decision before anyone acts |

How this was checked on 2026-12-03: `gh pr list` and `gh api` against `main`, `git ls-remote`, `git log` and `git status` in `~/raw` and the shared checkout, `systemctl --user`. Read-only. PR search was by title words, so "no PR" below means "none found that way".

## What the session's work became

| Item | Status | Evidence |
|---|---|---|
| Chroma embed-identity fix (issue items 1 and 4) | merged | PR #422 (2026-11-26) |
| Its follow-ups, migration and strict doctor (items 2 and 3) | merged by other sessions | #423, #424, #425 (2026-12-01) |
| Read opener creating unmarked collections (`open_chroma_for_read`, `refine.py:628`) | already tracked | B2 in `docs/plans/FOLLOWUPS-chroma-embed-identity.md` |
| Trail wiring for Claude, Codex, Kiro, Crush | taken over | `~/raw` commit `17d077a` (2026-11-25) and later; successor note `CLAUDE-2026-11-25-trail-auto-launch-status.md` |

## Open items

1. **Second issue, not started:** `Issues/incremental-commit-holds-global-write-lock.md` (untracked in the shared checkout). No branch or PR found.
   - **Check first:** whether the 156 KB file holding the 154-line commit body is `incremental_jsonl.py`. `KIRO-2026-09-18-r2b-rebind-blocker-corrected-handoff.md` (glossary) says the "Arc Codex" arc owns that file and it is off-limits to unrelated work without explicit authorization. That arc may have closed since (#399, #411 merged); verify, do not assume.
   - **Trail:** `index_write_flock` is defined once and Trail found 14 of 14 importing caller files (a 2026-11-24 measurement, not re-run). `trail_file_api` on the big file saves reading. The timing analysis and the cheaper-proof design are reading and thinking work, not Trail work.
   - **Pattern to reuse:** `CLAUDE-2026-11-24-chroma-embed-identity-handoff.md` (phases, stop for Ryan's go after the design note, output contract).
   - **Traps the chroma run hit:**
     - the shadow-writer inventory line numbers, the repository-knowledge manifest hashes (and a class entry for every new test file), and the R2B digest all go red after an edit to governed files;
     - the R2B digest must be regenerated last, and the September handoff says the change's author must not self-attest it;
     - run the suite with a scratch HOME, a scratch `CONVMEM_CONFIG` and an empty environment, with a baseline before any edit (265 pre-existing failing ids on 2026-11-24; check the number again).
2. **`ssh` fails inside launcher sessions.** `raw-convmem-claude` runs Claude under `bwrap` with a one-uid user namespace (`/proc/<pid>/uid_map` is `1000 1000 1`). Root-owned files then appear as `nobody`, and ssh rejects `/etc/ssh/ssh_config.d/20-systemd-ssh-proxy.conf` ("Bad owner or permissions"), so `git fetch` and `git push` fail. On the host the files are `root:root`; do not chown anything.
   - **Workaround used:** `GIT_SSH_COMMAND='ssh -F /dev/null'` (skips `~/.ssh/config` too).
   - **Likely fix (untested):** export `GIT_SSH_COMMAND` in the launcher with `-F ~/.ssh/config`, which also skips the system config.
   - **Where:** `~/raw/bin` (a separate git repository with no remote). No `GIT_SSH_COMMAND` there as of 2026-12-03.
   - **zsh trap:** write the push refspec as `"${branch}:refs/heads/${branch}"`; `"$branch:refs/..."` is parsed as a modifier.
3. **The monthly self-test is not scheduled.** The `~/raw` README says `raw-selftest.timer` runs on the 1st at 10:00. On 2026-12-03 `systemctl --user is-enabled raw-selftest.timer` says `not-found`, no unit file is under `~/.config/systemd/user`, and `~/.local/state/raw-selftest/last.txt` is still the 2026-11-24 run (49 passed, 2 failed). The `kiro_used` fix made after that run has not been confirmed by a full run (expected 51 passed). I don't know whether the timer was removed on purpose: an untracked `~/raw/RELOCATION.md` proposes moving the checkout and mentions `raw-selftest`. Ask before reinstalling anything.
4. **Trail against plain grep** has not been measured for Claude or Codex. One data point: in the chroma session (Claude, Trail on) Trail and `git grep` agreed on every exhaustive search and Trail was faster on caller trees. Kiro did not use Trail unprompted in the earlier evaluation (0 of 10). Known limit, also in the `~/raw` README: for names Trail lists as defined twice, `trail_trace_calls` drops importing callers; use `trail_find_all`.
5. **Untracked files in the shared checkout** (not committed here; they belong to other sessions): `CLAUDE-2026-11-24-rc-front-door-kiro-test-handoff.md`, `CLAUDE-2026-11-24-trail-auto-launch-kiro-review-handoff.md`, `CLAUDE-2026-11-25-trail-auto-launch-status.md`, `CLAUDE-2026-11-25-trail-flag-form-small-reviews-pack.md`, `CLAUDE-2026-11-25-trail-work-small-reviews-pack.md`, `CLAUDE-2026-11-26-flag-form-kiro-review-handoff.md`, `CRUSH-2026-11-26-issues-backlog-readonly-triage-handoff.md`. `CLAUDE-2026-11-23-trail-code-initiation-handoff.md` (committed on this branch) points at the auto-launch status file, which is among them.
6. **After this branch merges,** four untracked originals in the shared checkout will make `git merge`/`git pull` there refuse ("untracked working tree files would be overwritten"). Git refuses even when the content is identical (tested in a scratch repo). They are the three handoffs committed here (initiation, review, chroma embed-identity) and `Issues/incremental-commit-holds-global-write-lock.md`. From `~/Projects/convmem`, after `git fetch origin main`, this removes each one only if every line in it is already in the merged file, and keeps it (with a message) if it has anything extra:

   ```
   for f in docs/inter-model/CLAUDE-2026-11-23-trail-code-initiation-handoff.md docs/inter-model/CLAUDE-2026-11-23-trail-handoff-codex-adversarial-review-handoff.md docs/inter-model/CLAUDE-2026-11-24-chroma-embed-identity-handoff.md Issues/incremental-commit-holds-global-write-lock.md; do
     [ -e "$f" ] || continue
     if [ -z "$(diff <(git show origin/main:"$f") "$f" | grep '^>')" ]; then rm -- "$f" && echo "removed $f"; else echo "KEPT, has lines not on main: $f"; fi
   done
   ```

   A `fatal: path ... exists on disk, but not in 'origin/main'` line only means that file is not merged yet; the loop keeps it. The loop behaves the same in bash and zsh (tested).

   Also delete the pointer file `Issues/trail-session-loose-ends-and-lost-raw-selftest-timer.md`. It exists only so `git status` in the shared checkout shows these items at the start of every local session until the PR merges; it has a unique name so it cannot collide. Before the merge the four new issue files exist only on the branch and in its worktree (`~/.local/share/convmem/worktrees/docs-2026-12-03-trail-session-leftovers/Issues/`).

## Filed as issue files (same branch, 2026-12-03)

Items 1 to 5 are also filed as issue files so they are not lost; track them there:
- Item 1: `Issues/incremental-commit-holds-global-write-lock.md` (copied from the shared checkout, with an addendum).
- Item 2: `Issues/launcher-sessions-cannot-use-git-over-ssh.md`.
- Item 3: `Issues/raw-selftest-monthly-timer-missing.md`. Ryan: do not lose the timer; it may have been mid-replacement.
- Item 4: `Issues/trail-vs-plain-grep-unmeasured-for-claude-and-codex.md`.
- Item 5: `Issues/issues-and-handoffs-exist-only-as-untracked-files.md`.

## Done condition

- [ ] Ryan has decided on items 1 and 3.
- [ ] Item 2 is fixed in the launcher or accepted as a known limit in the `~/raw` README.
- [ ] Item 5 is committed or deliberately left.
