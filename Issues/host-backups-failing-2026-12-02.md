# Issue: the daily project backup has not run since 2026-10-22, and four other scheduled jobs are failing

**Status:** Open. Read-only diagnosis; nothing was changed.
**Severity:** High for `daily_backup` (no general + health backup for six
weeks). Medium for the others.
**Discovered:** 2026-11-24, Claude (Opus 5.5), during a session-close health
check. Rechecked 2026-12-02 23:22 PST.
**Arc:** none (host maintenance). Ryan owns every fix here: freeing disk,
clearing backup state, re-authorizing Google, mounting drives.

## Summary (state at 2026-12-02 23:22 PST)

| Unit | Last good run | Failure now | What it needs |
|---|---|---|---|
| `daily_backup.service` (general + health) | **2026-10-22 03:25** | Exits `blocked` every day at 02:30 | Free disk, then clear the stale incomplete run |
| `willowyhollow-backup.service` | before 2026-11-24 | `status=203/EXEC`: its script is missing | Restore or repoint the script |
| `restic-personal-projects.service` | 2026-11-24 18:50 (intermittent) | "A source changed during capture" | Already tracked, see below |
| `butsabad-email-ops.service` | — | Google `RefreshError: invalid_grant` | Ryan signs in to Google again |
| `butsaba-google-backup.service` | 2026-12-02 18:49 (recovered) | Failed on 2026-11-24: extra backup drive not mounted | Keep the drive mounted |
| `convmem-cross-project-digest.service` | 2026-11-30 (recovered) | Exit 1 on 2026-11-23 | Watch it; see `weekly-digest-blocked-by-doctor-fail.md` |

## 1. `daily_backup`: blocked by a stale disk-space failure

- **Unit:** `daily_backup.service` runs `~/.local/bin/project-backup-daily`.
- **Last success:** 2026-10-22 03:25 PDT. Every run since then has failed.
- **Output of each run:**
  ```
  {"status": "blocked", "reason": "incomplete_run",
   "incomplete_run": {"calendar_day": "2026-10-23", "error": "disk_space",
   "message": "Insufficient free space: need at least 206255880288 bytes", "phase": "failed", ...}}
  ```
- **Disk:** `/` (nvme0n1p2) is 915 GB with 108 GB free (88% used). The backup
  needs about 206 GB, so roughly 100 GB more must be freed.
- **Why it never recovers:** the guard refuses to start while the 2026-10-23
  incomplete run is on record. Freeing space alone may not unblock it. The
  incomplete-run marker has to be resolved too, by whatever procedure
  `project-backup-daily` documents. Do not delete it blindly.
- **Next step for Ryan:** decide what to free. The ComfyUI models may be
  trimmed if a note lists what was deleted. Then clear or resume the
  2026-10-23 run, then run the backup once by hand and confirm it reports
  OK.

## 2. `willowyhollow-backup`: the executable is gone

- The unit's `ExecStart` is
  `/home/lauer/WordPress/willowyhollow-practice/scripts/backup-all.sh`.
- That file no longer exists in the checkout. The repo is on `main`, and
  `scripts/` holds only `*.backup.*` copies and `restore-from-backup.sh`.
- Git history last touches it in `e691b20` / `ce7bed0`, "data-loss guards,
  retention bug, and two broken scripts" (#6). It was probably moved or
  deleted there, or it lives on another branch.
- It has failed every day from 2026-11-29 through 2026-12-02 with
  `status=203/EXEC`. It backs up staging2, practice, preview, production and
  uploads.
- **Next step:** find where `backup-all.sh` went in #6, then repoint the unit
  or restore the script. This is review-required WordPress work, and it
  needs a DB backup first per the WordPress rules.

## 3. `restic-personal-projects`: tracked elsewhere

The cause is already written up in
`Issues/personal-projects-backup-fails-whenever-crush-is-open.md`, which sits
untracked in the shared checkout. It succeeded at 2026-11-24 18:50 and failed
again at 2026-12-02 18:45.

## 4. `butsabad-email-ops`: Google token expired

`google.auth.exceptions.RefreshError: ('invalid_grant: Bad Request', ...)`
appears on every 08:00 run. The refresh token was revoked or has expired.
Ryan has to re-run that tool's OAuth consent flow. No agent can do this.

## 5. `butsaba-google-backup` and `convmem-cross-project-digest`: recovered

- `butsaba-google-backup` failed on 2026-11-24 with "Additional backup drive
  is not mounted". It succeeded on 2026-12-02 18:49, so the drive is mounted
  again. It will fail whenever the drive is unplugged.
- `convmem-cross-project-digest` failed on 2026-11-23 (exit 1) and succeeded
  on 2026-11-30.

## Detection gap

Nothing outside `systemctl --user --failed` surfaces any of these. `convmem
doctor` passed (exit 0) on 2026-11-24 while `daily_backup` had been blocked for
a month. Consider a doctor check, or a desktop notification, for user units
that have failed more than N days in a row.

## How to recheck

```bash
systemctl --user --failed
journalctl --user -u daily_backup -n 5 --no-pager
df -h /
```

<!-- ref: ./personal-projects-backup-fails-whenever-crush-is-open.md — restic failure cause -->
<!-- ref: ./weekly-digest-blocked-by-doctor-fail.md — digest failure history -->
