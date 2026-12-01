# Follow-ups: Chroma embedding identity

Open work left after the embedding-identity change (PR #422, squash-merged as `003f96f`) and its
round-8 hardening. This file is the durable list: each entry says what is open, where, why it was
not done, what it needs, and how to know it is finished. It is not an arc brief; there is no
`STATUS-` file for this work because nothing here is a milestone gate, only a backlog and the
instructions for repeating the attestation.

Background and the full review history: [`docs/inter-model/CLAUDE-2026-11-24-chroma-embed-identity-codex-adversarial-review-handoff.md`](../inter-model/CLAUDE-2026-11-24-chroma-embed-identity-codex-adversarial-review-handoff.md).

**Update rule.** When an entry lands, delete it here in the same commit (the commit message and the
git history are the record). When a new gap is found, add it with the same fields.

## What is already true

- New collections are stamped with `convmem:embed_model` at creation; the first vector written into
  an empty collection is checked against the stamp (`chroma_embed_first_write.py`).
- Legacy (unstamped) collections are attested through a sidecar, `chroma.embed-attestation.json`,
  written by `chroma_embed_attestation.py` after re-embedding a **private restic restore copy** and
  comparing every vector. `convmem doctor` judges identity: WARN by default, FAIL under
  `[index] require_embed_identity = true`.
- A strict PASS means: *a full re-embedding of a private restore copy, at the time and threshold
  shown, reproduced that copy's vectors.* It does not certify the live vectors, and later writes judge
  only the first vector written into an empty collection.
- Round-8 hardening, the doctor and refusal precision change, and the CI findings are recorded in
  the handoff document above.
- **The maintainer's store is attested and strict.** On 2026-12-01 (UTC) both legacy collections were
  attested from a full re-embedding of the 2026-11-30 snapshot's `chroma` directory: 117,103 of
  117,103 rows of `knowledge_units` (minimum cosine 0.999991) and 6,231 of 6,231 rows of
  `conversation_summaries` (minimum 0.999998), with no failed row. The sidecar and its `.lock` sit
  beside the live Chroma directory, `[index] require_embed_identity = true` is set, and `convmem
  doctor` reports PASS under it. Rows added to the live store after the snapshot are not covered
  (the detail says "restore copy at attestation time"). To turn strict off, set the key to `false`
  or remove it.

## A. Repeating the attestation (reference)

Done once (see above). Repeat it when doctor stops reporting `attested legacy`: a collection was
recreated (the sidecar is bound to the collection's UUID and dimension), the embedding model was
changed on purpose (re-embed first), or the sidecar was removed. Doctor names the reason. It is not a
code change, and it writes beside the live store, so it needs the owner's go each time.

| | |
|---|---|
| **Preconditions** | A **fresh** restore of the newest valid snapshot's `chroma` directory into an empty, private scratch directory (a stale restore attests stale vectors). The repo's own restic runner does it (`resolve_snapshot` and `_run_restic` in `restic_snapshot.py`, credentials through `BackupContext.from_env_file`): `restore <snapshot> --target <empty dir> --include <live chroma dir>`. Background and the restored-path derivation: [`ARCHITECTURE-chroma-restore-drill.md`](ARCHITECTURE-chroma-restore-drill.md). `restic` exits 1 on `lchown` messages for parent directories when the target is unprivileged; that is the only error to accept. Check that the restored directory has the same files as the live one (12 files, 3 directories at the time of writing), no symlinks, and a `chroma.sqlite3` no larger than the live one. Ollama running with the configured embed model (`nomic-embed-text:latest`). No other process may write to the restore copy. |
| **Command** | `python chroma_embed_attestation.py --restore-copy <restored chroma root> --sample-size all --write --note "<free text>"`. Without `--write` it is a dry run that writes nothing; with it, nothing is written unless every row was checked and reproduced. |
| **Writes** | `chroma.embed-attestation.json` and a `.lock` file **beside** the live Chroma directory (mode 600). Nothing inside it. |
| **Expect** | About 11 to 12 minutes for roughly 123,000 rows. Exit 0, no failed rows, minimum cosine about 0.99999 on both collections. |
| **Done when** | `convmem doctor` reports `attested legacy` for both collections, with "sampled N of N rows" (strict refuses a sample) and the minimum cosine to six decimals. |

## B. Code follow-ups

Ordered by value for the effort. "Needs" says what blocks starting.

### B1. The summary vector loses its model tag in `ingest.py`

- **Where.** `ingest.py:1130`, `summary_embedding=list(summary_embedding)`.
- **What.** `list()` copies the vector and drops the model tag that the embedding provider attached.
  An untagged vector is never judged by the first-write check, so a summary vector from the wrong
  model could be the first write into an empty summaries collection.
- **Why not done.** `ingest.py`'s sha256 is pinned by the incremental canary baseline
  (`tests/test_incremental_jsonl_canary_baseline.py`, also recorded in
  `config/repository-knowledge/openclaw-watch-scope-v1.json`); changing the file needs a reviewed
  re-pin of those hashes, not a silent update.
- **Needs.** The owner's go for the re-pin.
- **Done when.** `tests/test_chroma_store_embed_identity.py::test_the_summary_vector_keeps_its_model_tag_through_ingest`
  passes (it is a strict xfail: remove the marker in the same change), and the baseline tests are
  green with the re-pinned hashes.

### B2. Two read paths create unmarked collections

- **Where.** `chroma_store.py:82` `open_chroma_for_read`, and `refine.py:628` `job_semantic_dedupe`.
  Both construct `ChromaStore(...)` with the default `create_collections=True`.
- **What.** Reading a store that lacks a collection creates it, without a `convmem:embed_model`
  stamp. Callers of `open_chroma_for_read`: `propose_decision.py:433`,
  `serving_index_repository.py:216`, `shadow_replay.py:351`, `cg2_rehearsal.py:967`.
- **Why not done.** Switching to `create_collections=False` changes what each caller sees on a
  missing collection (today an empty result; after, `NotFoundError`), on paths the Safe Harbor and
  CG2 code use. `chroma_store.py` is also governed (manifest hash, line coordinates, R2B inventory).
- **Needs.** A per-caller decision on what "missing" means, then one reviewed PR.
- **Done when.** Each caller has a test for the missing-collection case, and a read of an empty
  directory leaves it empty.

### B3. A mismatched write into a collection that already holds vectors is not refused

- **Where.** `chroma_embed_first_write.py`; the current behavior is pinned by
  `test_once_a_collection_holds_vectors_a_mismatch_is_left_to_doctor`.
- **What.** Only the first vector into an empty collection is judged. A later write from another
  model is left for doctor to notice.
- **Why not done.** Refusing it is a policy change: an intentional model migration then needs an
  explicit re-embed flow, which does not exist yet.
- **Needs.** The owner's decision on the policy and on that flow.

### B4. `FileGenerationStore.stage_rows` writes without a model

- **Where.** `file_generation_store.py:97` (opens `ChromaStore` with no embed model) and `:113`.
- **Why not done.** The store is staged-only until CG2 activation.
- **Needs.** Handle it when CG2 is activated
  ([`ARCHITECTURE-cg2-production-activation.md`](ARCHITECTURE-cg2-production-activation.md)).

### B5. Queries that select a collection by name only

- **Where.** `eval_corpus/capture.py` (the `WHERE c.name = ?` queries near lines 80, 135, 152) and
  `scripts/chroma_orphan_inventory.py` (`_sqlite_per_id`, near lines 95 and 110).
- **What.** `chroma_readonly.py` restricts every such query to the serving database
  (`_serving_database`). These do not, so a same-named collection in another Chroma database could
  be read. No such store is known; this is consistency, not an observed fault.
- **Needs.** The owner's OK to edit `eval_corpus/`; a public name for the serving-database helper
  instead of importing a private one; a test with two same-named collections in two databases.

### B6. SQLite read-only URIs built without escaping

- **Where.** `f"file:{path}?mode=ro"` in `chroma_write_guard.py` (seven sites), `complete_data_restore.py`
  (two), `file_generation_validate.py:37`, `extract_procedures.py:52`, `inventory.py:69`,
  `eval_corpus/capture.py:52`, `adapters/detect.py:127`, `adapters/sqlite_chat.py:460`.
- **What.** A directory name containing `?`, `#` or `%` is parsed as part of the URI, so SQLite can
  open a different file and, if `mode=ro` is lost, open it writable. `chroma_readonly.py` already
  uses `Path.as_uri()`.
- **Needs.** One shared helper and one test with a `?#%` directory name. `chroma_write_guard.py` is
  Safe Harbor code, so that part is a separately reviewed change; the owner's OK for `eval_corpus/`.

### B7. A reader holds its read transaction while the consumer iterates

- **Where.** `chroma_readonly.py:168` `iter_collection_metadata_rows`; consumers `brief.py:517` and
  `doctor.py:1096` do work per row.
- **What.** Every reader begins a transaction; a consumer that pauses holds the read lock and blocks
  a writer until the generator closes.
- **Needs.** A decision whether a consumer needs one consistent snapshot or may read page by page
  (keyset pages with a short transaction each). Many consumers fail in the local baseline, so only
  CI verifies this fully.

### B8. SQLite from two libraries in one process

- **Where.** The attestation's change fingerprint and header probe, beside Chroma's native client.
- **What.** Python `sqlite3` and Chroma's Rust SQLite do not coordinate POSIX locks inside one
  process. Pre-existing; the lock tests and the header probe already run in a child process.
- **Needs.** A design decision: do all SQLite reads in a process that holds no native client, or
  accept the hazard for a private copy (the current position).

### B9. A vector segment substituted outside Chroma is not detected

- **Where.** `collection_change_fingerprint` in `chroma_readonly.py`.
- **What.** The fingerprint covers SQLite state only. An HNSW segment file replaced by a hostile
  writer, with the same SQLite content, passes. Outside the stated threat model (a private copy).
- **Needs.** A decision whether to widen the model. Hashing segment files is expensive on a 7 GB copy.

## C. Considered and deliberately not changed

- **A 33-byte blob sequence id decodes as a large integer.** The installed Chroma has no sequence-id
  decoder and no authoritative width rule, so none is imposed; `_sequence` matches the repo's own
  `_seq_id_strict` in `chroma_write_guard.py`.
- **A provider raising a custom `BaseException` or a `BaseExceptionGroup`** escapes `_embed_row`
  with little context. It fails closed (nothing is published and the temporary file is removed).
  Catching `BaseException` would also swallow `KeyboardInterrupt`; if wanted, handle
  `BaseExceptionGroup` only.

## D. Verification debt and housekeeping

- **GitHub CI is the only place the full launcher runs**, and its pytest job takes about 1 hour
  20 minutes, so a change in this area is not verified until it has run there. The follow-up
  change that added this file (PR #423) was green on all six checks. The first PR's run
  failed once, in `tests/test_chroma_write_guard.py::test_native_crash_mid_write_leaves_the_shared_index_clean`
  (`attempt to write a readonly database` in `vector_census`); a rerun passed and 140 local runs
  under the CI launcher did not reproduce it. If it recurs on `main`, it needs its own ticket.

## How to verify a change in this area

Local checks miss two things CI catches; run both.

1. Targeted tests (Python 3.11, chromadb 1.5.9):
   `python -m pytest tests/test_chroma_embed*.py tests/test_chroma_store_embed_identity.py tests/test_chroma_readonly*.py tests/test_chroma_restore_drill*.py`
   gives 393 passed and 1 xfailed (the B1 marker) at the time of writing.
2. The write-guard suite only works under CI's launcher; plain pytest fails 16 of its tests even on
   `main`: `python -I -S -B tests/_safe_harbor_t3_worker.py run-guard` (24 passed).
3. `R0801` duplicate-code is computed over the whole repository, so a per-file lint cannot see it:
   `pylint --disable=all --enable=duplicate-code $(git ls-files '*.py')` reports 71 findings on a
   clean tree; more than that fails the pylint gate. Also keep `chroma_store.py` under the 1,000-line cap.
4. Governed bookkeeping, in this order: update the sha256 of a hashed file in
   `config/repository-knowledge/openclaw-watch-scope-v1.json`, and add an `unrelated` entry, in
   sorted position, for every new tracked path (a new test or a new document fails the manifest
   test until it is classified); regenerate `docs/plans/R2B-V2-WRITER-COVERAGE-INVENTORY.json` **last** with
   `write_v2_inventory_file()`; commit; then run the nine governed files
   (`test_r2b_v2_corrective_viii`, `test_r2b_v2_implementation_revision`, `test_r2b_v2_coverage`,
   `test_repository_knowledge_committed_manifest`, `test_repository_knowledge_scope`,
   `test_shadow_writer_coverage_scan`, `test_shadow_writer_gate_c3`,
   `test_file_generation_read_path_inventory`, `test_t3_residual_closure`): 84 passed on a clean
   tree (the manifest test skips on a dirty one).
5. The full suite has 265 environment-dependent failures locally (213 failed and 52 errors) that are
   the same on `main`; compare failing test ids with a run of the base commit, not counts. At the
   time of writing (`c88181c` plus docs) 3,745 tests pass.
