<div align="center">

# Adaptive Engineering Core (AEC)

**Pick the right skills for the task. Do the work. Prove it.**

A Claude Code plugin that reads an engineering task, finds the skills, subagents<br />
and tools you already have, picks the smallest set that covers it, and only claims success with evidence.

[![CI](https://img.shields.io/github/actions/workflow/status/reenji/AEC/ci.yml?style=flat-square&label=CI&logo=github)](https://github.com/reenji/AEC/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/tag/reenji/AEC?style=flat-square&label=release)](CHANGELOG.md)
[![MIT license](https://img.shields.io/badge/license-MIT-f4c430?style=flat-square)](LICENSE)
[![Cost per run](https://img.shields.io/badge/R3%20cost%20per%20run-%240.312-257de0?style=flat-square)](#cost-history)

<a href="#installation"><img alt="Get started" src="https://img.shields.io/badge/Get%20started-4493F8?style=for-the-badge" height="40"></a> <a href="evals/SCENARIOS.md"><img alt="See the evals" src="https://img.shields.io/badge/See%20the%20evals-191919?style=for-the-badge" height="40"></a>

</div>

## What AEC does

Ask for a change that touches payments, authentication, a database, a webhook
or several modules. AEC sizes the risk first, then spends only what that risk
needs: a typo gets a two-line FAST path, a payment webhook gets a DEEP plan
with the checks that domain needs. It never installs anything on its own, and
its report says which claims were run and which were only read.

## How AEC works

1. **Profile** the task: FAST, STANDARD or DEEP, with a risk level from R0 to R4.
2. **Analyze** the repo: instructions, manifests, declared test commands, the code involved.
3. **Discover and select** the smallest set of installed skills that covers each
   needed capability, or take the LEAN path when native expertise covers it all.
4. **Plan, execute, validate**: smallest coherent change, cheap checks before expensive ones.
5. **Report** with evidence: what ran, what was inspected, what was not verified.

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
- The LEAN path covers STANDARD/DEEP tasks that are self-contained (named
  files, declared test command, no other skill needed): no memory, discovery
  or reference reads, an inline checklist of the domain's hidden requirements,
  code and tests written in one turn, a report of at most 6 lines.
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
plugins installed on the machine, so compare runs from the same setup. Every
run disables an installed copy of AEC, so the baseline really runs without it.
Cases marked `"hermetic": true` also skip your user settings
(`--setting-sources project,local`): no other plugins or hooks steer either
variant, and an empty run costs ~$0.075 instead of ~$0.26. Add a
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

## Cost history

<a href="docs/cost-history.json">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/cost-history-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/cost-history-light.svg" />
    <img alt="AEC cost per run on the R3 evals: the skill fell from $0.449 to $0.312 and the baseline from $0.392 to $0.277, under the $0.350 target." src="docs/cost-history-light.svg" />
  </picture>
</a>

Average cost per run of the two R3 cases (`auth_reset_run`, `webhook_run`),
3-5 reps each:

| Round | AEC skill | Baseline | Setup |
|---|---|---|---|
| v0.6.0 | $0.449 | $0.392 | your plugins; baseline auto-loaded an installed AEC 0.5.0 |
| harder checks | $0.457 | $0.414 | same as above |
| LEAN path | $0.390 | $0.350 | your plugins; baseline without AEC |
| hermetic eval | $0.312 | $0.277 | no user plugins or hooks |

Read it with care: the first two baselines were not AEC-free, and the last
round changes the setup as well as the skill. In the hermetic round both
variants pass 6/6; with the user's plugins loaded the baseline passed 0/6. The
data lives in `docs/cost-history.json`; redraw with `python3 evals/cost_chart.py`.

## License

MIT - see [LICENSE](LICENSE).

## Authors

- [reenji](https://github.com/reenji) - author and maintainer
- Built with [Claude Code](https://claude.com/claude-code)
