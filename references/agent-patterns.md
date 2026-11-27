# Delegation to subagents

Delegate only when **all** hold:
- a subagent type is actually available in the session (Agent tool listing);
- the work is independent of other in-flight work and bounded;
- its result can be checked;
- it will not write the same files as anyone else;
- coordination costs less than doing it inline.

Do not delegate FAST tasks, single-file edits, sequential steps, or anything
needing continuous context. Never claim an agent ran if no delegation happened.

## Brief contract (every delegation)

1. One objective.
2. Minimal context and exact scope (files/dirs).
3. Boundary: read-only unless a disjoint edit task is intended; no installs,
   no external or destructive actions.
4. Output shape: findings with file:line evidence, concise.
5. Completion criterion.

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
