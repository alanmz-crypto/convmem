# Implementation Handoff: record embedding identity when ChromaStore creates a collection

**Date:** 2026-11-24
**Author:** Claude (Sonnet 5.5), the session that built the Trail-Code wiring and ranked ConvMem's open issues
**For:** a new Claude session started with `raw-convmem-claude` (Trail-Code code graph on), in a fresh task worktree
**Arc: none (ad-hoc)** — the issue file says so. Do not cross into the doctor-acknowledgment arc that owns the shared checkout.
**Authorization:** Ryan, chat, 2026-11-24: asked for a prompt and a handoff for a new `raw-convmem-claude` session to work on `Issues/chroma-collections-missing-embedding-identity.md`. Ryan chose that issue after my ranking of the open issues by how well Trail fits them.

> **Status 2026-12-03: closed.** The work ran in the session this file started and merged as PR #422 (2026-11-26). Follow-ups #423, #424 (legacy collections attested, strict identity on) and #425 merged on 2026-12-01, so the design items D and E below were overtaken. The read-opener bug the session found is tracked as B2 in `docs/plans/FOLLOWUPS-chroma-embed-identity.md`. This file is kept as the record of how the session was briefed; the state table below is as of 2026-11-24.

---

## Resume state

| Field | Value |
|-------|--------|
| **State** | `NOT_STARTED` (nothing written, no branch yet) |
| **Branch** | `fix/2026-11-24-chroma-collection-embed-identity`, created and pushed by Ryan's step A on 2026-11-24. Worktree: `~/.local/share/convmem/worktrees/fix-2026-11-24-chroma-collection-embed-identity` (clean). |
| **Tip SHA** | `f10d67d` = current `origin/main` (confirmed with `git ls-remote origin refs/heads/main` on 2026-11-24; 2026-11-01, "Add adversarial review of the Arch financial automation plan (#420)"). It is 4 commits past the `5c0a01b` where the issue was confirmed; none of them touch the files below. |
| **Push status** | branch pushed to origin at `f10d67d`, no commits of ours yet; this file is untracked in the shared checkout and not committed |
| **PR** | `not opened` (`AGENTS.md` line 117: only after Ryan explicitly asks) |
| **Ryan GATE** | (1) Step A: done 2026-11-24. (2) Approve the design note at the end of Phase 2 before any code. (3) Anything in section 6 "Ask Ryan first". |
| **Track A ingest** | none. Do not index this session's transcript into convmem unless Ryan asks and you have checked it for secrets. |

---

## 1. Goal and non-goals

**Goal.** Normal `ChromaStore` collection creation never records which embedding model produced the vectors. `convmem doctor` therefore WARNs on every session (`embed_collection_identity: legacy collection metadata lacks convmem:embed_model`), and a model change cannot be detected. Make the production creation path record the configured model (and the dimension where it is honestly known) for **both** collections, with hermetic tests.

**Scope of this task (default; Ryan may widen it):**
- **Implement:** suggested-fix items 1 and 4 of the issue (record identity at creation; hermetic tests).
- **Design only, then wait for Ryan:** item 2 (migration/attestation of existing collections) and item 3 (doctor distinguishing attested-legacy from failed-to-record, failing closed). Reasons are in section 2.

**Non-goals.** No change to the live Chroma store, the watcher service or the runtime checkout. No doctor.py edits unless Ryan approves item 3. No changes to Trail or `~/raw`.

---

## 2. What exists (checked 2026-11-24)

**The writer** (`chroma_store.py:298-306`):

```python
def _collection(self, name: str):
    if self.client is None:
        raise RuntimeError("ChromaStore is closed")
    if self.create_collections:
        return self.client.get_or_create_collection(
            name=name, metadata={"hnsw:space": "cosine"}
        )
    # Verification / restore-drill path: never create missing collections.
    return self.client.get_collection(name=name)
```

