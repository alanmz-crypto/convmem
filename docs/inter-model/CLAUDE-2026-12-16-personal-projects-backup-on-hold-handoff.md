# Hold handoff: personal-projects restic backup (ON HOLD)

**Date:** 2026-12-16
**Author:** Claude (Opus 5.5), the session that landed #427, #428 and #430
**For:** Ryan first (every open item is a Ryan decision); then whichever lane he names
**Authorization:** Ryan, 2026-12-16 (chat: "update the status so we can put this project on hold a few days")
**Arc:** none (ad-hoc)

The fuller, more current resume sheet is on Ryan's Desktop:
`~/Desktop/2026-12-16-personal-projects-backup-ON-HOLD-resume.md`. If the two differ, the Desktop file is newer.

---

## Resume state

| Field | Value |
|-------|--------|
| **State** | `BLOCKED_ON_RYAN` |
| **Branch** | `docs/2026-12-16-personal-projects-backup-on-hold` (this note only) |
| **Tip SHA** | see the PR |
| **Push status** | pushed to origin |
| **PR** | this note's PR; the code PRs #427, #428, #430 are all merged |
| **Ryan GATE** | Items 1–3 below |
| **Track A ingest** | `~/.claude/projects/-home-lauer-Desktop/b2737ec2-76b5-458c-b7bc-221f0a17a072.jsonl` (indexed) |

---

## What to build

Nothing new. The backup profile, its adjacent-folder review, the `last-success.json` marker (#427), the doctor
warning (#428) and the Crush session tolerance (#430) are all on `main`. What remains is unblocking and deploying.

**Why this exists:** the two-copy backup of the 13 personal project roots has failed every run since
**2026-12-12 08:45 UTC** (last success), and the warning meant to catch that is not live.

---

## Integration point

- `scripts/restic-personal-projects.py` — `REVIEWED_ADJACENT` (item 1, if Ryan picks that route).
- Deployed copy `~/.local/libexec/restic-personal-projects.py` equals the #427 version, not `main` (item 3).
- Live `convmem` runs from `~/Projects/convmem/.worktrees/runtime-main`, 10 commits behind `origin/main` at `4b4796b`
  (item 2).

---

## Specification

### Open items, in order

1. **Unblock the backup.** Every run fails with
   `Local preflight failed: New adjacent directories need scope review: ryan-packs-dedup-2026-12-12`.
   The folder `~/.local/share/ryan-packs-dedup-2026-12-12` (367 MB, 2026-12-12) comes from the archive-store
   ("Stacks") work, itself on hold (`~/Desktop/2026-12-15-archive-store-ON-HOLD-resume.md`).
   Ryan picks: move it into the Stacks, or add it to `REVIEWED_ADJACENT` via a PR like #427, then redeploy.
2. **Make #428 live:** `git -C ~/Projects/convmem/.worktrees/runtime-main pull --ff-only`. Then `convmem doctor`
   should list `personal_projects_backup` as WARN until item 1 is done. Updates the live tool, so Ryan's call.
3. **#430: review, then deploy.** It merged on 2026-12-09 with no review on the PR, though Kiro/Codex review was
   requested because it loosens the open-writer gate. Deploy after review or Ryan's waiver by copying `main`'s
   `scripts/restic-personal-projects.py` to `~/.local/libexec/`.
4. **Housekeeping (ask first):** four clean `fix-2026-12-05-*` worktrees under `~/.local/share/convmem/worktrees/`,
   their merged remote branches, and `~/.local/libexec/restic-personal-projects.py.pre-adjacent-review-2026-12-05`.

### Output / contract

Done when a timer run writes `result: TWO_COPY_VERIFIED` to `~/.local/state/restic-projects/last-run.json`, and
`convmem doctor` shows `personal_projects_backup` as PASS.

---

## What NOT to build

- No hand edits to the deployed script; change the repo, merge, then copy.
- No `restic forget/prune`; no deleting `ryan-packs-dedup-2026-12-12` to silence the gate.
- Healthchecks.io heartbeat and B2 read-back belong to other sessions
  (`~/Desktop/2026-12-15-backup-healthchecks-hold.md`, `~/Desktop/2026-12-15-backup-state-reports-ON-HOLD.md`).

---

## Test expectations

Item 1 via `REVIEWED_ADJACENT`: extend `tests/test_restic_personal_projects.py` (the exact-reviewed-set test pins
the list). No other code change is expected.

---

## Acceptance criteria

- [ ] A `TWO_COPY_VERIFIED` run after the fix, with both snapshot ids in `last-success.json`.
- [ ] `convmem doctor` shows the `personal_projects_backup` check.
- [ ] #430 reviewed (or waived by Ryan) and deployed; `cmp` of `main`'s script and the deployed copy is clean.

---

## Branch convention

`fix/YYYY-MM-DD-<slug>` for item 1; push every commit with an explicit refspec; Ryan merges.

<!-- ref: ~/Desktop/2026-12-16-personal-projects-backup-ON-HOLD-resume.md — main status copy -->
<!-- ref: ../../Issues/personal-projects-backup-fails-whenever-crush-is-open.md — original issue -->
