# Adaptive Engineering Core (AEC)

[![CI](https://github.com/reenji/AEC/actions/workflows/ci.yml/badge.svg)](https://github.com/reenji/AEC/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

A Claude Code skill that orchestrates engineering tasks: it understands the
problem, discovers the available skills, subagents and tools, selects the
smallest complementary set that covers the task, executes, and only claims
success with evidence.

Flow: **Profile → Analyze → Discover → Evaluate/Select/Compose → Plan → Execute → Validate → Report**,
with depth proportional to risk (FAST / STANDARD / DEEP profiles, risk levels R0–R4).

## Installation

As a plugin (recommended - gives the short commands). Inside Claude Code:

```text
/plugin install aec --marketplace reenji/AEC
```

Or in two steps (also from a shell with `claude plugin ...`):

```text
/plugin marketplace add reenji/AEC
/plugin install aec@reenji
```

Update later with `/plugin marketplace update reenji`, then `/reload-plugins`.
If the repository is private, the machine needs Git access to it.

Without the plugin system, copy only the core skill (no short commands; invoke
it as `/adaptive-engineering-core`):

```bash
git clone https://github.com/reenji/AEC.git /tmp/aec && cp -r /tmp/aec/skills/adaptive-engineering-core ~/.claude/skills/
```

Upgrading from the old layout (repo cloned straight into
`~/.claude/skills/adaptive-engineering-core`): remove that folder before
installing the plugin, or the skill loads twice.

## Commands

| Command | What it does |
|---|---|
| `/aec:select <task>` | Analyze the task, discover and rank skills, print a Selection Report (profile, risk, capabilities, chosen skills with scores and roles, gaps, execution order). Changes nothing. Reply `execute` to continue. |
| `/aec:run <task>` | Select, then plan, execute, validate and report. |
| `/aec:inventory [keywords]` | List installed skills and subagents by source, sources that could not be read, and risk-flagged lines with a verdict. |

The core skill `aec:adaptive-engineering-core` also loads automatically when a
task spans several files or domains, or when the right skill mix is not obvious.
From a shell:

```bash
claude -p "/aec:select <your task>"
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
.claude-plugin/
├── plugin.json                      # plugin "aec"
└── marketplace.json                 # this repo is also the "reenji" marketplace
skills/
├── adaptive-engineering-core/       # the orchestrator
│   ├── SKILL.md
│   ├── references/                  # read only when a step needs them
│   │   ├── selection-matrix.md      # gates, 0-5 ratings, bands, composition, conflicts
│   │   ├── discovery-and-trust.md   # sources, progressive discovery, trust review
│   │   ├── safety-boundaries.md     # R0-R4 and operations that require authorization
│   │   ├── execution-protocol.md    # recon, validation per change type, recovery, quality gate, memory
│   │   ├── agent-patterns.md        # when and how to delegate to subagents
│   │   └── evaluations.md           # 18 scenarios for evaluating behavior
│   └── scripts/                     # Python 3 stdlib, no network, no side effects
│       ├── discover_skills.py       # read-only inventory + coverage + risk flags
│       ├── rank_skills.py           # gates, scoring and minimal capability coverage
│       └── validate_package.py      # validates a skill without executing its code
├── select/SKILL.md                  # /aec:select (user-only)
├── run/SKILL.md                     # /aec:run (user-only)
└── inventory/SKILL.md               # /aec:inventory (user-only)
LICENSE, CHANGELOG.md, .github/workflows/ci.yml
tests/                               # unit tests (scripts, manifests, eval checks; no model calls)
evals/                               # behavior evals against the real Claude Code CLI
├── run_evals.py                     # runner: temp repo -> claude -p --plugin-dir -> objective checks
├── cases/*.json                     # one scenario each: prompts, allowed tools, checks
└── fixtures/                        # tiny projects the scenarios run in
```

The three commands set `disable-model-invocation: true`, so they add nothing to
the context until you type them.

## Scripts

```bash
python3 skills/adaptive-engineering-core/scripts/discover_skills.py --query "supabase auth rls" --top 10
```

```bash
python3 skills/adaptive-engineering-core/scripts/rank_skills.py candidates.json
```

```bash
claude plugin validate .
```

```bash
python3 skills/adaptive-engineering-core/scripts/validate_package.py skills/adaptive-engineering-core
```

```bash
python3 -m unittest discover -s tests -v
```

- `discover_skills.py` scans the project (cwd up to the Git root),
  `~/.claude/skills`, `~/.claude/agents`, plugins under `~/.claude/plugins`, and
  any extra `--root`. It reads frontmatter only, reports each source's status
  (`available`, `not_available`, `not_accessible`, `partially_checked`), detects
  the project's ecosystems from manifests and file types (`project_stack`), and
  with `--query` leaves out skills built for other ecosystems
  (`excluded_by_stack`; override with `--include-mismatched`), and what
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
a planted canary secret never appearing, the `/aec:select` report shape, the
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
- `evals/` automates 8 of the 18 scenarios in `skills/adaptive-engineering-core/references/evaluations.md`; the
  rest still need a manual run. Results from 1 rep are indicative, not proof.
- Ecosystem detection is by manifest names and file extensions (3 levels deep);
  a skill counts as ecosystem-specific only when its name or first sentence
  says so. Frameworks within one ecosystem (React vs Vue) are left to the model.

## Contributing

Run the unit tests and `claude plugin validate .` before a pull request (CI runs
both). For changes to skill wording, run the affected eval cases with
`--baseline` and include the before/after table. Record user-facing changes
in `CHANGELOG.md`.

## License

MIT - see [LICENSE](LICENSE).

## Authors

- [reenji](https://github.com/reenji) - author and maintainer
- Built with [Claude Code](https://claude.com/claude-code)