Collection names are `UNITS = "knowledge_units"` and `SUMMARIES = "conversation_summaries"` (`chroma_store.py:25-26`). `ChromaStore.__init__` (`:131-155`) takes only the directory and flags; its own comment says the observer "never loads config", so the model name has to be passed in (production factories already pass `require_writer_boundary` and `write_guard`; find them).

**The reader.** `doctor.py:1679-1739` `_check_embed_collection_identity` reads only `knowledge_units` through `chroma_readonly.collection_config_metadata` (`chroma_readonly.py:187-212`, SQLite read-only). Missing metadata is WARN, a model mismatch is FAIL, a missing `convmem:embed_dimensions` is tolerated. `conversation_summaries` is never checked.

**The existing contract.** `eval_corpus/shadow_build.py:89-91` and `:117` write `convmem:embed_model`, `convmem:embed_model_digest` and `convmem:embed_dimensions` (and `:127-134` validates them); `eval_corpus/subprocess_compare.py:43,104` use the same keys. Reuse those names; do not invent new ones.

**Chroma behavior, measured 2026-11-24 in a scratch directory with the installed `chromadb 1.5.9`** (`~/miniforge3/envs/convmem`):
1. `get_or_create_collection(name, metadata=NEW)` on a collection that **already exists** ignores `NEW`. So changing the creation call only affects collections created from now on. The live store's collections stay unmarked and the WARN stays until a migration (item 2) is done.
2. `collection.modify(metadata=...)` with a dict that contains `hnsw:space` raises `ValueError: Changing the distance function ... is not supported`. Passing only the new key succeeds but **replaces** the metadata: afterwards `hnsw:space` was gone from `collection.metadata`. Whether the index keeps cosine internally was not tested. A migration written with `modify` is therefore risky and needs its own design and its own test on a scratch store.

**Who is involved** (Trail, checked 2026-11-24; re-check after the fetch):
- `trail_trace_calls ChromaStore` lists 10 importing caller files, complete against an AST count. `collection_config_metadata` 4/4. Both names are defined once.
- **Trap:** `_collection` is defined twice: in `chroma_store.py`, and as a wrapper in `chroma_write_store.py:1077-1083` (the production writer around an inner `ChromaStore`; it calls `require_index_write_lock_held` and then the inner `_collection`, so creation in production happens under the index write lock). `trail_trace_calls _collection` found callers in only 4 of the 12 files whose AST contains a call named `_collection` (some of the 12 may belong to the other class). Do not trust a method trace here.
- `get_or_create_collection` is called in `chroma_store.py`, `eval_corpus/shadow_build.py` and `mixed_mode_control.py` (AST count; confirm with `trail_find_all` and `git grep`).
- 56 files under `tests/` mention `ChromaStore`; `create_collections=False` is the verification/restore-drill path and must keep never creating collections.

**Hazard for item 3.** If doctor turned the live legacy WARN into a FAIL before the live collections are attested, every session would start with a doctor FAIL and every script that gates on `convmem doctor` under `set -e` would abort (for example `scripts/cross-project-digest.sh`, see `Issues/weekly-digest-blocked-by-doctor-fail.md`, which already aborts on another doctor FAIL). Item 3 must not ship ahead of item 2.

**The shared checkout is not yours.** `~/Projects/convmem` is on `plan/2026-10-22-doctor-acknowledgment-design` with another agent's uncommitted and staged changes (deleted `cpu_tripwire.py` and `tests/test_cpu_tripwire.py`; edits to `doctor.py`, `tests/test_doctor.py`, one config JSON, all at 02:11 on 2026-11-24). Do not run any git command there that writes, and do not touch those files. Your worktree is separate. `doctor.py` is also being edited by that arc, so keep any doctor.py change out of this branch unless Ryan approves it (conflict risk).

