"""Tests for the personal-projects backup staleness check in convmem doctor."""

import json
from datetime import datetime, timezone
from unittest.mock import patch

from doctor import _check_personal_projects_backup

NOW = datetime(2026, 12, 5, 12, 0, tzinfo=timezone.utc)
VERIFIED = {"result": "TWO_COPY_VERIFIED", "timestamp_utc": "2026-12-05T09:59:22+00:00"}


def _write(state, name, payload):
    state.mkdir(exist_ok=True)
    (state / name).write_text(json.dumps(payload), encoding="utf-8")


def test_missing_state_dir_skips(tmp_path):
    check = _check_personal_projects_backup(state_dir=tmp_path / "absent", now=NOW)
    assert check.effective_status() == "skip"


def test_recent_verified_run_passes(tmp_path):
    _write(tmp_path, "last-run.json", VERIFIED)
    check = _check_personal_projects_backup(state_dir=tmp_path, now=NOW)
    assert check.effective_status() == "pass"
    assert "two-copy verified 2h ago" in check.detail


def test_one_failed_run_after_recent_success_still_passes(tmp_path):
    _write(tmp_path, "last-success.json", VERIFIED)
    _write(tmp_path, "last-run.json", {"result": "FAIL", "error": "blocked",
                                        "timestamp_utc": "2026-12-05T11:45:00+00:00"})
    check = _check_personal_projects_backup(state_dir=tmp_path, now=NOW)
    assert check.effective_status() == "pass"
    assert "latest run FAIL" in check.detail


def test_only_failures_since_an_old_full_marker_warns_with_the_gate_error(tmp_path):
    """A pre-marker deployment: FAIL reports and only the monthly full-read marker."""
    _write(tmp_path, "full-restore-verified.json",
           {"timestamp_utc": "2026-11-20T08:53:21+00:00"})
    _write(tmp_path, "last-run.json", {
        "result": "FAIL",
        "error": "Local preflight failed: New adjacent directories need scope review: x",
        "timestamp_utc": "2026-12-05T08:45:10+00:00"})
    check = _check_personal_projects_backup(state_dir=tmp_path, now=NOW)
    assert check.ok is True
    assert check.effective_status() == "warn"
    assert "last two-copy verified run 15.1d ago" in check.detail
    assert "scope review" in check.detail


def test_stopped_timer_warns(tmp_path):
    _write(tmp_path, "last-run.json", {"result": "TWO_COPY_VERIFIED",
                                        "timestamp_utc": "2026-12-04T20:00:00+00:00"})
    _write(tmp_path, "last-success.json", {"timestamp_utc": "2026-12-04T20:00:00+00:00"})
    check = _check_personal_projects_backup(state_dir=tmp_path, now=NOW)
    assert check.effective_status() == "warn"
    assert "no run for 16h" in check.detail


def test_no_record_at_all_warns(tmp_path):
    tmp_path.mkdir(exist_ok=True)
    check = _check_personal_projects_backup(state_dir=tmp_path, now=NOW)
    assert check.effective_status() == "warn"
    assert "no two-copy verified run on record" in check.detail


def test_unreadable_report_is_treated_as_missing(tmp_path):
    (tmp_path / "last-run.json").write_text("{not json", encoding="utf-8")
    check = _check_personal_projects_backup(state_dir=tmp_path, now=NOW)
    assert check.effective_status() == "warn"


def test_newest_record_wins_over_a_stale_success_marker(tmp_path):
    """Crash between the two writes, or a rolled-back script, leaves last-success stale."""
    _write(tmp_path, "last-success.json", {"timestamp_utc": "2026-11-01T00:00:00+00:00"})
    _write(tmp_path, "last-run.json", VERIFIED)
    check = _check_personal_projects_backup(state_dir=tmp_path, now=NOW)
    assert check.effective_status() == "pass"


def test_future_timestamp_warns(tmp_path):
    _write(tmp_path, "last-run.json", {"result": "TWO_COPY_VERIFIED",
                                        "timestamp_utc": "2027-12-05T09:59:22+00:00"})
    check = _check_personal_projects_backup(state_dir=tmp_path, now=NOW)
    assert check.effective_status() == "warn"
    assert "future" in check.detail


def test_unreadable_state_dir_warns_instead_of_raising(tmp_path):
    with patch("doctor.Path.is_dir", side_effect=PermissionError("denied")):
        check = _check_personal_projects_backup(state_dir=tmp_path, now=NOW)
    assert check.ok is True
    assert check.effective_status() == "warn"
    assert "denied" in check.detail

# ref: ../doctor.py — _check_personal_projects_backup
