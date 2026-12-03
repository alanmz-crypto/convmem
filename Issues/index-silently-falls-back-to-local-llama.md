# Issue: indexing without `DEEPSEEK_API_KEY` silently uses local `llama3.1:8b` and writes low-quality knowledge units

**Status:** Open. Mitigated by operator practice only; the code is unchanged.
**Severity:** Medium. Indexing still succeeds, so nobody notices. The units are
worse than DeepSeek's, and search ranks them high because they claim full
confidence.
**Discovered:** 2026-11-23, Claude (Opus 5.5), during the indexing catch-up
(Arc Codex). Ryan spotted it first: his GPU was busy and his DeepSeek
dashboard showed no usage.
**Arc:** Codex (#286)

## What happened

1. A catch-up of 248 never-indexed transcripts ran under `systemd-run --user`.
   That unit does not inherit the shell environment, so it had no
   `DEEPSEEK_API_KEY`.
2. `convmem index --file` did not fail. For 41 sessions (130 units), every
   summarize and distill call went to Ollama `llama3.1:8b`.
3. The only trace is inside each unit's
   `provenance_envelope.selection_parameters`:
   `"provider": "ollama", "resolved_model": "llama3.1:8b", "fallback": true`.
4. The unit's top-level `author_model` metadata still says
   `deepseek-v4-flash`, which is the *requested* model. So filtering Chroma on
   `author_model` cannot find these units.

## Quality comparison (same Cursor session, `50ec9ce0-…`)

| | llama3.1:8b | deepseek-v4-flash |
|---|---|---|
| Units | 3, two near-duplicates ("update the hash…", "pin the hash…") | 3 distinct: a rule, a decision, a workaround |
| Specificity | Vague; refers to "supersession #286" with no context | Names the test file and the condition |
| Confidence | 1.0 on every unit | 0.7–0.9 |

## What was done

- The job was stopped and restarted with
  `-p EnvironmentFile=/home/lauer/.config/convmem/env.systemd`.
- The 41 sessions were re-indexed with `index --file --force --supersede`.
- As of 2026-11-24, all 138 llama-written units in Chroma `knowledge_units`
  have `superseded=True`: the 130 from this run plus 8 older ones from
  2026-09-28 and 2026-10-05.
- `knowledge_units.jsonl` (the export) still shows them with
  `superseded: null`. Search reads Chroma, so this is cosmetic, but the export
  is not a reliable mirror.

## Proposed fixes (need a lane and Ryan's grant)

1. **Fail loudly.** When the configured summarize or distill model is a
   DeepSeek or OpenAI model and its key is missing, `index` should refuse, or
   at least print a warning that cannot be missed. Do not degrade silently to
   Ollama. OpenAI models already fail closed (`ModelFallbackError`); DeepSeek
   should match.
2. **Record the real model.** Set `author_model` to the resolved model, or add
   a top-level `fallback` metadata field, so fallback units can be found with
   a simple Chroma filter.
3. **Make doctor check it.** Count units with `fallback: true` written in the
   last N days.
4. **Fix the export.** Keep `superseded` in sync with Chroma.

## Operator rule until fixed

Start any background index job with
`systemd-run --user -p EnvironmentFile=/home/lauer/.config/convmem/env.systemd …`,
abort if `DEEPSEEK_API_KEY` is unset, and check the newest units for
`"fallback": true` after the first file.

<!-- ref: ./openai-key-missing-outside-watcher.md — same root: keys only in the watcher env -->
