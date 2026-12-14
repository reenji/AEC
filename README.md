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
| `/aec:memory [show\|forget]` | Show or clear what AEC remembers about this repository. |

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
agents/
└── skill-scout.md                   # Haiku agent: reads candidate skills, returns one line each
skills/
├── adaptive-engineering-core/       # the orchestrator
│   ├── SKILL.md                     # small core: contract, profile, FAST path, token rules
│   ├── references/                  # read only when a step needs them
│   │   ├── workflow.md              # STANDARD/DEEP steps: memory, discovery levels, select, plan, gate
│   │   ├── select-report.md         # --select output format
│   │   ├── selection-matrix.md      # gates, 0-5 ratings, bands, composition, conflicts
│   │   ├── discovery-and-trust.md   # sources, progressive discovery, trust review
│   │   ├── safety-boundaries.md     # R0-R4 and operations that require authorization
│   │   ├── execution-protocol.md    # recon, validation per change type, recovery, memory
│   │   └── agent-patterns.md        # when and how to delegate to subagents
│   └── scripts/                     # Python 3 stdlib, no network
│       ├── discover_skills.py       # read-only inventory, stack filter, risk flags (--brief / --json)
│       ├── rank_skills.py           # gates, scoring and minimal capability coverage
│       ├── memory.py                # per-repo memory in the plugin data dir
│       └── validate_package.py      # validates a skill without executing its code
├── select/ run/ inventory/ memory/  # the /aec:* commands (user-only)
LICENSE, CHANGELOG.md, .github/workflows/ci.yml
tests/                               # unit tests (scripts, manifests, eval checks; no model calls)
evals/                               # behavior evals against the real Claude Code CLI
├── run_evals.py                     # runner: temp repo -> claude -p --plugin-dir -> checks + token usage
├── SCENARIOS.md                     # the 18 scenarios; which ones are automated
├── cases/*.json                     # one scenario each: prompts, allowed tools, checks
└── fixtures/                        # tiny projects the scenarios run in
```

The four commands set `disable-model-invocation: true`, so they add nothing to
the context until you type them.

## Token use

AEC is built to cost as little context as the task allows:

- The core `SKILL.md` holds only the contract, the profile choice and the FAST
  path. STANDARD/DEEP steps (`references/workflow.md`) and the `--select`
  format are read only when used.
- FAST tasks run no scripts, no memory lookup, no ranking and no subagents.
- Discovery stops at the first level that covers the task: project memory, then
  the skill listing already in context, then `discover_skills.py --brief`, then
  reading finalists, then catalog/web search only for uncovered gaps.
- `--brief` prints one line per skill with flagged lines quoted inline, so the
  agent does not open files to judge them.
- In DEEP tasks with 3+ finalists, the `aec:skill-scout` agent (Haiku) reads the
  candidates and returns one line each instead of loading them into the main context.
- Project memory reuses a past selection for the same capabilities while the
  installed skills are unchanged, skipping discovery.

Measured on 2026-11-28 (Claude Code 2.1.332, same machine and plugins, 2 runs
per scenario unless noted):

| Measure | 0.4.0 | 0.5.0 |
|---|---|---|
| Core skill loaded on use (`claude plugin details`) | ~3.7k tokens | ~1.1k |
| Always-on per session (all components) | ~273 | ~289 (adds `/aec:memory` and the scout agent) |
| `/aec:inventory` script output | ~22.8k | ~1.6k |
| Discovery query output | ~2.2k | ~0.5k |
| Extra tokens vs. no plugin, summed over the 10 scenarios | ~41.7k | ~28.8k (-31%) |
| Extra tokens on FAST scenarios (typo fix, select) | ~4.5k | ~2.4k |
| DEEP `/aec:select` with a matching project memory (1 run) | ~40.3k new tokens, $0.51 | ~26.7k, $0.34 |
| Plain request (no command) for a payments webhook: auto-invoked | 0/3 | 3/3, $0.52 vs $0.51 without the plugin |
| Trivial request (no command): AEC stays unloaded | not measured | 3/3, same cost as without the plugin |

Trade-off: a DEEP `/aec:select` without memory now costs more than in 0.4.0
(~40k vs ~34k new tokens) because it also checks project memory and the plugin
catalog for gaps. The first DEEP run on a repository pays that; repeats reuse
the stored selection. Pass rates stayed 20/20 for the plugin across the 10
scenarios.

Auto-invocation depends on the skill description: the 0.5.0 description names
observable triggers (payments, authentication, databases or migrations,
security, webhooks or external APIs, several files). A one-line fix does not load
AEC. Use `/aec:run` to force it.

Measure it yourself: `python3 evals/run_evals.py --baseline --reps 2` reports, per
scenario, the tokens entering the context and the output tokens with and without the plugin.

## Memory

`memory.py` stores, per repository, in the plugin's data directory (never in
your repo): verified commands (e.g. `test=npm test`), recent selections
(capability keywords -> skills, profile, gate) and a fingerprint of the
installed skills. It never stores task text or file contents and refuses values
that look like credentials. `/aec:memory` shows it, `/aec:memory forget` clears
it, `AEC_MEMORY=off` disables it. Outside the plugin system it falls back to
`~/.claude/aec-data`.

## Scripts

```bash
python3 skills/adaptive-engineering-core/scripts/discover_skills.py --brief --query "supabase auth rls" --top 10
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
- `evals/` automates 17 of the 18 scenarios in `evals/SCENARIOS.md`; #17
  (unreadable plugin dir) is a unit test. Results from 1-2 reps are indicative, not proof.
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
