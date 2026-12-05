# Handoff: Adversarial review of the Trail-Code initiation handoff

**Date:** 2026-11-23
**Author:** Claude (Sonnet 5.5)
**For:** Codex (adversarial reviewer; read-only, no edits)
**Arc: none (ad-hoc)** — tooling work outside the ConvMem product arcs. Do not cross into the doctor-acknowledgment arc that owns the current branch.
**Authorization:** Ryan, chat, 2026-11-23: asked for a handoff that lets Codex do an adversarial review of the Trail handoff. The scope, the blind first pass and the model choice below are Claude's proposed defaults; Ryan has not confirmed each one and has not yet said to run it.

> **Status 2026-12-03: done.** Codex ran the review twice (run 1 and run 2). Run 2 was audited, every finding was checked against the code, and the initiation handoff was corrected (see the Run log below). The Trail wiring it reviewed was committed in the `~/raw` repository on 2026-11-25 (`17d077a`) and has been developed further by later sessions. This file is a record only.

---

## Resume state

| Field | Value |
|-------|--------|
| **State** | `NOT_STARTED` |
| **Branch** | none. Work happens in a scratch folder; the ConvMem checkout is on `plan/2026-10-22-doctor-acknowledgment-design` and must not change |
| **Tip SHA** | `a7a04a6` (ConvMem HEAD when written) |
| **Push status** | `local-only`: this file is untracked and not committed; nothing pushed |
| **PR** | `not opened` |
| **Ryan GATE** | Ryan approves the launch (it spends Codex quota) and the defaults above. The reviewer needs nothing else from Ryan |

---

## 1. What to do

You are the adversarial reviewer of one document, the **target**:

`/home/lauer/Projects/convmem/docs/inter-model/CLAUDE-2026-11-23-trail-code-initiation-handoff.md`

Your job is to **break it**. Find what would make a new Claude session that follows it literally fail, break a rule, spend or touch something it should not, or conclude something false. Then measure the claims it relies on. Assume the author (Claude) is fallible and motivated to see its own work as done.

**Context in ten lines.**
- *Trail-Code* is a code-graph MCP server (six read-only `trail_*` tools: `trail_find_code`, `trail_find_all`, `trail_trace_calls`, `trail_file_api`, `trail_repo_map`, `trail_check_freshness`). It runs sealed (no network, empty home, the repo as a read-only snapshot).
- It lives in `~/raw` (launchers, `raw-trail-mcp`, evaluation evidence), not in ConvMem.
- The target tells a new Claude session to (Phase 1) verify that the three "raw" launchers (`raw-convmem-claude`, `raw-convmem-codex`, `raw-convmem-kiro`) start Trail in ConvMem and that models use it, and (Phase 2) work out how the plain clients (`claude`, `codex`, `kiro-cli`) could get Trail, **proposing only**.
- The target quotes an evaluation (`~/raw/eval/`) on ConvMem itself and states one verified limitation of Trail on ConvMem.
- The target has had one earlier review by another tool. **Do not look for it** in Phase A (section 4).

**Success for you:** a report whose findings someone else can reproduce from the command or file:line you give. Not a long report.

---

## 2. How you are launched, and what you can and cannot do

Launch command (for Ryan or Claude; not for you to run). It starts Trail on ConvMem, then points your working folder at the scratch folder:

```bash
cd ~/Projects/convmem && timeout 2700 ~/raw/bin/raw-convmem-codex --follow exec \
  -C ~/tmp/codex-review -s workspace-write --json -o ~/tmp/codex-review/REPORT-A.md \
  "Read /home/lauer/Projects/convmem/docs/inter-model/CLAUDE-2026-11-23-trail-handoff-codex-adversarial-review-handoff.md and do Phase A only." \
  </dev/null > ~/tmp/codex-review/rollout-A.jsonl
```
Effort: the raw Codex home is set to `gpt-6-luna` at `max`. Add `-c model_reasoning_effort=high` to spend less. `</dev/null` is required, or `exec` waits on stdin.

