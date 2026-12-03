# Issue: the monthly `raw-selftest` timer is gone, so nothing runs the client self-test

**Status:** Open. Do not delete anything further and do not reinstall blindly: first find out whether the timer was removed, replaced or is being updated (see "Unknowns"). Ryan, 2026-12-03: "we don't want to lose the raw-selftest.timer. possibly it was being replaced or updated."
**Severity:** Medium. The self-test is the only automated check that the raw clients still hide your global rules and that the Trail wiring works. Without it a client update can break masking unnoticed.
**Discovered:** 2026-12-03, Claude (Sonnet 5.5), while checking what became of the Trail-Code session's work
**Arc:** none (ad-hoc); `~/raw` tooling
**Files:** `~/raw/bin/raw-selftest` (lines 23 and 425 name the timer), `~/raw/README.md` ("Monthly self-test"), `~/.config/systemd/user/` (the unit should be here), `~/raw/RELOCATION.md`

## Evidence (all read-only, 2026-12-03)

- `systemctl --user is-enabled raw-selftest.timer` says `not-found`. `list-unit-files` and `list-timers --all` show no unit with "selftest", "raw" or "trail" in its name. `journalctl --user -u 'raw-selftest*'` answers "No data available" because the pattern matches no unit.
- No file named `raw-selftest.timer` or `raw-selftest.service` exists under `~/.config`, `~/.local`, `~/raw` (outside `.backup`) or `/etc/systemd`. A `find` over `/` and `/home` (same filesystem only) found none either.
- `raw-selftest` still says it runs monthly: `# Monthly: raw-selftest.timer` (line 23) and `# ref: ~/.config/systemd/user/raw-selftest.timer — monthly schedule` (line 425). The README's "Monthly self-test" section still says the 1st of the month at 10:00. A copy of the script from 2026-11-23 (`~/raw/.backup/2026-11-23-nongit/raw-selftest`) says the same, so the unit was expected to exist then.
- `~/.config/systemd/user/timers.target.wants/` has mtime 2026-11-16 09:00, newer than every link still in it (latest 2026-10-24), and holds no raw link and no dangling link. That is consistent with a link having been removed (or added) on 2026-11-16. It does not prove it. The user journal for 08:50 to 09:10 that morning has no line mentioning selftest, timer or reload.
- `~/.local/state/raw-selftest/` holds logs only from 2026-11-17 on (11-17, 11-22 twice, 11-24). Whether older logs were pruned or never existed is unknown. The newest result (`last.txt`, 2026-11-24 02:02): 49 passed, 2 failed.
- `~/raw/RELOCATION.md` (an untracked proposal to move the checkout to `~/Projects/SubProjects/raw` and the state to `~/.local/state/raw`) lists `raw-selftest` among the things to update but never mentions the timer or its unit. A timer that runs a path inside the checkout would break at cutover.
- Backups: `project-backup-daily` and `restic-personal-projects.py` do not mention `~/.config/systemd` (grep only; the other backup jobs were not checked). A source to restore the original unit file from is therefore not known.

## Unknowns (do not guess)

- Removed on purpose, replaced by something else, or lost by accident? Nothing on disk names a replacement.
- Whether the unit ever fired from systemd: the logs before 2026-11-17 are missing.

## What to do

1. Ask Ryan, and look for a replacement in progress (recent `~/raw` commits, the session that wrote `RELOCATION.md`), before touching anything.
2. If it is to be restored, recreate it from what the script and README say. This is a reconstruction, not the original file: a user `raw-selftest.service` that runs `%h/.local/bin/raw-selftest` (the script already sources `~/.config/crush/crush.env` for its keys) and a `raw-selftest.timer` with `OnCalendar=*-*-01 10:00:00` and `Persistent=true`, enabled with `systemctl --user enable --now raw-selftest.timer`. Then `systemctl --user list-timers raw-selftest.timer` must show a next run.
3. Add the timer to `RELOCATION.md`'s checklist.
4. Run `raw-selftest` once by hand and record the result. The `kiro_used` fix made after the 2026-11-24 run (it now looks in both Kiro homes) should turn the 2 failures into passes (expect 51 passed); that is unconfirmed.
5. Make the three places that name the timer agree again: the script header, the README, and this issue's status.

**Resolved when:** a timer (or a documented replacement) exists and shows a next run, a full self-test result newer than 2026-11-24 is on file, and `RELOCATION.md` covers it.
