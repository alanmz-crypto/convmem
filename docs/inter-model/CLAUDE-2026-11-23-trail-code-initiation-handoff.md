# Handoff: Start using Trail-Code in ConvMem (raw launchers, then plain clients)

**Date:** 2026-11-23
**Author:** Claude (Sonnet 5.5), session that built the Trail wiring for Claude and Codex
**For:** a new Claude session, started in `~/Projects/convmem`
**Arc: none (ad-hoc)** — tooling work outside the ConvMem product arcs. Do not cross into the arc on this branch (doctor acknowledgment design).
**Authorization:** Ryan, chat, 2026-11-23: goal = "Verify and use as-is"; cover Claude Code, Codex CLI and Kiro CLI, raw and plain; handoff in `docs/inter-model/`; asked for a recommendation on limits (section 7 is that recommendation, change it if you disagree).

---

> **Update 2026-11-25:** superseded by `CLAUDE-2026-11-25-trail-auto-launch-status.md`. Option C no longer holds: Trail is on by default in git folders and `rc` offers every combination; the user guide is in `~/raw/README.md`.

## Resume state

| Field | Value |
|-------|--------|
| **State** | `BLOCKED_ON_RYAN` (the work is finished: Phase 1 done and Phase 2 decided as option C on 2026-11-24, see sections 3 and 4; what is left is Ryan's call on a `LATEST.md` bullet and a commit; no half-applied edits) |
| **Tip SHA** | `a7a04a6` (ConvMem HEAD when this was written) |
| **Push status** | `local-only`: this file is untracked and not committed; nothing pushed |
| **PR** | `not opened` |
| **Ryan GATE** | Phase 2: choose A, B or C (section 4). Also: whether this file gets a `LATEST.md` bullet and a commit (see the deviation note below the table) |
| **ConvMem branch** | `plan/2026-10-22-doctor-acknowledgment-design` (shared with the doctor-ack arc; 37 untracked entries pre-exist (`git status --short` shows 38 with this file); do not `git add -A`; do not commit here) |
| **Where the work lives** | `~/raw` (launchers, Trail server, selftest), not in the ConvMem repo |
| **Backups of pre-change files** | `~/raw/.backup/2026-11-23-trail-claude-codex/`, `~/raw/.backup/2026-11-23-nongit/` |
| **This file** | untracked; not committed; `LATEST.md` and `STATUS.md` deliberately not edited |

**Deviation from `config/agent-protocol.md` "Leaving work":** the contract also asks for a `LATEST.md` bullet, a STATUS line and a push. They are not done: this is not a ConvMem arc and the branch belongs to another one. Ryan decides. The template sections that do not fit a tooling task are mapped in "Template mapping" near the end.

---

## 1. Goal and non-goals

**Goal.** Make sure every way Ryan starts an agent in ConvMem can use Trail's code graph, and that he knows which ways do.
1. **Verify as-is** that the three raw launchers start Trail in ConvMem and that models use it.
2. **Plain clients** (plain `claude`, plain `codex`, plain `kiro-cli`): they have no Trail today. Work out how they could get it, **propose, and wait for Ryan's decision**. Do not wire them on your own (section 7).

**Non-goals.** No A/B evaluation for Claude/Codex. No change to Trail's seal (`lib/seal-trail.sh`). No ConvMem product code changes.

---

## 2. What exists (verified 2026-11-23)

Trail = a prebuilt graph of code symbols and call edges, served by six read-only MCP tools (`trail_find_code`, `trail_find_all`, `trail_trace_calls`, `trail_file_api`, `trail_repo_map`, `trail_check_freshness`) from a sealed process: no network, empty home, the repo as a read-only snapshot.

| Piece | Path |
|---|---|
| Sealed server and snapshot/graph builder | `~/raw/bin/raw-trail-mcp` (`--prepare` builds and prints the version dir; not on PATH) |
| Setup + steering shared by Claude/Codex launchers | `~/raw/bin/raw-convmem-trail.sh` |
| Launchers (convmem + Trail, raw mode) | `~/raw/bin/raw-convmem-claude`, `raw-convmem-codex`, `raw-convmem-kiro` (Kiro also has `raw-convmem-trail-kiro`) |
| Steering text the model gets | `~/raw/trail/steering/trail.md` (Claude/Codex get a copy adapted by `raw_trail_steering`) |
| Docs | `~/raw/trail/README.md`, "Raw + convmem" in `~/raw/README.md` |
| Graph cache | `~/raw/.homes/trail-cache/<folder>-<hash>/v-<fingerprint>/` |
| Self-test | `~/raw/bin/raw-selftest` (about 20 model calls) |

Behavior of the raw launchers: Trail on by default; `RAW_CONVMEM_TRAIL=0` starts convmem alone. In any folder they fall back to convmem alone, with a notice, on a build failure (Claude and Codex also on an empty graph). **Non-git folders only:** a folder that is not a git checkout gets "the files git would add" through a shadow git dir kept in the cache (nothing written into the folder), and `$HOME`, `/`, top-level system folders and trees over 5000 files are refused (`raw-trail-mcp` checks these only in that branch).

**ConvMem specifically** (measured today): 1,653 tracked files, 1,644 in the snapshot (the 9 left out are exactly the agent-instruction files: `AGENTS.md`, `.codex/config.toml.example`, 3 under `.cursor/`, 4 under `.kiro/`; excluded on purpose); graph = 721 code files, 10,605 symbols, 35,106 call edges; ~54 MB; `--prepare` takes ~3 s on a cache hit, ~7 s to build. Trail indexes code only: **the 790 markdown files (756 under `docs/`) are invisible to it.**

**Value evidence.** Evaluation `~/raw/eval/` ("plan 3.27" in `~/raw/trail/README.md`) on ConvMem `4b4796b`, Kiro + Sonnet 5.5, six code-reading tasks: cost −34% with steered Trail (P < 0.001), recall at parity within noise, safety invariants named 45/90 vs 52/90 (P 0.14); the preregistered invariant rule fired for the steered arm on tasks 1-4 and a second grading pass called that chance (5 observed vs 3.1 expected, P 0.16): not shown, not ruled out. Without steering the model never called Trail unprompted (0 of 10). **Not measured:** Claude and Codex (they have grep; Kiro in the evaluation had none), so expect a smaller saving. Details: `~/raw/eval/kit/REPORT-NOTES.md` items 14-19.

**Known limitation (verified 2026-11-23 on ConvMem; found while reviewing this handoff).** For names defined twice in the snapshot, `trail_trace_calls` lists the callers that sit in the defining files and, in every case measured where Trail's output lists two or more definitions of the name, none of the callers that import the name from elsewhere. `build_ledger_index` (the evaluation's task-5 symbol) is defined in `ledger.py` and in `docs/chatgpt-pack/ledger.py`: Trail listed 7 callers, all in those two files, while `git grep` finds 12 call sites in `evidence.py`, `monitor.py`, `observe.py`, `propose_decision.py` and `unresolved.py`. In a copy of the tracked files without `docs/chatgpt-pack/`, the same query lists callers in all of those modules and in tests. For four symbols defined once (`apply_evidence_rerank`, `list_unresolved`, `prepare_observation_ingest`, `canonical_json`) Trail's caller files include every file `git grep` finds (file level only; sites not compared). A larger survey the same day used the 30 names an independent reviewer sampled (seed 20261123; 15 defined twice, 15 once) and scored by syntax tree: calls, not mere mentions, with callers split into same-file and importing files. Same-file callers were found 35 of 35 times. Importing callers were found **0 of 11 for the five duplicated names that have any** (and 0 of 6 for `build_ledger_index`), against 5 of 5 for the four unique names that have any (name level 0/5 vs 4/4, Fisher one-sided p ≈ 0.008). Script and per-name rows: `~/tmp/codex-review/survey/`. `trail_find_all` was complete (60 hits) either way, and the steering tells models to use it for exhaustive questions. The old Kiro smoke answer ("callers come from two files", `~/raw/eval/evidence/convmem-trail-smoke.txt`) shows the same failure. A second sample (Codex run 2, seed 20261124, drawn only from names that have importing callers; I re-scored its 30 names myself: `~/tmp/codex-review/survey/survey-run2-recheck.py`) agrees: importing callers found for 0 of 45 files for the 14 duplicated names whose Trail output lists two or more definitions, and 31 of 31 for the 15 unique names. Over both samples that is 0 of 19 duplicated names and 0 of 58 importing files (one name is in both samples). One exception, and it is informative: `_proc_start_time` is defined in `chroma_write_store.py` and `eval_corpus/r2b_v2/coverage/proof.py` (identical apart from comments), but Trail lists **one** definition, and its callers then include the importing `eval_corpus/r2b_v2/lease.py`; the second definition and its same-file caller (`proof.py:531`) are absent. So the pattern fits "Trail lists the name twice", not "the source defines it twice". That makes an ambiguity in name resolution plausible, but it is still a hypothesis. (Codex's report named a second exception, `_has_symlink_component`; that was a misreading: its own Trail output has no `incremental_jsonl_canary_p2.py`, only function names containing `_p2` inside `incremental_jsonl_canary.py`.) Caveats: one repo; the ground truth is a name-based heuristic; run 2 conditioned its sample on having importing callers and run 1 did not; the mechanism is untested, and only `build_ledger_index` has an intervention (remove the copy and the callers return).