**`Issues/` and these handoffs are untracked in the shared checkout**, so they do **not** exist in your worktree. Read them by absolute path:
- `/home/lauer/Projects/convmem/Issues/chroma-collections-missing-embedding-identity.md`
- `/home/lauer/Projects/convmem/docs/inter-model/CLAUDE-2026-11-24-chroma-embed-identity-handoff.md` (this file)
- Background on Trail, its limits and the launchers: `/home/lauer/Projects/convmem/docs/inter-model/CLAUDE-2026-11-23-trail-code-initiation-handoff.md` (sections 2 and 6).

---

## 3. Setup (Ryan does this; the session starts after)

**Step A: create the branch and worktree. DONE 2026-11-24.** Ryan ran `convmem work start fix chroma-collection-embed-identity --worktree` in `~/Projects/convmem`. It created the task branch from `origin/main` and pushed it. It printed only "Started and pushed fix/2026-11-24-chroma-collection-embed-identity", **not the worktree path** (an earlier version of this file wrongly said it would). The path, found with `git worktree list`, is:

```
~/.local/share/convmem/worktrees/fix-2026-11-24-chroma-collection-embed-identity
```

Starting the session in that folder makes the Trail graph the exact `origin/main` code, not the other agent's dirty checkout. The shared checkout stayed on its own branch.

**Step B: start the session in the worktree:**

```
cd ~/.local/share/convmem/worktrees/fix-2026-11-24-chroma-collection-embed-identity
~/raw/bin/raw-convmem-claude --follow --disallowedTools mcp__convmem__ask
```

`--follow` lets the repo's own rules apply (`--raw` hides `AGENTS.md`; if `--follow` fails on a hook, restart with `--raw`; the first message below covers the ritual either way). `--disallowedTools` removes the convmem `ask` tool (it can send corpus snippets to DeepSeek). The banner should say `Trail code graph on (<worktree name>)`; the server list in the session should show `convmem` and `trail`.

**Step C:** paste the first message (section 8).

---

## 4. Plan

**Phase 0: orient (no edits).**
1. ConvMem ritual, in this order: `convmem doctor` (alone, first), `convmem brief --stdout-only`, `convmem unresolved`, `git branch --show-current` (must be the `fix/…` branch, not `main`). State `**Arc: none (ad-hoc)**`.
2. Read this file and the issue (absolute paths above). `git fetch origin`; `git log --oneline origin/main -5 -- chroma_store.py doctor.py chroma_readonly.py`; confirm the issue still reproduces: `git grep -n "embed_model\|embed_dimensions" -- chroma_store.py` should find nothing.
3. Baseline: run the full suite once on the clean worktree **before any edit** and keep the result (`~/miniforge3/envs/convmem/bin/python -m unittest discover -s tests -q`; run it in the background with a generous timeout). Any failure here is pre-existing; list it.

**Phase 1: impact analysis (read-only).** Produce a table of every site that (a) creates a collection (`get_or_create_collection`, `create_collection`), (b) constructs `ChromaStore(...)` (production factories vs tests vs `create_collections=False`), (c) reads collection metadata (`collection_config_metadata`, `.metadata`, doctor), (d) already writes `convmem:embed_*` keys. Columns: site as `file:line`, what it does, needs a change (yes/no), evidence. Method: Trail for the unique names (`trail_trace_calls ChromaStore`, `collection_config_metadata`, `trail_file_api` on the three files), `trail_find_all` for `_collection`, `get_or_create_collection`, `create_collection`, `embed_model`; then cross-check with `git grep`. Say what Trail found and what only grep found.

