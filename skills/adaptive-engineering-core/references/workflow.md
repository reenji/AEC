# AEC workflow (STANDARD and DEEP)

`<skill>` = the skill directory and `<data>` = the plugin data directory, both
printed in the "Paths" line of SKILL.md. Run scripts with `python3 -I`.

## Step 1 - Analyze
1. Acceptance criteria as observable facts ("done when X is shown by Y").
2. Inspect before editing: `git status --short`, `CLAUDE.md`/`AGENTS.md`,
   manifests and lockfiles, test/CI config, the relevant source. Stack, package
   manager and test commands come from files, never from memory or the request.
3. Note pre-existing changes and failing tests; never overwrite or discard them.
4. List required capabilities as short keywords (`supabase-auth`, `webhook-signature`,
   `integration-tests`). They drive memory lookup, discovery and selection.

## Step 2 - Memory, then discovery (stop at the first level that covers the capabilities)
| Level | Action | When |
|---|---|---|
| M | `python3 -I <skill>/scripts/memory.py get --data-dir "<data>"` - stored test/lint commands and recent selections for this repo | always (STANDARD/DEEP) |
| 0 | the skill/agent/MCP listings already in context | always |
| 1 | one call with all capability keywords: `python3 -I <skill>/scripts/discover_skills.py --brief --query "<k1 k2 k3>" --top 12` | Level 0 leaves a capability uncertain, or you need paths/risk flags |
| 2 | read finalists' `SKILL.md`; DEEP with 3+ finalists -> `aec:skill-scout` agent reads them and returns one line each | before relying on a finalist |
| 3 | one catalog call for the most central **uncovered** capability: `SearchPlugins` (load with ToolSearch if deferred); no catalog tool -> one `WebSearch` for maintained skill repositories/marketplaces | DEEP, and the gap is central to the task; or the user asks for external/new skills (any profile) |
| 4 | official docs on the web for the exact version | DEEP, gap remains, web tools exist; or the user asks for external/new skills |

- Memory reuse: if `get` prints `fingerprint: same` and a selection whose
  capabilities match this task, reuse those skills and skip Levels 1-3. Say
  "reused from project memory". `fingerprint: changed` -> installed skills
  changed; discover again.
- The discovery script drops other-ecosystem skills from `--query` results
  (`excluded`); add `--include-mismatched` only for cross-ecosystem tasks.
  `coverage` lists sources it could not read: report them as *not verified*.
  A risk flag is a line to read before trusting a skill; `[cautionary]` lines
  look like "never do X" examples. Trust review: `discovery-and-trust.md`.
- Catalog and web finds go under "Recommended, not installed". Never install.
- Types stay distinct: skill (Skill tool), subagent (Agent tool, only if listed),
  MCP tool, plugin, script, doc. A skill describing a CLI does not prove the CLI exists.

## Step 3 - Select and compose
1. Gates first: unsafe content, missing tools/permissions, conflict with
   higher-priority instructions, no relevance -> reject.
2. Rate survivors 0-5 per factor (`selection-matrix.md`); unknown lowers
   confidence and never earns points. 3+ candidates: `python3 -I <skill>/scripts/rank_skills.py <ratings.json>`.
3. Size: STANDARD 1-3, DEEP 3-6, each covering a distinct required capability.
   One workflow/process skill at most (AEC leads when invoked).
4. For each pick: responsibility, step where it applies, how its part is checked.
   Invoke with the Skill tool when that step comes. Uncovered capability ->
   native expertise + official docs, stated as such.

## Step 4 - Plan (DEEP required, STANDARD a short checklist)
Criteria - files - capabilities - pre-conditions - R-level per operation and a
checkpoint before R2+ - tests - stop conditions. Delegate only independent,
bounded, checkable work (`agent-patterns.md`); one owner integrates edits.

## Step 5 - Execute, validate, recover (`execution-protocol.md` for details)
- Smallest coherent change; project conventions; no new dependency without need.
- Validate cheap -> expensive: diff, lint/static, types/build, targeted tests,
  integration/e2e, security/perf when relevant.
- Dependencies not installed and installing needs approval: run only the checks
  that work without them, mark the rest *not verified*, and say which command
  the user should run. Do not build substitute harnesses, stubs or shims.
- Failure: exact error -> hypothesis -> smallest experiment -> fix the cause.
  Two attempts per hypothesis, then re-plan or BLOCKED. Never weaken tests,
  `--no-verify`, `--force`, or disable checks.

## Step 6 - Gate, record, report
- Gate: PASS / PARTIAL / FAIL / BLOCKED. Tag claims *verified* (ran it),
  *inspected*, *inferred*, *not verified*.
- Record only when the gate is PASS and you used skills other than AEC, or a
  command was verified (skip on FAST; never list AEC itself in `--skills`):
  `python3 -I <skill>/scripts/memory.py record --data-dir "<data>" --caps "<k1,k2>" --skills "<s1,s2>" --profile <P> --gate <G> [--command test="<cmd that passed>"]`.
  Only capability keywords, skill names and verified commands - never task text,
  paths outside the repo, or secrets.
- Report, scaled to the task: status and outcome; capabilities used and what
  each contributed; files changed; commands and observed results, skipped
  checks and why; risks, actions awaiting authorization, recommended skills.
