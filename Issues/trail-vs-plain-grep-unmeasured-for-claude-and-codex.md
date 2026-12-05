# Issue: nobody has measured Trail-Code against plain grep for Claude or Codex

**Status:** Open (a measurement gap, not a defect).
**Severity:** Low. Trail is on by default in git folders, so the question is whether it earns that.
**Discovered:** 2026-11-24, Claude (Sonnet 5.5)
**Arc:** none (ad-hoc); `~/raw/trail` tooling
**Files:** `~/raw/trail/`, `~/raw/bin/raw-convmem-trail.sh`, `~/raw/eval/` (the earlier Kiro evaluation)

## What is known

- Kiro with Sonnet 5.5 (ConvMem commit `4b4796b`): steered Trail cost 34% less (P<0.001) at recall parity. It used Trail 0 times in 10 unprompted runs.
- Phase 1 impact analysis (21 non-test call sites), one run each, Trail on: Codex 21 of 21 with 54 Trail calls; Claude 19 of 21 by the session's scorer and 16 by a strict scorer, with 19 Trail calls and 40 Reads; Kiro 14 of 21 with 0 Trail calls (it used its own `grep_search`). No run without Trail, so these say nothing about whether Trail helped.
- Chroma embed-identity session (Claude, Trail on, one run): Trail and `git grep` agreed on every exhaustive search and Trail was faster on caller trees. Trail could not see line-number inventories, content hashes or the R2B digest, which cost the most time.
- Known limit (in the `~/raw` README): for names Trail itself lists as defined two or more times, `trail_trace_calls` drops importing callers; use `trail_find_all` there.

## What would settle it

A paired run, same tasks and same scoring (against AST call sites, not `git grep`), with Trail on and off, for Claude and for Codex: recall, number of tool calls, tokens and cost. At least the Phase 1 task plus one task that needs reading, not locating (for example `Issues/incremental-commit-holds-global-write-lock.md`, where most of the work is reading phase timings).

**Resolved when:** numbers for Claude and Codex are on file next to the Kiro ones, and the steering text or the default is changed or kept on that basis.