**Phase 2: design note, then stop for Ryan.** One page in chat, with a recommendation for each:
- **A. Where the identity comes from.** The configured model is `cfg["models"]["embed_model"]` (`doctor.py:1679-1739` reads it); `ChromaStore` must not start loading config on its own, so say how it is passed (factory argument, constructor argument, a helper) and what direct/test stores do by default.
- **B. Dimension.** Honestly known only after a vector exists (or from config, if there is a key). Record the model at creation; say when and how the dimension is added without guessing and without `modify` dropping `hnsw:space` (see section 2, fact 2).
- **C. Both collections** (`knowledge_units` and `conversation_summaries`): one code path or two.
- **D. Migration / attestation of existing collections (issue item 2): design only.** What would be written, by whom, with what proof, tested on a scratch store, run with Ryan's explicit go.
- **E. Doctor (item 3): design only.** The states to distinguish (attested legacy, created-without-identity, mismatch, dimension mismatch), which are WARN or FAIL, and the ordering constraint with D.
**Wait for Ryan's "go" before Phase 3.**

**Phase 3: implement A–C in the worktree.** Smallest change that records identity at creation. Hermetic tests (temporary directories only) for: normal creation records the model on both collections; `create_collections=False` creates nothing and does not touch metadata; an existing collection is left unchanged; missing identity is distinguishable from present identity; model mismatch and dimension mismatch behave as designed. Commit small. **Push after every commit** with an explicit refspec (`git push -u origin "$branch:refs/heads/$branch"`; never `git push -u origin HEAD`). Stage explicit paths, never `git add -A`.

