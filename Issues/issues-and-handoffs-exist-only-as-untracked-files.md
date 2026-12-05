# Issue: 29 issue files and several handoffs exist only as untracked files in the shared checkout

**Status:** Open. Needs Ryan's decision on where issues live; nothing here is urgent.
**Severity:** Low until something deletes them, then High: they have no other copy.
**Discovered:** 2026-12-03, Claude (Sonnet 5.5)
**Arc:** none (ad-hoc)
**Files:** `~/Projects/convmem/Issues/` and `docs/inter-model/` in the shared checkout

## Evidence (2026-12-03)

- `Issues/` does not exist on `main` (the GitHub contents API returns 404 for it). Four issue files are tracked, only on `chore/2026-10-23-retire-cpu-tripwire`. Twenty-nine more files and one folder (`Issues/Arc/`) are untracked in the shared checkout's working tree. No code reads `Issues/`, and `AGENTS.md` does not mention it, so the directory is a convention, not a mechanism.
- Untracked handoffs from other sessions in the shared checkout's `docs/inter-model/`: `CLAUDE-2026-11-24-rc-front-door-kiro-test-handoff.md`, `CLAUDE-2026-11-24-trail-auto-launch-kiro-review-handoff.md`, `CLAUDE-2026-11-25-trail-auto-launch-status.md`, `CLAUDE-2026-11-25-trail-flag-form-small-reviews-pack.md`, `CLAUDE-2026-11-25-trail-work-small-reviews-pack.md`, `CLAUDE-2026-11-26-flag-form-kiro-review-handoff.md`, `CRUSH-2026-11-26-issues-backlog-readonly-triage-handoff.md`. The Trail initiation handoff points at the auto-launch status file.
- The shared checkout's branch was switched on 2026-11-24 and other agents commit there. A `git clean`, a bad checkout or a disk problem would lose the untracked files with no trace.
- Some of the issue files are already resolved (for example `chroma-collections-missing-embedding-identity.md`, fixed by #422 to #425), so committing all of them as they are would also commit stale status lines.

## Suggested direction

Decide one home for issues. Either commit `Issues/` to `main` (after marking resolved ones and giving each file a manifest class entry, which the committed-manifest guard requires for every tracked path) or keep them untracked on purpose and back that directory up. For the handoffs, commit the ones that are records and delete the rest. The files filed with this issue were committed on `docs/2026-12-03-trail-session-leftovers` so they are not lost in the meantime.

**Resolved when:** every open issue file and every record handoff is in git (or deliberately not, with a backup), and the convention is written down.
