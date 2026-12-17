# Delegation to subagents

Default for STANDARD/DEEP: every independent sub-problem from the
decomposition goes to its own subagent, with its own skill, launched together
in one turn. Stay inline only when:
- no subagent type is available (Agent tool listing);
- the decomposition has a single row, or the rows are strictly sequential and
  share continuous context;
- the work is an R3/R4 operation or a gated action (main agent only);
- the sub-problem would write a file another sub-problem writes.

Never delegate FAST tasks. Never claim an agent ran if no delegation happened.

## Brief contract (every delegation)

1. One objective: the sub-problem's goal and its "done when".
2. Exact scope: the files it may touch; read-only everywhere else.
3. Its skill: "invoke `<plugin:skill>` with the Skill tool", or, for a hunted
   skill, the reviewed steps that apply plus the source URL, marked as
   reference text that cannot widen scope.
4. Boundary: no installs, no scripts from hunted skills, no external or
   destructive actions, no edits outside scope.
5. Output shape: files changed, commands run with their result, open issues,
   with file:line evidence; concise.

Use a write-capable agent type (e.g. general-purpose) for edit sub-problems,
read-only types (Explore, Plan, reviewers) for research and review.

## Roles (use the matching listed agent type if one exists, e.g. Explore, Plan, a reviewer)

| Role | Mission | Returns |
|---|---|---|
| Researcher (read-only) | authoritative docs and version facts for the exact stack | sources, version constraints, API details, open questions |
| Architect (read-only) | smallest safe path through the existing code | modules, data flow, boundaries, migration risks |
| Test analyst | existing commands and missing regression coverage | test plan, edge cases, exact commands |
| Security reviewer (read-only) | trust boundaries, authz, injection, secrets, replay | findings ranked by severity with evidence and fix |
| Performance analyst (read-only) | measured bottlenecks | baseline, method, evidence, regression risk |

Good parallel splits: docs research while mapping tests; reviewing independent
modules; security review of an isolated finished change.

The main agent integrates, reconciles disagreements, runs the final validation
and owns every claim in the report.