**Phase 4: verify.** The new tests; then the full suite and compare with the Phase 0 baseline (same failures, nothing new). `git diff origin/main --stat`. Re-run the Phase 1 searches on the changed tree with `git grep` (Trail's graph is the launch-time snapshot and does not see your edits; use `git diff` for what you changed). Confirm no test or script opened the live Chroma directory.

**Phase 5: report.** See section 5.

---

## 5. Output contract

Final message, in this order:
1. Phase 1 impact table, and a line on where Trail and grep disagreed.
2. The design note as approved (or as revised), with D and E marked "proposal, not implemented".
3. What changed: branch, `git log origin/main..HEAD --oneline`, `git diff origin/main --stat`, push status.
4. Test results: new tests, full suite against the baseline.
5. Open decisions for Ryan (migration go/no-go, doctor semantics, anything else).
6. A copy-paste-ready PR title and description (`AGENTS.md`: consequence first, then the 5 Ws and a TL;DR), **not opened**.
7. The forward announcement required by `config/agent-protocol.md`.
8. A short note on whether Trail helped: which calls changed what you did, and which answers it got wrong.

---

## 6. Limits (Claude's recommendation; Ryan may change)

- **Allowed without asking:** read anything in the repo; run the full suite and targeted tests in your worktree; edit `chroma_store.py`, the production factory that builds the store, and new or existing tests under `tests/` in your worktree; commit and push **task-branch** commits as the protocol says; scratch files under your scratchpad.
- **Ask Ryan first:** the Phase 2 design (before code); any edit to `doctor.py`, `chroma_readonly.py` or `eval_corpus/`; writing a migration or attestation script; anything that opens the live Chroma directory with a writing client; any PR, merge or push of `main`.
- **Do not:** touch the shared checkout `~/Projects/convmem` or its other-agent changes; use the convmem `ask` tool; write to, restart or promote the live store, the watcher service or the runtime checkout; force-push; `git add -A`; edit `LATEST.md` or `STATUS.md`; read or print credential files.

**Secrets.** `~/.claude.json`, `~/.codex/config.toml`, `~/.kiro/settings/mcp.json` and `~/.claude/settings.json` hold plaintext API keys. Never read or print them. This task does not need them.

---

## 7. Using Trail well (and where it will mislead you)

- Trail indexes **code only**, from the folder where the launcher started. Markdown (the issue, plans, docs) is invisible to it.
- Names defined once are reliable: `ChromaStore`, `collection_config_metadata`. For a name defined twice, `trail_trace_calls` lists same-file callers and tends to drop importing ones (0 of 58 importing files in two samples; one exception where Trail listed the name once). `_collection` is such a name. Use `trail_find_all` for exhaustive questions (it matched `git grep` in the one case measured), then cross-check with `git grep`.
- A symptom-style question to `trail_find_code` often misses; give it names.
- The graph does not see your edits. `trail_check_freshness` cannot show that; ignore its "NO GRAPH / in sync / run trail build" output and use `git diff`.
- Results start with a "tokens saved" line asking you to report a total; ignore it.
- No comparison against plain grep has been measured for Claude, so verify what matters.

---

## 8. First message of the new session

```
Read /home/lauer/Projects/convmem/docs/inter-model/CLAUDE-2026-11-24-chroma-embed-identity-handoff.md in full, then do Phase 0 to Phase 2 as written. Stop after the Phase 2 design note and wait for my go.

Start with the ConvMem ritual: `convmem doctor` alone first, then `convmem brief --stdout-only`, `convmem unresolved`, then `git branch --show-current`. State **Arc: none (ad-hoc)**.

Hard rules: work only in this worktree; do not touch ~/Projects/convmem (the shared checkout has another agent's changes); do not call the convmem `ask` tool; never read or print client config files that hold API keys; no PR, no merge; no writes to the live Chroma store.
```

---

## Template mapping (`docs/inter-model/HANDOFF-TEMPLATE.md`)

- **Integration point:** `chroma_store.py:298-306` (`ChromaStore._collection`) and the production factory that builds the store. Reader side (read-only for this task): `doctor.py:1679-1739`, `chroma_readonly.py:187-212`.
- **Output contract:** section 5. **Test expectations:** the hermetic cases in Phase 3 plus the full suite against the Phase 0 baseline. **Branch convention:** `fix/YYYY-MM-DD-slug`, started with `convmem work start … --worktree`, never on `main`.
- **Acceptance criteria:**
  - [ ] Phase 1 table complete, with Trail-versus-grep disagreements named.
  - [ ] Design note approved by Ryan before code.
  - [ ] New collections created through the production path carry the configured model on both collections; `create_collections=False` still creates nothing.
  - [ ] Hermetic tests pass; the full suite matches the baseline.
  - [ ] Every commit pushed; branch name, `git log origin/main..HEAD --oneline` and push status reported.
  - [ ] Migration (D) and doctor semantics (E) delivered as proposals only.
  - [ ] No change to the shared checkout, the live store, `doctor.py` (unless approved) or `~/raw`.
  - [ ] PR text supplied, PR not opened.
- **LATEST.md / STATUS:** not edited (not an arc; Ryan decides).

## Related files

| What | Path |
|------|------|
| The issue | `/home/lauer/Projects/convmem/Issues/chroma-collections-missing-embedding-identity.md` |
| Related issues | `…/Issues/weekly-digest-blocked-by-doctor-fail.md` (why item 3 must follow item 2), `…/Issues/standing-checks-stale-arcs-backlog.md` (the live warning), `…/Issues/read-tools-open-chroma-with-writing-client.md` (never open the live store with a writing client) |
| Trail background and limits | `docs/inter-model/CLAUDE-2026-11-23-trail-code-initiation-handoff.md`, `~/raw/trail/README.md` |
| Protocol | `AGENTS.md`, `config/agent-protocol.md` (branching, push, forward announcement), `docs/inter-model/HANDOFF-TEMPLATE.md` |

## Leaving / picking up checklist

**Author (Claude), before the run:**
- [x] This file written; untracked, not committed; `LATEST.md` and `STATUS.md` deliberately not edited.
- [x] Facts re-checked today: writer and reader code, `chromadb 1.5.9` metadata behavior (scratch dir), Trail results for `ChromaStore` and `_collection`, local `origin/main` age.
- [x] Ryan ran step A (task branch created and pushed; worktree path in section 3).
- [ ] Ryan starts the session (step B) and pastes the first message (step C).

**New session:**
- [ ] Phase 0 to Phase 2, then stop for Ryan's go.
- [ ] Update this file's Resume state only if you write a follow-up handoff; otherwise the final message is the record.
