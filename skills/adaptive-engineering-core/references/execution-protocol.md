# Execution protocol

## Reconnaissance

- `git status --short` (and branch) - note pre-existing changes.
- Project instructions: `CLAUDE.md` (root and nested), `AGENTS.md`, `CONTRIBUTING`.
- Manifests/lockfiles -> language, runtime, package manager.
- Declared commands: `package.json` scripts, `Makefile`, `pyproject.toml`, CI workflows.
  Prefer them; never guess build/test commands.
- Narrow targeted search for the affected code; do not dump large trees or secrets.
- Run the relevant test once **before** changing code when practical, so
  pre-existing failures are known.

## Planning checklist (STANDARD/DEEP)

- [ ] acceptance criteria (observable)
- [ ] files/modules and contracts touched (APIs, types, schemas)
- [ ] selected capabilities and their responsibility
- [ ] risks, R-level per operation, checkpoints
- [ ] test strategy
- [ ] stop/escalation conditions

## Implementation rules

- Inspect before editing; read a file fully before replacing it.
- Smallest coherent change; keep style and architecture; reuse abstractions.
- New dependency only with evidence it is needed; check version compatibility; never global.
- Validate input, handle errors explicitly, respect authn/authz on the server side.
- Update tests and docs that the change makes stale; never edit tests to hide a bug.
- Review the diff after each logical group of edits.

## Validation by change type

| Change | Minimum evidence |
|---|---|
| Bug fix | reproduce (or failing test) -> fix -> same test passes -> nearby regression tests |
| Feature | success path, invalid input, boundaries, authorization |
| API | status codes, schema validation, auth, timeouts/retries, idempotency |
| UI | real render in a browser/preview if available (else mark *not verified visually*), responsive, keyboard/focus, loading/error/empty states |
| DB migration | forward on a local/test DB, constraints/indexes/nullability, backfill, rollback limits (rollback does not restore lost data) |
| Payments/webhooks | signature verification, server-side status check, amount/currency/order match, duplicate delivery, sandbox only |
| Performance | baseline and after under equal conditions, repetitions, variance noted |
| Security | trust boundaries, input/output, secrets, dependency advisories - a read is not an audit |

Order: diff sanity -> format/lint -> types/compile -> targeted tests ->
integration/e2e -> security/perf. After fixing a failure, rerun the smallest
check that proves the fix, then the broader suite once at the end.

## Failure recovery

1. Keep the exact command and relevant output.
2. Classify: syntax, type, build, dependency, config, environment, permission,
   network, integration, data, concurrency, flaky test, pre-existing.
3. Pre-existing? Compare with the baseline run; do not claim or fix it silently.
4. Hypothesis -> smallest safe experiment that distinguishes hypotheses -> fix the cause.
5. **Two attempts per hypothesis.** Then widen the investigation, change
   strategy, or report BLOCKED with evidence. Never repeat an identical command
   expecting a different result.
6. Suspected data corruption or destructive side effect: stop, preserve evidence, report.

## Evidence vocabulary (use in the report)

- **verified** - command executed, output observed;
- **inspected** - code/config read, behavior not executed;
- **inferred** - likely, not demonstrated;
- **not verified** - missing environment, permission, tool or time.

## Quality gate

Before declaring done: criteria met; no out-of-scope edits; no debug code,
placeholders or temp files; secrets clean; compatibility of public contracts;
tests added/updated where needed; relevant checks run; docs consistent;
residual risks listed. Status: PASS / PARTIAL / FAIL / BLOCKED. No invented
quality percentages.

## Memory

`scripts/memory.py` keeps, per repository and outside it (plugin data dir),
verified commands and recent selections (capability keywords -> skills, profile,
gate) plus a fingerprint of installed skills. Record only after STANDARD/DEEP
work that taught something reusable; never task text, file contents or
secrets (the script refuses credential-like values). `AEC_MEMORY=off` disables
it; `/aec:memory forget` clears a repository. Treat a stored command as a hint:
if it fails, re-derive it from the project files and record the new one.

## Report template

```
Status: PASS | PARTIAL | FAIL | BLOCKED - one-sentence outcome
Capabilities: <skill> - <what it contributed>   (omit if none)
Files: <path> - <purpose>
Validation: `<command>` - <observed result>; skipped: <check> (<reason>)
Risks / not done: <gaps, actions awaiting authorization, recommended uninstalled skills>
```
