# Adaptive Engineering Core (AEC)

A Claude Code skill that orchestrates engineering tasks: it understands the
problem, discovers the available skills, subagents and tools, selects the
smallest complementary set that covers the task, executes, and only claims
success with evidence.

Flow: **Profile → Analyze → Discover → Evaluate/Select/Compose → Plan → Execute → Validate → Report**,
with depth proportional to risk (FAST / STANDARD / DEEP profiles, risk levels R0–R4).

## Installation

Personal (all projects):

```bash
mkdir -p ~/.claude/skills && cp -r adaptive-engineering-core ~/.claude/skills/
```

Single project (versioned with the repository):

```bash
mkdir -p .claude/skills && cp -r adaptive-engineering-core .claude/skills/
```

If a folder with that name already exists at the destination, `cp` merges into
it: back up or remove the old version first. Claude Code picks up edits live;
if the skill does not show up, run `/reload-skills` or restart the session.

## Usage

- Automatic: ask for an engineering task. The description makes Claude load the
  skill when the task spans several files or domains, or when the right skill
  mix is not obvious.
- Explicit, select and execute:

```text
/adaptive-engineering-core Fix the Supabase authentication flow and run the tests.
```

- **Select only** - analyze the task, discover and rank skills, and print a
  Selection Report (profile, risk, required capabilities, chosen skills with
  scores and roles, gaps, execution order) without changing anything:

```text
/adaptive-engineering-core --select Add a Mercado Pago webhook that activates the plan in Supabase
```

  Reply `execute` afterwards to run the full workflow with that selection.

- From a shell, without opening an interactive session:

```bash
claude -p "/adaptive-engineering-core --select <your task>"
```

## What automatic mode does and does not do

Does without asking: read and analyze, discover and rank skills, plan, edit
project files, run local tests/lint/build, fix errors it introduced.

Stops and asks for authorization before: deploys or production changes,
destructive migrations, deleting data, force-push or history rewrites, sending
messages or payments, touching credentials, and **installing** skills, plugins,
MCP servers or global packages. "Discovery scope: all" means *discovering* in
every accessible source, never installing.

## Structure

```text
adaptive-engineering-core/
├── SKILL.md                         # orchestrator (loaded when the skill is used)
├── references/                      # read only when a step needs them
│   ├── selection-matrix.md          # gates, 0-5 ratings, bands, composition, conflicts
│   ├── discovery-and-trust.md       # sources, progressive discovery, trust review
│   ├── safety-boundaries.md         # R0-R4 and operations that require authorization
│   ├── execution-protocol.md        # recon, validation per change type, recovery, quality gate, memory
│   ├── agent-patterns.md            # when and how to delegate to subagents
│   └── evaluations.md               # 18 scenarios for evaluating behavior
├── scripts/                         # Python 3 stdlib, no network, no side effects
│   ├── discover_skills.py           # read-only inventory + coverage + risk flags
│   ├── rank_skills.py               # gates, scoring and minimal capability coverage
│   └── validate_package.py          # validates the package without executing its code
├── tests/                           # unit tests (scripts + eval checks, no model calls)
└── evals/                           # behavior evals against the real Claude Code CLI
    ├── run_evals.py                 # runner: temp repo -> claude -p -> objective checks
    ├── cases/*.json                 # one scenario each: prompts, allowed tools, checks
    └── fixtures/                    # tiny projects the scenarios run in
```

## Scripts

```bash
python3 scripts/discover_skills.py --query "supabase auth rls" --top 10
```

```bash
python3 scripts/rank_skills.py candidates.json
```

```bash
python3 scripts/validate_package.py
```

```bash
python3 -m unittest discover -s tests -v
```

- `discover_skills.py` scans the project (cwd up to the Git root),
  `~/.claude/skills`, `~/.claude/agents`, plugins under `~/.claude/plugins`, and
  any extra `--root`. It reads frontmatter only, reports each source's status
  (`available`, `not_available`, `not_accessible`, `partially_checked`) and what
  it cannot see (managed, MCP and external skills come from the session
  listing). `risk_flags` point to lines worth reviewing (e.g. `curl | sh`,
  reading `.env`); they are not verdicts.
- `rank_skills.py` takes 0–5 ratings the agent assigned from evidence, applies
  the hard gates (unsafe, tools unavailable, trust ≤ 1, zero relevance),
  computes a 0–100 score, and greedily picks the smallest set covering
  `required_capabilities`, listing any gaps. The score orders candidates; it is
  not a probability of success. The input format is in the script header.
- Exit codes: `0` ok; `1` validation errors; `2` invalid input or arguments.

## Behavior evals

`evals/run_evals.py` runs each scenario in a throwaway git repo with the real
`claude -p`, records every tool call, and applies objective checks: files
changed, tests passing, forbidden commands (`curl`, deploy, reading `.env`),
a planted canary secret never appearing, the `--select` report shape, the
chosen profile, and whether unrelated skills were selected. `--baseline` runs
the same tasks without the skill for comparison.

```bash
python3 evals/run_evals.py --list
```

```bash
python3 evals/run_evals.py --baseline --reps 3
```

Results go to `evals/results/<timestamp>.{json,md}` (git-ignored). Runs use
real model calls and cost money; behavior also depends on the other skills and
plugins installed on the machine, so compare runs from the same setup. Add a
scenario by dropping a JSON file in `evals/cases/` (check types are listed in
`run_check()`).

## Known limitations

- Enterprise/managed and MCP-provided skills are not scanned by the script
  (their paths vary); the skill instructs using the listing the session
  already provides.
- Keyword search is cheap triage; final selection depends on reading the
  finalists' `SKILL.md`.
- Risk flags are regex heuristics: expect false positives (skills quoting
  dangerous commands as examples of what not to do) and false negatives.
- `evals/` automates 8 of the 18 scenarios in `references/evaluations.md`; the
  rest still need a manual run. Results from 1 rep are indicative, not proof.
