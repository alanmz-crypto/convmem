# Issue: each incremental commit holds the global index-write lock for about 3.5 minutes, up to 24% of a day

**Status:** Open (measured from the watcher journal). A cheaper proof exists
only in shadow mode.
**Severity:** Medium
- Every other index writer waits behind it: Track A `index --file`, record
  approval indexing, `add` and refine.
- The cost grows with corpus size, not with the size of the change.

**Discovered:** 2026-10-22, Claude (Opus 5.5)
**Files:** `incremental_jsonl.py:2703-2856` (the commit body under
`index_write_flock`), `_non_source_collection_digest`, the
`verify_non_source` phase

## Measurement

Source: the `incremental_commit_phase_timing` events forwarded by
`convmem-watch.service`, 2026-10-18 through 2026-10-22. That is 362 commits.

| Day | Commits | Write-lock (C1) hold | Share of day |
|---|---|---|---|
| 10-18 | 40 | 2.28 h | 10% |
| 10-19 | 89 | 5.63 h | 23% |
| 10-20 | 69 | 4.19 h | 17% |
| 10-21 | 61 | 3.55 h | 15% |
| 10-22 | 103 | 5.78 h | 24% |

- Average hold is **213 s**; the maximum is **487.6 s**.
- Average phase cost per commit:

| Phase | Seconds |
|---|---|
| `non_source_digest` | 79.0 |
| `verify_non_source` | 75.1 |
| `before_images` | 27.2 |
| `export_reconcile` | 20.9 |
| `apply` | 7.6 |

- `full_inventory_passes` is `{"conversation_summaries": 2, "knowledge_units": 2}`
  on **all 362** commits.

## Root cause

Under `source_flock` and the global `index_write_flock`, every commit:
1. digests **every non-source row** of both collections before applying,
2. applies the change, then
3. digests them all again to prove nothing outside the source changed.

#404 removed a *third* redundant pass, but two full passes remain by design. So
the cost is O(corpus), about 112k units plus summaries, for a change touching a
handful of rows.

## Why it matters

- Any writer arriving during a commit blocks for up to about 8 minutes. That
  includes an agent's Track A index at handoff and `convmem record
  --approve-last` indexing.
- The cost rises with every unit added. 100 or more commits a day is already
  about 6 hours of exclusive lock.
- `export_reconcile` (about 21 s) touches the 5.8 GB export under the same
  lock; see
  [units-export-whole-file-reads-16gib.md](units-export-whole-file-reads-16gib.md).

## Suggested direction

- #405 already runs a source-scoped mutation-proof observer in shadow mode
  (`mutation_proof_observer = "shadow"` in the live config), recording receipts
  under `scoped-shadow/`.
  - The next step is to review those receipts against the full-digest verdicts.
  - If they agree, promote the scoped proof to commit authority. That is a
    gated, Ryan-owned decision.
- In the meantime, a cheaper option: compute the non-source digest from an
  incrementally maintained per-collection hash. One example is an XOR or sum
  of row digests, updated on write. That would replace the full scans without
  changing the proof's meaning.

## Notes

- I found no doc or issue tracking the lock-hold duration itself; searching
  `docs/` for `c1_hold` and `non_source_digest` finds nothing. #405's PR frames
  this as "cheaper commit integrity proofs" but doesn't quantify the lock
  impact.

## Addendum (Claude, 2026-10-23): the shadow receipts do not agree yet

- I reviewed the #405 shadow receipts suggested above. The candidate scoped policy disagrees with the full proof on **131 of 250** commits (all `knowledge_units` upserts, `foreign_target`), so it is not promotable yet. Details: [scoped-proof-shadow-foreign-target-disagreement.md](scoped-proof-shadow-foreign-target-disagreement.md).
- **Observability gap:** C1 *wait* time is not logged by legacy index children or before the incremental lock. Logging it would show whether the Kiro legacy child's 900 s timeouts on 2026-10-20 and 2026-10-21 were partly spent waiting behind these holds; see [watch-timeout-quarantines-invisible-to-doctor.md](watch-timeout-quarantines-invisible-to-doctor.md). This is plausible but unproven.
- An independent tally over 2026-10-19 to 2026-10-23 (322 commits) agrees: p50 hold 198.5 s, p90 253 s, max 487.6 s, apply p50 1.5 s, 288 of 322 commits transforming a single chunk.

## Addendum (Claude, 2026-12-03): status and cautions before anyone starts

- Not started: no branch or PR found for it as of 2026-12-03 (searched PR titles and branch names only). The original file is untracked in the shared checkout; this copy was committed on `docs/2026-12-03-trail-session-leftovers` so it is not lost.
- Check first whether `incremental_jsonl.py`, which holds the commit body, is still reserved for the "Arc Codex" arc: `docs/inter-model/KIRO-2026-09-18-r2b-rebind-blocker-corrected-handoff.md` says it is off-limits to unrelated work without explicit authorization. That arc may have closed since (#399 and #411 merged); verify, do not assume.
- Trail: `index_write_flock` is defined once, and Trail found 14 of 14 importing caller files (2026-11-24, not re-run). `trail_file_api` on the large file saves reading. The timing analysis and the cheaper-proof design are reading work, not Trail work.
- Any edit to governed files turns the shadow-writer inventory, the repository-knowledge manifest hashes and the R2B digest red. The R2B digest should be regenerated last, by someone other than the change's author (PR #422 shows how that went).
