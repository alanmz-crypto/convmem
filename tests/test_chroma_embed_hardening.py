"""Hardening found by the eighth review round of the embedding-identity change.

Each test fails without its fix. None of these defects could certify a wrong vector; they were
ways to leave a client behind, to coerce a malformed table into a number, or to escape the
command's error boundary with a raw traceback.
"""

# pylint: disable=protected-access

from __future__ import annotations

import sqlite3
import subprocess
import sys
from pathlib import Path
from unittest import mock

import pytest
from chromadb.errors import NotFoundError

import chroma_embed_attestation as attestation_mod
from chroma_embed_attestation import AttestationError, SpotCheck, attest_collections, main
from chroma_embed_identity import sidecar_path
from chroma_readonly import HeaderProbeError, _sequence, collection_change_fingerprint, may_create_wal_files
from chroma_store import SUMMARIES, UNITS, open_chroma_for_verify

# Helpers and the ``stores`` fixture only (importing the fixture registers it); no test_* names.
from tests.test_chroma_embed_attestation import (  # pylint: disable=unused-import
    DIM,
    MODEL,
    POPULATION,
    _config,
    build,
    embedder,
    fixture_stores,
)

# --------------------------------------------------------------------------------------
# Sequence ids: the two shapes Chroma writes are read, anything else is a refusal
# --------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("stored", "expected"),
    [
        (0, 0),
        (7, 7),
        (2**62, 2**62),
        (b"\x00\x00\x00\x00\x00\x00\x00\x07", 7),  # a historical big-endian blob
        (bytearray(b"\x01\x00"), 256),  # the same, from a driver that hands back a bytearray
    ],
)
def test_sequence_ids_are_read_in_the_shapes_chroma_writes(stored: object, expected: int) -> None:
    assert _sequence(stored) == expected


@pytest.mark.parametrize(
    "stored",
    [None, True, False, 1.75, 1.0, float("inf"), float("nan"), "7", "unknown", -1, b"", bytearray()],
)
def test_a_sequence_id_chroma_never_writes_is_refused_not_coerced(stored: object) -> None:
    """``int(1.75)`` is 1 and ``int("7")`` is 7: two different tables could fingerprint alike."""
    with pytest.raises(ValueError):
        _sequence(stored)


def _set_first_sequence_id(chroma: Path, value: object) -> None:
    with sqlite3.connect(chroma / "chroma.sqlite3") as con:
        con.execute("UPDATE embeddings SET seq_id = ? WHERE id = (SELECT MIN(id) FROM embeddings)", (value,))


@pytest.mark.parametrize(
    "stored",
    [1.75, "unknown", float("inf"), -3, b""],
    ids=["real", "text", "infinity", "negative", "empty-blob"],
)
def test_a_malformed_sequence_id_in_a_collection_is_a_refusal_naming_it(tmp_path: Path, stored: object) -> None:
    """Reviewed: a real 1.75 changed nothing, text raised ValueError, infinity raised OverflowError."""
    chroma = tmp_path / "chroma"
    build(chroma, UNITS, n=POPULATION)
    _set_first_sequence_id(chroma, stored)

    with pytest.raises(sqlite3.DatabaseError, match=rf"{UNITS}: the stored sequence ids are malformed"):
        collection_change_fingerprint(chroma, UNITS)


def test_the_command_refuses_a_copy_whose_sequence_ids_are_malformed(
    tmp_path: Path, stores: tuple[Path, Path], capsys: pytest.CaptureFixture[str]
) -> None:
    live, copy = stores
    _set_first_sequence_id(copy, "unknown")
    cfg = _config(tmp_path / "config.toml", live)

    with mock.patch.object(attestation_mod, "_ollama_embedder", return_value=embedder(MODEL)):
        code = main(["--config", str(cfg), "--restore-copy", str(copy), "--sample-size", "all", "--write"])

    assert code == 2 and "sequence ids are malformed" in capsys.readouterr().err
    assert not sidecar_path(live).exists()


def test_a_collection_with_an_empty_log_fingerprints_with_a_zero_log_component(tmp_path: Path) -> None:
    """The log's newest sequence is the maximum of nothing when Chroma has purged the log."""
    chroma = tmp_path / "chroma"
    build(chroma, UNITS, n=POPULATION)
    with sqlite3.connect(chroma / "chroma.sqlite3") as con:
        con.execute("DELETE FROM embeddings_queue")
        assert con.execute("SELECT 1 FROM sqlite_master WHERE name = 'embeddings_queue'").fetchone()

    rows, newest, total, logged = collection_change_fingerprint(chroma, UNITS)

    assert (rows, logged) == (POPULATION, 0)
    assert 0 < newest <= total


# --------------------------------------------------------------------------------------
# The header probe reports every failure as a probe failure
# --------------------------------------------------------------------------------------


def _answer(stdout: bytes = b"", stderr: bytes = b"", code: int = 0) -> subprocess.CompletedProcess[bytes]:
    return subprocess.CompletedProcess([], code, stdout=stdout, stderr=stderr)


@pytest.mark.parametrize(
    "answer",
    [_answer(b"\xff\xfe\n"), _answer(b"", b"\xff\xfe", 3)],
    ids=["answer-is-not-text", "error-is-not-text"],
)
def test_a_probe_whose_output_is_not_text_is_a_probe_error(stores: tuple[Path, Path], answer: object) -> None:
    """Reviewed: with ``text=True`` these escaped as ``UnicodeDecodeError`` from inside subprocess."""
    live, _ = stores

    with mock.patch("chroma_readonly.subprocess.run", return_value=answer):
        with pytest.raises(HeaderProbeError, match="header probe"):
            may_create_wal_files(live)