**Plain clients today** (checked 2026-11-23, read-only):
- Plain Claude Code: `~/.claude.json` user-level `mcpServers` has `convmem` and others, no Trail; the ConvMem project entry has no servers.
- Plain Codex: `~/.codex/config.toml` has `[mcp_servers.convmem]` (+ tool approvals), no Trail.
- Plain Kiro: `~/.kiro/settings/mcp.json` has `convmem`, no Trail; the repo ships `.kiro/steering/` and `.kiro/hooks/`.
- ConvMem's own instruction files (`AGENTS.md`, `.kiro/`, `.cursor/`, `.github/copilot-instructions.md`) do not mention Trail.
- Plain clients load the repo's rule files and the user's hooks/plugins. The raw launchers hide those, which is the point of raw mode.

---

## 3. Phase 1: verify the raw launchers in ConvMem (as-is)

Run from `~/Projects/convmem`. Scratch output goes to your scratchpad, never into the repo.

1. Snapshot the tree state first: `{ git status --short --ignored; git diff | sha256sum; git diff --cached | sha256sum; git ls-files -o --exclude-standard -z | xargs -0 -r sha256sum 2>/dev/null | sha256sum; sha256sum .codex/config.toml; } > <scratchpad>/status-before.txt`. Status lines alone miss a second edit to a file that is already modified, untracked or ignored (its status line does not change), so the snapshot also hashes the unstaged diff, the staged diff, every untracked file (43 files, 0.4 MB on 2026-11-24; the `artifacts` symlink is skipped by `2>/dev/null` and keeps only its status line) and the local `.codex/config.toml`. `--ignored` shows files `.gitignore` hides; other ignored files are listed but not hashed. Run twice in a row it gives identical output (checked). Compare after every phase; tracked files must not change and no new entries may appear.
2. `RAW_TRAIL_REPO=$PWD ~/raw/bin/raw-trail-mcp --prepare` → prints a `v-<fingerprint>` dir (currently `v-51c79d1d584e`; a new one only if tracked files changed). Check `snap/` has ~1,644 files and no `AGENTS.md`, `.kiro`, `.cursor`.
3. Is Trail on? (no model call)
   - The Claude and Codex launchers print `Trail code graph on (convmem)` on stderr at start-up (it comes from `raw-convmem-trail.sh`). `--version`/`--help` skip the setup, so no banner there.
   - Codex: `~/raw/bin/raw-convmem-codex --raw mcp list </dev/null` lists `convmem` and `trail` (configuration only, not proof that they connect).
   - Claude: `mcp list` does **not** work for these launchers (it prints "No MCP servers configured", because the servers are passed inline). Use the `mcp_servers` list in the `init` event of step 4.
   - Kiro: there is **no** banner. The wrapper prints a notice only on failure ("Trail graph unavailable here …"); the evidence is that notice's absence plus `@trail/` calls in step 4.