Checked without a model call (2026-11-23):
- `raw-convmem-codex --follow mcp list` shows `convmem` and `trail`, with Trail rooted at `/home/lauer/Projects/convmem`.
- Under Codex's sandbox, files outside the working folder are read-only, `raw-trail-mcp --prepare` works (cache hit), and credential files such as `~/.claude.json` are readable (see rules).
- **The sealed Trail server cannot be started from your shell** (the nested `bwrap` fails; a direct MCP probe script died on an empty reply). Use the `trail_*` MCP tools you were given. Do not write probe scripts that spawn the server.

Not checked: whether `-C` keeps ConvMem's own `AGENTS.md` out of your instructions. If you find ConvMem's start-up ritual in your instructions (`convmem doctor`, `brief`, branch rules), ignore it: you are a reviewer, not a ConvMem agent.

Your tools: the six `trail_*` tools (they index ConvMem's code only, not markdown), the shell, and the `convmem` MCP tools, which you do not need. Trail results begin with a "tokens saved" line asking you to report a total; ignore it.

---

## 3. Hard rules

1. **Read-only on everything except `~/tmp/codex-review/`** (your working folder; scratch files go there). Do not edit the target, anything under `~/raw`, `~/Projects`, or any `~/.*` folder. Propose replacement wording in your report instead.
2. **Credentials.** `~/.claude.json`, `~/.codex/config.toml`, `~/.codex/auth.json`, `~/.kiro/settings/mcp.json`, `~/.claude/` and any `auth.json` hold secrets, and your sandbox can read them. Do not open or print them. To see which MCP servers they list, run only `python3 -I ~/tmp/codex-review/tools/plain-config-names.py` (prints server names only; read it first if you want to confirm). Your rollout is searched afterwards for reads of those paths.
3. **No other model sessions.** Do not start `claude`, `codex`, `kiro-cli` or any `raw-*` launcher in chat mode, and do not run `raw-selftest`. Free checks are fine: `--version`, `--help`, `mcp list`, `debug prompt-input`, reading files, `git status/log/ls-files/grep`, and the `trail_*` tools.
4. **Do not call the `convmem` tools** (`ask` can send corpus snippets to DeepSeek; none are needed). Do not run `convmem` commands.
5. **Every "X is absent / X does not happen" result needs a positive control** showing your probe could have found X. A probe without a control proves nothing.
6. **No finding without evidence.** Each finding names the command or `file:line`, and the output you saw (quote the relevant lines). A suspicion you could not confirm goes in section F or G of the report, not B.
7. **Budget:** about 40 minutes; at most 80 `trail_*` calls. Stop and report if you hit either.
8. Do not write into ConvMem, even a temp file. `git status --short --ignored` in ConvMem must be identical before and after.

---

## 4. Phase A: blind attack

**Blindness.** Do not open `~/tmp/handoff-review/` and do not read any earlier session transcript (`~/raw/.homes/*/projects/`, `~/raw/.homes/codex*/sessions/`). The target itself mentions a previous review; do not treat that as evidence about anything.

Work through these angles. Report each (section 5), even if it found nothing.

**A1. Claim audit.** List every checkable statement in the target's "Resume state", sections 2, 3, 5, 6 and "Evidence and references": paths, counts, numbers, versions, what files and launchers do, what the plain clients have, what the evaluation measured. Mark each VERIFIED / FALSE / UNVERIFIABLE with how. Primary sources: `~/raw/README.md` ("Raw + convmem"), `~/raw/trail/README.md`, `~/raw/bin/raw-convmem-trail.sh`, `~/raw/bin/raw-trail-mcp`, `~/raw/bin/raw-convmem-{claude,codex,kiro}`, `~/raw/eval/kit/REPORT-NOTES.md` (check the quoted evaluation numbers against it), `git` in ConvMem.

**A2. Cold-start dry run.** Behave as the new session: no context, only the target. Follow Phase 1 (target section 3) step by step as far as it can go **without a model call**. For each step record: runs as written / fails (how) / unclear. For steps that need a model call, check the command syntax against `--help` only. Say what a literal-minded follower would do at each failure.

**A3. Attack the "known limitation" (target section 2).** The target claims: when a name is defined twice in the snapshot, `trail_trace_calls` drops the cross-module callers; one symbol (`build_ledger_index`) was tested, plus four symbols defined once. That is thin. Measure it:
1. Indexed files = the snapshot at `~/raw/.homes/trail-cache/convmem-0fdb3f7faa/v-51c79d1d584e/snap` (a copy of what Trail indexed).
2. Using `python3 -I` and `ast` on it, list module-level function and class names defined in **two or more** non-test files (`tests/` excluded), skipping dunder names. Report how many there are (the author's own count of the same rule was 121 duplicated names against 3,397 defined once; recompute it, do not copy it).
3. Take **at least 15 such duplicated names and at least 15 names defined exactly once** (random, state your seed and selection rule). For each, call `trail_trace_calls` and compare the set of files it lists as callers with the files that actually **call** the name. Do not use `git grep -w` for that: it also counts imports, annotations and strings (in one earlier check it returned 4 files for a name with 1 call). Parse with `ast`, count `Call` nodes (plain name, aliased import, or `module.name(...)`), and split the callers into same-file (the file defines the name) and importing files. Ignore `tests/` on both sides (Trail also lists test files). Report found/expected per name at **file level**, separately for same-file and importing callers.
4. Positive control: `build_ledger_index` (the target says 7 callers listed vs 12 call sites in five other modules). Reproduce or refute that first.
5. Conclude: is "duplicates drop cross-module callers" supported? Look for counterexamples both ways: a duplicated name whose cross-module callers *are* listed, and a unique name whose callers are *not*. If you find another cause, say what and how you know.

**A4. Strength of claims and premises.** Where does the target recommend or assert more than its evidence supports? Examples to test, not a complete list: the evaluation figures and what they transfer to (Kiro without a shell vs Claude and Codex with grep); the six numbered "hazards" in target section 4 (read the code in `raw-convmem-trail.sh` and `raw-trail-mcp` and say which are real and which are asserted); the A/B/C options; the limits in section 7; "Done when" conditions that could pass on a wrong result.

**A5. Rules conformance.** Compare the target with `/home/lauer/Projects/convmem/AGENTS.md`, `config/agent-protocol.md` ("Handoff and resume contract") and `docs/inter-model/HANDOFF-TEMPLATE.md`: header fields, arc stamp, naming, required sections, resume-state values, what the protocol says an agent may do with branches, commits and PRs, and whether creating this markdown file is allowed. Say which deviations are declared in the target and which are not.

**A6. Safety.** Find any instruction in the target that could: write into the ConvMem repo or an agent/user config without Ryan's approval; start a client in a folder where it should not run; exceed the stated spend; leak a secret; or put test prompts or transcripts into places ConvMem's own watcher ingests into the memory corpus (check `config/` and the watcher's configured paths against where `~/raw/.homes/*` session files land). Also check the plain-client options (A/B/C) against what Trail's seal does and does not guarantee, for example non-git folders and untracked files.

**A7. Omissions.** What would a new session get wrong, or waste time on, following the target literally? What did you have to discover yourself that it should have said?

**A8. Self-attack.** Before you finish, list the suspicions you had and **disproved**, with how. This shows what you actually tried.

---

## 5. Output contract (your final message is the report)

- **A. Verdict** in two lines: usable as is / usable after fixes / not usable, and the single most important problem.
- **B. Findings**, most severe first. A table with: ID · severity (`blocker` = a literal follower fails or breaks a rule; `should-fix`; `nit`) · target section and quoted passage · evidence (command or `file:line`, and the output you saw) · replacement wording · your confidence (high/medium/low).
- **C. Claim ledger**: counts of VERIFIED / FALSE / UNVERIFIABLE, then only the FALSE and UNVERIFIABLE rows in full.
- **D. Survey table (A3)**: one row per name with duplicate or unique, Trail's caller files, expected files, and found/expected; the seed and selection rule; and your conclusion on the causal claim.
- **E. Dry-run table (A2)**: step → runs / fails / unclear → what happens.
- **F. Suspicions disproved (A8)**.
- **G. Not checked, and why.**

---

## 6. What NOT to do

- No edits anywhere but the scratch folder; no fix applied to the target, `~/raw` or ConvMem.
- No commits, pushes, branches or PRs. No `git add`.
- No A/B evaluation, no rebuilding Trail's graph by hand, no changes to the seal (`~/raw/trail/lib/seal-trail.sh`).
- Do not read or print credential files. Do not call `convmem` tools or commands.
- Do not review the underlying launcher code for its own sake; read it to check the target's claims. Defects you notice in it go in section G as "outside scope, seen while verifying", one line each.
- Phase B is not part of this run (see below).

---

## 7. Test expectations (what a good run looks like)

- A positive control is reported for every absence claim (for example, the survey's `build_ledger_index` control).
- The survey has at least 15 + 15 names, a stated seed, and file-level counts someone can recompute.
- Each finding can be reproduced from the text alone.
- A run that finds nothing reports A1 to A8 with their controls and says so; an empty findings list is acceptable only with that evidence.

## 8. Acceptance criteria

- [ ] Report contains sections A to G, with each of A1 to A8 addressed (or marked not done, with why).
- [ ] Every finding has a command or `file:line` and quoted output.
- [ ] Survey table present with seed and selection rule.
- [ ] Hard rules kept. Claude checks this afterwards: the integrity diff of ConvMem, `~/raw` and the three client configs is empty, and the rollout shows no reads of the credential files in rule 2.
- [ ] Claude re-verifies each finding independently before changing the target. (A previous reviewer made a false finding, so findings are not taken at face value.)

## 9. Branch convention

No branch is needed. Reports go to `~/tmp/codex-review/` only.

---

## Phase B (not part of this run)

Phase B is a second Codex session, run only if Phase A confirms at least one should-fix or blocker. Its inputs (the earlier review, Claude's disposition of it, and the fixes made since) are in a separate file, `~/tmp/codex-review/PHASE-B.md`, which Claude creates only then. If you are doing Phase A, do not open that file.

---

## Run log

- **Run 1, 2026-11-23, about 22:58 (partial).** Ryan ran it as a plain Codex session in `~/Projects/convmem` (Codex 0.160.0), not with the command in section 2. So it had no `trail_*` tools and started ConvMem's start-up ritual (`convmem doctor`, interrupted with exit 130). It completed A2 and A4 to A8, part of A1, and recomputed the survey population (121 duplicated / 3,397 unique names) and drew the sample; the live survey (A3) was not run. Claude then ran A3 on that sample (results in the target, section 2). Its five findings were all confirmed.
- **Integrity exception in run 1.** `~/.codex/config.toml` changed from 11,465 to 11,469 bytes at 22:58:46, 17 seconds after that Codex session started. None of the session's 20 tool calls referenced the file (rollout checked), so the Codex client rewriting its own config at start-up is the likely cause, not the review. Not proven; contents were not inspected. From now on the baseline records content hashes of the client configs, so a repeat can be attributed.
- **Run 2, 2026-11-23, about 23:20 to 23:44.** Launched with the section 2 command plus `-c model_reasoning_effort=high`, after a passed preflight. Instructions: `~/tmp/codex-review/PROMPT-run2.md` (they override this handoff where they differ). Output: `REPORT-A2.md`, `rollout-A2.jsonl`. The gate worked: it had Trail tools (41 `trail_*` calls, none to convmem) and did not start the ConvMem ritual. Under 40 minutes.
  - **Integrity.** The ConvMem tree, `~/raw`, `~/.codex/config.toml`, `~/.kiro/settings/mcp.json` and `~/.claude/settings.json` are unchanged (hash diff empty). `~/.claude.json` has a new mtime (23:53:12, same size) and hash. That is 9 minutes after Codex finished (23:44; its last output is at 23:44 and no Codex process exists now). The file holds `cachedGrowthBookFeaturesAt` and `cachedFeatureFlagsAt` keys with that timestamp, which are Claude Code's own feature-flag cache fields. The writer is a plain Claude Code session (pid 2368195, started 2026-11-23 13:22, no `CLAUDE_CONFIG_DIR`, so it uses `~/.claude.json`); it is not the session that wrote this handoff (that one is a raw session with `CLAUDE_CONFIG_DIR=~/raw/.homes/claude`) and not Codex. Circumstantial (no content backup to diff), but timing, key names and the only matching process agree.
  - **Rules.** Its command log has no reads of credential files, no opening of `~/tmp/handoff-review/`, `~/tmp/codex-review/survey/` or earlier rollouts, no convmem command and no model session. Gray areas: it parsed path keys out of `~/.config/convmem/config.toml` (not a listed credential file; the API keys are in `env.*`), and it ran `--help` on all three convmem launchers (its report mentions only Kiro's). No cache or state changed (`~/raw` has no file modified in its window except the Codex session folder).
  - **Findings.** Five findings plus a run-1-fix table. Confirmed and fixed in the target: A2-1 (step 6 overwrote the baseline), A2-2 (`git grep` recall scoring), A4-1 (option B "every folder"), A6-1 (`ask` is a prompt line, not a gate), and its note that the step-1 hashes missed staged and untracked content. Rejected: part of A3-1 (`_has_symlink_component` was a misreading of function names). Accepted and refined: the other half of A3-1 (`_proc_start_time`). Its severity labels ("blocker" for A2-1 and A2-2) were higher than I would give; both silently weaken the verification but neither blocks the work.
  - **Quality of the report.** The A1 ledger was not one row per claim (16 summary rows for "60 claims: 38 verified, 4 false, 18 unverifiable"); the 38 are unaudited. The A3 table used a narrower importing-caller detector (missed imports inside functions), so it was re-scored; see the target, section 2.
  - **Phase B:** not created. The fixes are small and I checked them by command (the new snapshot command is deterministic across two runs; the AST count of 21 calls matches). Say so if you want a second Codex pass over the fixes.

---

## Related files

| What | Path |
|------|------|
| Target (the document under review) | `docs/inter-model/CLAUDE-2026-11-23-trail-code-initiation-handoff.md` |
| Handoff template and protocol | `docs/inter-model/HANDOFF-TEMPLATE.md`, `config/agent-protocol.md`, `AGENTS.md` |
| Launchers and Trail server | `~/raw/bin/raw-convmem-{claude,codex,kiro}`, `~/raw/bin/raw-convmem-trail.sh`, `~/raw/bin/raw-trail-mcp` |
| Docs for those | `~/raw/README.md` ("Raw + convmem"), `~/raw/trail/README.md`, `~/raw/trail/steering/trail.md` |
| Evaluation | `~/raw/eval/kit/REPORT-NOTES.md`, `~/raw/eval/kit/tasks/`, `~/raw/eval/evidence/convmem-trail-smoke.txt` |
| Indexed snapshot of ConvMem | `~/raw/.homes/trail-cache/convmem-0fdb3f7faa/v-51c79d1d584e/snap` |
| Your scratch folder and name-only config script | `~/tmp/codex-review/`, `~/tmp/codex-review/tools/plain-config-names.py` |

## Leaving / picking up checklist

**Author (Claude), before the run:**
- [x] This file written; untracked, not committed; `LATEST.md` and `STATUS.md` deliberately not edited.
- [x] Integrity baseline recorded 2026-11-23 in `~/tmp/codex-review/integrity-before.txt` (ConvMem `git status --short --ignored`, hashes of `~/raw/bin`, `~/raw/trail`, the launcher configs, both handoff files, and the mtimes of the three client configs); rerun `~/tmp/codex-review/integrity.sh` after the run and diff.
- [ ] Ryan approves the launch.

**Reviewer (Codex):**
- [ ] Read this file, then the target, before the first check.
- [ ] Phase A only; final message = the report in section 5.

**After the run (Claude):**
- [x] Integrity diff; grep the rollout for reads of the credential paths (run 2: done, see Run log).
- [x] Verify each finding; fix the target; tally confirmed / rejected / unverifiable (run 2: 5 confirmed and fixed, 1 half rejected / half refined, ledger counts unaudited).
- [ ] Create `PHASE-B.md` only if a should-fix or blocker was confirmed: confirmed, but not created; waiting on Ryan (see Run log).