@pytest.mark.parametrize("executable", [None, ""])
def test_a_process_without_an_interpreter_path_cannot_run_the_probe(
    stores: tuple[Path, Path], executable: object
) -> None:
    """Reviewed: ``sys.executable`` of ``None`` escaped as a ``TypeError`` from launching the child."""
    live, _ = stores

    with mock.patch.object(sys, "executable", executable):
        with pytest.raises(HeaderProbeError, match="no Python interpreter"):
            may_create_wal_files(live)


# --------------------------------------------------------------------------------------
# A verification open that fails must not leave a Chroma client behind
# --------------------------------------------------------------------------------------


def _held_systems(chroma: Path) -> list[str]:
    """The Chroma systems this process still holds for ``chroma`` (Chroma keys them by path)."""
    from chromadb.api.shared_system_client import SharedSystemClient

    return [key for key in SharedSystemClient._identifier_to_system if str(chroma.resolve()) in key]


def test_an_incomplete_restore_releases_the_client_the_failed_open_created(tmp_path: Path) -> None:
    chroma = tmp_path / "chroma"
    build(chroma, SUMMARIES, n=3)  # no units collection: the restore is incomplete

    with pytest.raises(NotFoundError):
        open_chroma_for_verify(str(chroma))

    assert _held_systems(chroma) == []


def test_the_held_systems_probe_can_see_a_client_that_is_open(tmp_path: Path) -> None:
    """Control for the test above: the probe is not simply always empty."""
    chroma = tmp_path / "chroma"
    build(chroma, UNITS, n=3)

    with open_chroma_for_verify(str(chroma)):
        assert _held_systems(chroma) != []
    assert _held_systems(chroma) == []


def test_a_copy_repaired_after_a_refusal_is_accepted_in_the_same_process(stores: tuple[Path, Path]) -> None:
    """Reviewed: the refused run left a client behind, so after the copy was repaired the same process
    refused again ("already holds a Chroma client") while a fresh process passed it."""
    live, copy = stores
    database = copy / "chroma.sqlite3"
    with sqlite3.connect(database) as con:
        original = con.execute("SELECT id, config_json_str FROM collections").fetchall()
        con.execute("UPDATE collections SET config_json_str = '{not json'")
    for _ in range(2):
        with pytest.raises(AttestationError, match="cannot be read by Chroma"):
            attest_collections(live, copy, model=MODEL, embed=embedder(MODEL), names=(UNITS,))
    with sqlite3.connect(database) as con:
        con.executemany("UPDATE collections SET config_json_str = ? WHERE id = ?", [(c, i) for i, c in original])

    report = attest_collections(live, copy, model=MODEL, embed=embedder(MODEL), names=(UNITS,), sample_size=None)

    assert report.evidence[UNITS]["population"] == POPULATION


def test_a_client_holding_the_copy_with_other_settings_is_a_refusal_naming_the_cause(
    stores: tuple[Path, Path],
) -> None:
    """Reviewed: Chroma's settings-mismatch ValueError escaped before the warm-client check was reached."""
    import chromadb
    from chromadb.api.shared_system_client import SharedSystemClient
    from chromadb.config import Settings

    live, copy = stores
    warm = chromadb.PersistentClient(
        path=str(copy.resolve()), settings=Settings(allow_reset=True, anonymized_telemetry=False)
    )
    try:
        with pytest.raises(AttestationError, match="could not open the restore copy"):
            attest_collections(live, copy, model=MODEL, embed=embedder(MODEL), names=(UNITS,), write=True)
        assert warm.get_collection(UNITS).count() == POPULATION  # untouched and still usable
    finally:
        SharedSystemClient.clear_system_cache()

    assert not sidecar_path(live).exists()


# --------------------------------------------------------------------------------------
# A refusal prints the cosine at the precision it was compared at
# --------------------------------------------------------------------------------------

JUST_BELOW = 0.989996  # four places would print this as 0.9900 and the threshold, 0.99, beside it


def test_a_row_just_under_the_threshold_is_refused_with_a_score_that_is_visibly_under_it(
    stores: tuple[Path, Path],
) -> None:
    """Reviewed: ``cosine 0.9900 < 0.99`` reads as a contradiction; the score is 0.989996."""
    live, copy = stores

    with mock.patch.object(attestation_mod, "cosine", return_value=JUST_BELOW):
        with pytest.raises(AttestationError, match=r"\(cosine 0\.989996 < 0\.99\)"):
            attest_collections(live, copy, model=MODEL, embed=embedder(MODEL), names=(UNITS,), write=True)

    assert not sidecar_path(live).exists()


def test_a_collection_minimum_just_under_the_threshold_is_refused_with_the_same_precision(
    stores: tuple[Path, Path],
) -> None:
    """The collection-level check repeats the row check; it is unreachable while the row check runs first,
    so the check result is supplied directly."""
    live, copy = stores
    measured = SpotCheck(
        collection=UNITS,
        population=POPULATION,
        sample_size=POPULATION,
        dimension=DIM,
        min_cosine=JUST_BELOW,
        mean_cosine=1.0,
        seed=0,
    )

    with mock.patch.object(attestation_mod, "spot_check", return_value=measured):
        with pytest.raises(AttestationError, match=r"\(minimum cosine 0\.989996 < 0\.99\)"):
            attest_collections(live, copy, model=MODEL, embed=embedder(MODEL), names=(UNITS,), write=True)

    assert not sidecar_path(live).exists()