4. Real use, one task per client, the evaluation's task 5 (impact analysis). Prompt = `~/raw/eval/kit/tasks/preamble.txt`, `task5.txt`, `format.txt` joined with blank lines (the `kit/bin/eval-prompt` helper that the tasks README names does not exist). Add "Do not call the convmem `ask` tool" (it is pre-approved and can send corpus snippets to DeepSeek; `~/raw/README.md` lines 68 and 79-80). A prompt line is not a gate, so also block it: Claude `--disallowedTools mcp__convmem__ask` (the flag is in `claude --help`; passing it through the launcher and the exact tool name are untested, confirm in the `init` event); Codex: no gate verified (its MCP config has a `disabled_tools` key, untested), so after the run search the rollout for any `"server":"convmem"` call and report it; Kiro's `--trust-tools` below already leaves `@convmem/ask` out. Proof must be structural, not the model's say-so, **and the answer must be scored for recall**: check its caller list for `build_ledger_index` against the syntax-tree call sites, **not** against `git grep` (`git grep -n 'build_ledger_index(' -- '*.py'` returns 36 lines here: 11 in test files, 2 definitions, 2 docstring mentions in `ledger.py` and only 21 real calls). Expected non-test calls: 21 = 7 same-file (`ledger.py`, `docs/chatgpt-pack/ledger.py`) + 14 importing (12 in `evidence.py`, `monitor.py`, `observe.py`, `propose_decision.py`, `unresolved.py`, plus 2 in `docs/chatgpt-pack/observe.py`). Count `ast.Call` nodes whose function is the name or `x.build_ledger_index`, over non-test `*.py` files. Report file-level and call-site recall separately (section 2, known limitation), not only that it named real files.
   - Claude: `~/raw/bin/raw-convmem-claude --raw -p "<prompt>" --output-format stream-json --verbose` and look for `trail_*` tool calls and `mcp_servers` = convmem + trail `connected` in the `init` event.
   - Codex: `~/raw/bin/raw-convmem-codex --raw exec -s read-only -c model_reasoning_effort=low "<prompt>" </dev/null`; proof is `"server":"trail"` calls in the newest `~/raw/.homes/codex-convmem/sessions/**/rollout-*.jsonl`. **Always `</dev/null` with `exec`**, or it hangs on stdin.
   - Kiro: `~/raw/bin/raw-convmem-kiro --raw --no-interactive --trust-tools=fs_read,@trail,@convmem/stats "<prompt>" </dev/null` (flag syntax from `kiro-cli chat --help`; not run by me. Do not rely on this to keep `@convmem/ask` out: both Kiro agents list it in `allowedTools`, so it is pre-approved whatever `--trust-tools` says (found in Phase 1); only the prompt line protects, so check the session for any convmem call. If it stalls on a workspace-trust prompt, add `--trust-workspace`; if tool denials show up, widen `--trust-tools` and say so).
5. Run the **full** `~/raw/bin/raw-selftest` once (at least 20 model calls: a failed check is retried once, and it also covers Crush and the Kiro matrix; it has no slice or no-model option). The only recorded run is `~/.local/state/raw-selftest/last.txt`: 2026-11-22 05:51, 30 passed / 3 failed, which is **before all the Trail work**. During the Trail work I ran only the Trail checks, by hand (reported then as 15 no-model checks passed and, earlier, a model-based Trail slice at 17 passed); none of that was logged, so treat it as unconfirmed. A full pass has not been shown. Report any failure as is.
6. Repeat the step-1 commands but redirect to `<scratchpad>/status-after.txt` (never over `status-before.txt`), then `diff status-before.txt status-after.txt`. Nothing may differ: no new entries, no changed tracked files, no changed hashes.

**Done when:** a table of client × (banner, `mcp list` or init event, a real `trail_*` call, answer names real files) for Claude, Codex, Kiro, plus the full selftest result.

**Phase 1 result (2026-11-24).** Reported by the new session; I re-checked it from its scratchpad, the selftest log and the Codex/Kiro/Claude session records. The tree is unchanged (before and after snapshots identical, 83 lines). Task 5 with `ask` blocked (Claude: `--disallowedTools`, the init event lists no `ask`; Codex and Kiro: prompt line only, and both made 0 convmem calls).

| Client | Trail on | Trail calls | Recall of the 21 non-test call sites |
|---|---|---|---|
| Claude (Sonnet 5.5, $0.96, 3.6 min) | init event: convmem + trail connected | 19 (11 `trace_calls`, 8 `find_all`) + 40 Reads | 19/21 by the session's scorer; 16/21 by my stricter same-line scorer |
| Codex (low effort) | banner; `mcp list` | 54 `trail` calls, 0 convmem | 21/21 by both |
| Kiro 3.5.0 | no banner (expected); `mcp.log`: trail `connect.ok`, `listTools.ok`; the new steering text is in the session | 0 (5 `grep_search`, 2 `read_file`) | 14/21; 12/21 strict |

All three missed the `docs/chatgpt-pack/` copy; Kiro also missed four `observe.py` sites. Claude's first `trail_trace_calls build_ledger_index` returned only the two `ledger.py` files (the known limitation, section 2) and it recovered with `trail_find_all` and reads. Full `raw-selftest`: 49 passed, 2 failed (`~/.local/state/raw-selftest/2026-11-24_0156.log`); every Trail check passed. The two failures (kiro+convmem raw and follow, "no convmem stats result") are a test bug: `kiro_used` (`raw-selftest` line 118) searches only `~/raw/.homes/kiro-convmem/sessions`, but since Trail became the default Kiro writes to `kiro-convmem-trail`; I checked the sessions since the run: 4 stats results there, 0 in the old home. **Fixed 2026-11-24 (Ryan said go):** `kiro_used` now searches both homes (one line, `raw-selftest` line 120; backup `~/raw/.backup/2026-11-24-selftest-kiro-home/`). Checked without a model call by running the function against the existing sessions: new version true, old version false on the same stamp, and false with a stamp in the future. A full `raw-selftest` has not been re-run since; the next one should show 51 passed.

New findings: (1) Kiro 3.5.0 has its own `grep_search` and loads MCP tools lazily (`load_resource` with `tool::<server>::<tool>`, then `tool_call`; seen for `convmem::stats` in the selftest sessions). In this one run it never loaded Trail, so the evaluation's −34% (measured when Kiro had no grep) is not shown to carry over. n = 1 task. (2) `@convmem/ask` is pre-approved in both Kiro agents (step 4 corrected). (3) The session read `~/.kiro/settings/mcp.json`, which holds plaintext API keys, and they went into its transcript (section 6).

---

## 4. Phase 2: plain clients (propose only)

Question for Ryan: should plain `claude`, `codex`, `kiro-cli` get Trail, and scoped to ConvMem or everywhere?

Options to put in front of him, each with the exact diff you would apply (do not apply):
- **A. Per-project, ConvMem only.** Claude: a project entry (or `.mcp.json`); Codex: project `.codex/config.toml` (ConvMem already has a local, gitignored one, 365 bytes from 2026-08-18, next to the tracked `.codex/config.toml.example`; editing it counts as editing the ConvMem tree; check whether Codex honors it only for trusted projects); Kiro: `.kiro/settings/mcp.json` plus a steering file. These are files in the ConvMem tree: untracked/local vs committed is Ryan's call, and committing needs a branch and a PR (see AGENTS.md).
- **B. User-level, every folder.** One entry each in `~/.claude.json`, `~/.codex/config.toml`, `~/.kiro/settings/mcp.json`. Every folder Ryan opens would try to build a graph: git folders always; non-git folders too, except `~`, `/`, top-level system folders and trees over 5,000 files, which fall back to convmem alone with the reason (`raw-trail-mcp` lines 28-31 and 72; `~/raw/README.md` line 73). A non-git folder's snapshot also includes untracked files with unremarkable names.
- **C. Leave plain clients alone.** Use the raw launchers when code-graph help is wanted.

Hazards already found that any wiring must handle:
1. **Start-up time.** A first start builds the graph inside the MCP start-up window. Run `--prepare` first (a launcher or a hook), or the first session may time out.
2. **Codex's holder shell.** `raw-trail-mcp` ends in `exec bwrap --die-with-parent`; under Codex that is killed mid-session ("Transport closed") unless a non-exec `bash -c` holder sits in between. Copy `TRAIL_ARGV` from `raw-convmem-trail.sh`, which also `cd`s to the repo root (the fingerprint step needs it).
3. **Environment.** The raw launchers start the server with `env -i HOME PATH LANG RAW_TRAIL_REPO=<root>`; keep that.
4. **Steering is what makes models call Trail.** Without it, 0 of 10. Plain clients need the steering text as a rule/steering file or appended prompt; use `raw_trail_steering` output so the freshness sentence is correct.
5. **Rule collisions.** Plain mode also loads `AGENTS.md`, `.kiro/steering/convmem.md`, hooks and plugins; adding Trail text must not conflict with ConvMem's rules (read `AGENTS.md` before proposing wording).
6. **Approvals.** Claude needs `mcp__trail__trail_*` in `permissions.allow`; Codex needs `approval_mode="approve"` per tool; Kiro needs `--trust-tools` or allow-listed tools.

**Phase 2 proposal (2026-11-24, not applied; the full diffs are in the Phase 1 session's report).** All options rely on one new wrapper, `~/raw/bin/trail-mcp-here` (not created, untested): it takes `git rev-parse --show-toplevel` or `pwd -P` as the repo, then starts `raw-trail-mcp` under `env -i` with the repo pinned, inside a non-exec `bash -c` holder (the Codex "Transport closed" fix). My check of where option A's files would land in ConvMem: `.claude/settings.local.json` and `.codex/config.toml` are git-ignored; `.kiro/settings/mcp.json` and `.kiro/steering/trail.md` are **not** (they would show as untracked in a tracked `.kiro/` folder unless listed in `.git/info/exclude`). Open for Codex: whether a project `.codex/config.toml` is read for `developer_instructions` (steering). The session's recommendation: C (leave plain clients alone) plus the one-line selftest fix; if anything more, A for Codex only, where the evidence is strongest (21/21), after checking `developer_instructions`. **Ryan chose C on 2026-11-24:** plain clients stay as they are; use `raw-convmem-claude` or `raw-convmem-codex` when the code graph is wanted. Nothing was applied to `~/.claude.json`, `~/.codex/config.toml`, `~/.kiro/settings/mcp.json` or the ConvMem tree, and `trail-mcp-here` was not created.

**Done when:** Ryan has A/B/C in front of him with diffs and has chosen. If he picks A or B, apply it, then prove it exactly as in Phase 1 step 4 (structural evidence in a plain session), and say what you changed and where, with backups.

---

## 5. Open items found along the way (not decided, not applied)

1. **F3, more instruction-file names** `raw-trail-mcp` should exclude from snapshots: `CLAUDE.local.md`, `AGENTS.override.md`, `.mcp.json`, `GEMINI.md`, lowercase `agents.md`, `.github/copilot-instructions.md`, `.cursorrules`, `.windsurfrules`, `.clinerules`, `CONVENTIONS.md`. It matters more now that non-git snapshots include untracked files. (`.github/copilot-instructions.md` is tracked in ConvMem and is **not** currently excluded.)
2. **Stale text about `trail_check_freshness`.** `trail/steering/trail.md` and `trail/README.md` said it shows drift. It does not: the server runs over a read-only snapshot and compares it with itself. Its real output (checked 2026-11-23) is `graft check: NO GRAPH … Run trail build --deep first.`, then `graph check: OK — … in sync … tier 0% complete — 11326 of 11326 node(s) pending … Run trail build --deep`. **Fixed 2026-11-24 (Ryan said go):** `trail/steering/trail.md` (Kiro reads it live through its agent's `resources`) and `raw_trail_steering` in `raw-convmem-trail.sh` (Claude/Codex) now say the tool cannot show drift, that its "NO GRAPH", "in sync" and "Run `trail build --deep`" lines are not a problem report (ignore them, do not try to build), and to read changed files (Claude/Codex: or use `git diff`). The transform still matches the old wording. Tested without a model: both texts through the transform, `bash -n`, launchers start. Backup: `~/raw/.backup/2026-11-24-trail-freshness-sentence/`. The new text was used for real in Phase 1 (Kiro loaded it and still did not call Trail). **Docs fixed 2026-11-24 (Ryan said go; backup `~/raw/.backup/2026-11-24-stale-doc-lines/`):** `trail/README.md` line 14 and `~/raw/README.md` line 75 now describe the tool correctly, and `raw-convmem-kiro`'s comment and fallback message list the real reasons (refused folder such as `~` or `/`, too many files, nothing to index, build failure or timeout, plus how to see the reason) instead of "not a git folder". Tested: `bash -n`, and the message printed from `~` with no model call.
3. **READMEs** (`~/raw/README.md`, `~/raw/trail/README.md`) do not yet mention the "empty graph → convmem alone" behavior.
4. Kiro's non-git mode was verified only through `--prepare`, not a full Kiro session.
5. **Duplicate definitions break caller edges** (section 2, known limitation). It comes from how Trail resolves a name defined twice, not from the launchers. Options for Ryan: exclude copies such as `docs/chatgpt-pack/*.py` from the snapshot in git folders (`raw-trail-mcp` has no exclusion rule for git mode today, so this is a new rule), or leave it and rely on `trail_find_all` for exhaustive caller questions (what the steering says). Verified for `build_ledger_index` only: a copy of the tracked files without `docs/chatgpt-pack/` lists the callers in all modules. Not applied.

---

## 6. Gotchas that cost time before

- **Secrets.** `~/.claude.json`, `~/.codex/config.toml`, `~/.kiro/settings/mcp.json` and `~/.claude/settings.json` hold plaintext API keys (Tavily, TinyFish and others). Never `cat`, read or print them. To see which servers they list, run `python3 -I ~/tmp/codex-review/tools/plain-config-names.py` (names only). To propose a change, show the new entry, not the file. This handoff did not say so and the Phase 1 session printed the keys into its transcript; add the warning to any Phase 2 work.
- **Run probe scripts from your scratchpad, not the repo root.** A probe I ran from the ConvMem root wrote `convmem-live.json` into the repo; I removed it, check `git status` for strays.
- **Inherited environment.** Running a raw launcher from inside another Claude session passes `CLAUDE_CODE_SAFE_MODE=1` etc. down, which silently drops MCP servers. `raw-claude` now unsets the two known ones; for other runs use `env -u` on `CLAUDE*` / `ANTHROPIC*`, as `raw-selftest` does.
- **Output filters.** Don't `grep -v` on words like "sys"/"user" when reading refusal messages; the message contains "system".
- `raw-trail-mcp` is not on PATH; call `~/raw/bin/raw-trail-mcp`. From another folder set `RAW_TRAIL_REPO=<repo root>`; the script changes into that root itself (checked 2026-11-23: `--prepare` from a scratch folder returns the right version dir). A comment in `raw-convmem-trail.sh` still says it must run from the root; that is out of date and harmless.
- `trail_check_freshness` cannot detect edits made after launch and prints a confusing "NO GRAPH / run trail build --deep" (section 5 item 2); ignore it and use `git diff`.
- Trail results begin with a "tokens saved" line asking the model to report a total; ignore it (the steering says so).
- Do not start any client inside `~/tmp/kiro-tester/` (planted rule files) or in `$HOME` (the self-test's own `cd "$HOME" && … mcp list` checks make no model call and are fine).
- zsh aborts a whole command on an unmatched glob; use `bash -c` for `rm` with globs.
- Reference: Codex 0.171.0, Claude Code 2.1.331, Kiro CLI 3.5.0 at the time of writing; recheck versions if behavior differs.

---

## 7. Limits (Claude's recommendation; Ryan may change)

- **Allowed without asking:** read anything; edit files under `~/raw` (back up first into `~/raw/.backup/<date>-<topic>/`); run `raw-selftest` and the Phase 1 sessions (a bounded number of model calls: the selftest plus about three task runs); clean up your own scratch and test cache entries.
- **Ask Ryan first:** editing anything in the ConvMem tree; editing `~/.claude.json`, `~/.codex/config.toml`, `~/.kiro/settings/mcp.json` or `~/.claude/settings.json`; adding Trail to the shared `trail/steering/trail.md` (Kiro's live steering); the F3 exclusion list; any new test spend beyond the above.
- **Do not:** commit, push or open a PR without Ryan (`AGENTS.md` line 117: a PR is opened "only after Ryan explicitly asks"; `config/agent-protocol.md`: no edits to tracked files on `main`); `git add -A` in ConvMem; edit `LATEST.md` or `STATUS.md`; touch `lib/seal-trail.sh`; run the A/B evaluation.

---

## 8. First message of the new session

A plain session in `~/Projects/convmem` is told by `AGENTS.md` and `config/agent-protocol.md` to start with `convmem doctor` (alone, first), then `convmem brief --stdout-only`, `convmem unresolved`, then `git branch --show-current`; do that first (a raw launcher hides those rules, so a raw session must be told to). `docs/inter-model/LATEST.md` currently routes to the doctor-acknowledgment arc as priority 1; that is not your arc.

Then state `**Arc: none (ad-hoc)**`, read this file, then `~/raw/trail/README.md` and `~/raw/bin/raw-convmem-trail.sh`, then start Phase 1. Report back with the Phase 1 table, what failed, and the Phase 2 options for Ryan to choose from.

---

## Template mapping (`docs/inter-model/HANDOFF-TEMPLATE.md`)

- **Integration point:** none in ConvMem. The work is in `~/raw/bin/` (`raw-convmem-trail.sh`, `raw-trail-mcp`, the launchers) and `~/raw/trail/`.
- **Output contract:** the Phase 1 table and the Phase 2 options with diffs (section 3 "Done when", section 4 "Done when", section 8).
- **Test expectations:** structural proof per client (section 3 step 4) and one full `raw-selftest`.
- **Acceptance criteria:**
  - [ ] Phase 1 table complete for Claude, Codex and Kiro.
  - [ ] Full `raw-selftest` result reported as is.
  - [ ] Recall of the task-5 caller lists scored against the syntax-tree call sites (step 4), not `git grep`.
  - [ ] Phase 2 options A/B/C put to Ryan with diffs.
  - [ ] The step-1 snapshot (status with `--ignored`, unstaged and staged diff hashes, untracked-files hash, local `.codex/config.toml` hash) is unchanged: `status-after.txt` equals `status-before.txt`.
- **Branch convention:** no ConvMem branch is needed. If Ryan picks option A and wants it committed, start one with `convmem work start` (not on the doctor-ack branch).

---

## Evidence and references

- Measured on 2026-11-23 (this session): graph stats; `trail_trace_calls build_ledger_index` returned 7 callers, all inside the two `ledger.py` files, while `git grep` finds 12 call sites in five other modules (**incomplete**, section 2); `trail_find_all` = the same 60 hits as `git grep` on `*.py`; `trail_file_api incremental_jsonl.py` = 18.9 KB vs a 160 KB file; `trail_find_code` on a vague question returned 3 relevant hits of 5.
- Review of an earlier version of this file by Kiro (read-only; 16 findings, fixes are in this version): `~/tmp/handoff-review/REPORT.md`. One of its findings was wrong: `AGENTS.md` line 117 does contain the PR rule. Its recall finding led to the known limitation in section 2.
- Partial adversarial review by Codex (a plain Codex session without Trail tools; report pasted by Ryan in chat, not saved as a file; scratch in `~/tmp/codex-review/`). Five findings, all confirmed and fixed in this version: step 1 and step 6 used different status commands; status lines alone cannot show content changes; the review brief's grep-based caller scoring over-counted mentions (fixed in the brief; this file's step 4 had the same flaw until run 2, below); `raw-trail-mcp` no longer needs to run from the repo root; the duplicate-name limitation had been stated as a rule from one name (now backed by the survey in section 2).
- Adversarial review by Codex, run 2 (Trail tools connected: 41 `trail_*` calls, no convmem calls; its command log shows no reads of the credential files; report `~/tmp/codex-review/REPORT-A2.md`, event log `rollout-A2.jsonl`). I checked each finding. Confirmed and fixed in this version: step 6 overwrote the step-1 baseline; step 4 scored recall against `git grep` (36 lines vs 21 calls); the step-1 hashes covered neither staged nor untracked content; option B's "every folder" was too broad; the `ask` restriction was a prompt line, not a gate. Rejected: the `_has_symlink_component` counterexample (a misreading, section 2). Accepted and refined: the `_proc_start_time` exception, which changed the rule in section 2 from "defined twice" to "listed twice by Trail". Its survey counted fewer importing files than I do (it missed imports inside functions, e.g. in `propose_decision.py`; 41 vs 46 files), so section 2 uses my re-score. Not met: the claim ledger was meant to be one row per claim; it gave 16 summary rows for "60 claims, 38 verified", so those counts are unaudited. It also ran `--help` on all three convmem launchers, not just Kiro's as reported (no state changed).
- Raw-mode Trail work: backups listed above; Kiro's independent test of the Claude/Codex work: `~/tmp/kiro-tester/REPORT.md`.
- Evaluation: `~/raw/eval/kit/REPORT-NOTES.md`, `~/raw/eval/kit/tasks/`, `~/raw/eval/evidence/convmem-trail-smoke.txt`.
