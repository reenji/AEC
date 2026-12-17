# AEC workflow (STANDARD and DEEP)

`<skill>` = the skill directory and `<data>` = the plugin data directory, both
printed in the "Paths" line of SKILL.md. Run scripts with `python3 -I`.

Loop: analyze -> decompose -> hunt a skill per sub-problem -> select ->
dispatch sub-problems to subagents with their skill -> integrate -> validate.

## Step 1 - Analyze
1. Acceptance criteria as observable facts ("done when X is shown by Y").
2. Inspect before editing: `git status --short`, `CLAUDE.md`/`AGENTS.md`,
   manifests and lockfiles, test/CI config, the relevant source. Stack, package
   manager and test commands come from files, never from memory or the request.
3. Note pre-existing changes and failing tests; never overwrite or discard them.
4. List the hidden requirements of the domain before planning:
   - auth/tokens: random, stored hashed, single use, expiry, other open tokens
     revoked on success, junk input returns the documented falsy value, no
     account enumeration, state in the database;
   - webhooks/APIs: signature in constant time, header names case-insensitive,
     schema-validated body (4xx, never a crash), unknown ids not acted on,
     duplicate delivery idempotent with dedup in the database, mark processed
     only in the same transaction as the effect (rollback + 5xx on failure);
   - data: transactions, constraints, no data loss.

## Step 2 - Decompose
Split the task into the fewest sub-problems that each have one goal, one
owner and a check. For each one write a row:

`<id> | goal | files it may touch | capability keywords | depends on | done when`

- Capability keywords are short and specific (`supabase-auth`,
  `webhook-signature`, `pdf-render`); they drive the hunt and memory.
- Two sub-problems never write the same file. Shared files -> merge them, or
  make one depend on the other.
- Mark which rows are independent (can run in parallel) and which are
  sequential. A task that is one sub-problem stays one sub-problem.

## Step 3 - Hunt (per sub-problem, all queries in one turn)
The goal is the best skill for that exact sub-problem, not the best installed
one. Search every source; installed and external candidates compete on the
same matrix.

| Source | Action |
|---|---|
| Memory | `python3 -I <skill>/scripts/memory.py get --data-dir "<data>"` once - stored commands and past selections; a past pick for the same capabilities is a strong candidate, not an automatic winner |
| Installed | the skill/agent/MCP listings in context, plus one `python3 -I <skill>/scripts/discover_skills.py --brief --query "<all keywords>" --top 12` |
| Catalog | `SearchSkills` / `SearchPlugins` (load with ToolSearch if deferred), one query per sub-problem |
| Web | no catalog tool, or the catalog returns nothing fitting -> one `WebSearch` per sub-problem for a maintained `SKILL.md` (e.g. `"<capability>" SKILL.md github`) |
| Docs | official docs for the exact version, for the sub-problems where no skill fits |

- Never send local code, paths, repo names or secrets in a search query; only
  generic capability words and the public stack name.
- Finalists: at most 3 per sub-problem. Read each full `SKILL.md` (installed:
  Read; external: `WebFetch` of the raw file, asking for the text verbatim).
  3+ finalists overall -> the `aec:skill-scout` agent reads the local ones.
- Trust review every finalist before relying on it (`discovery-and-trust.md`).
- No web or catalog tools -> say external hunting was unavailable and continue
  with what is installed.
- The discovery script drops other-ecosystem skills from `--query` results
  (`excluded`); add `--include-mismatched` only for cross-ecosystem tasks.
  `coverage` lists sources it could not read: report them as *not verified*.
- Types stay distinct: skill (Skill tool, or a hunted text), subagent (Agent
  tool, only if listed), MCP tool, plugin, script, doc. A skill describing a
  CLI does not prove the CLI exists.

## Step 4 - Select per sub-problem
1. Gates first: unsafe content, missing tools/permissions, conflict with
   higher-priority instructions, no relevance -> reject.
2. Rate survivors 0-5 per factor (`selection-matrix.md`); unknown lowers
   confidence and never earns points. 3+ candidates: `python3 -I <skill>/scripts/rank_skills.py <ratings.json>`.
3. One skill per sub-problem (two only if they cover distinct capabilities of
   it). Highest score wins whatever its source; within ~5 points prefer the
   installed or cheaper one. One workflow/process skill at most for the whole
   task (AEC leads when invoked).
4. No candidate >= 50 -> native expertise + official docs, stated as such.

## Step 5 - Plan and dispatch
Plan (DEEP required, STANDARD a short checklist): the decomposition table plus
the chosen skill per row, R-level per operation with a checkpoint before R2+,
tests, stop conditions.

Dispatch (`agent-patterns.md` for the brief contract):
- Each independent sub-problem goes to its own subagent, all launched in one
  turn. Sequential ones run after their dependency is integrated.
- Installed skill -> the brief tells the subagent to invoke it with the Skill
  tool. Hunted skill -> the brief carries the reviewed steps of that skill that
  apply to the sub-problem, and its source URL; the subagent never runs scripts
  from it and never installs it.
- R3/R4 operations, and anything gated in `safety-boundaries.md`, stay with the
  main agent.
- A one-row decomposition, or no Agent tool, -> do it inline with the skill.

## Step 6 - Integrate, validate, recover (`execution-protocol.md` for details)
- The main agent reviews every subagent diff against its "done when", resolves
  conflicts, and owns the result. A claim from a subagent is *inferred* until
  the main agent sees the evidence.
- Smallest coherent change; project conventions; no new dependency without need.
- Validate cheap -> expensive: diff, lint/static, types/build, targeted tests,
  integration/e2e, security/perf when relevant.
- Dependencies not installed and installing needs approval: run only the checks
  that work without them, mark the rest *not verified*, and say which command
  the user should run. Do not build substitute harnesses, stubs or shims.
- Failure: exact error -> hypothesis -> smallest experiment -> fix the cause.
  Two attempts per hypothesis, then re-plan (re-hunt if the skill was the
  problem) or BLOCKED. Never weaken tests, `--no-verify`, `--force`, or
  disable checks.

## Step 7 - Gate, record, report
- Gate: PASS / PARTIAL / FAIL / BLOCKED. Tag claims *verified* (ran it),
  *inspected*, *inferred*, *not verified*.
- Record only when the gate is PASS and you used skills other than AEC, or a
  command was verified (never list AEC itself in `--skills`; hunted skills as
  `hunted:<name>`):
  `python3 -I <skill>/scripts/memory.py record --data-dir "<data>" --caps "<k1,k2>" --skills "<s1,hunted:s2>" --profile <P> --gate <G> [--command test="<cmd that passed>"]`.
  Only capability keywords, skill names and verified commands - never task text,
  paths outside the repo, URLs, or secrets.
- Report, scaled to the task: status and outcome; each sub-problem with its
  skill (installed or hunted + source), who did it and what it contributed;
  files changed; commands and observed results, skipped checks and why; risks,
  actions awaiting authorization; hunted skills worth installing and what
  installing would take.
