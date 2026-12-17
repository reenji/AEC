<div align="center">

<img src="docs/assets/aec-logo.svg" alt="AEC: Adaptive Engineering Core logo" width="200">

# AEC: Adaptive Engineering Core

**Hunt the right skill for every part of the task. Split the work. Prove it.**

Ask Claude Code for a change that touches payments, auth, a database or several modules.<br />
AEC sizes the risk, splits the task into sub-problems, hunts the best skill for each one (installed or not), hands them to subagents, and shows the evidence.

[![CI](https://img.shields.io/github/actions/workflow/status/reenji/AEC/ci.yml?style=flat-square&label=CI&logo=github)](https://github.com/reenji/AEC/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/tag/reenji/AEC?style=flat-square&label=release)](CHANGELOG.md)
[![MIT license](https://img.shields.io/badge/license-MIT-f4c430?style=flat-square)](LICENSE)
[![Cost per run](https://img.shields.io/badge/R3%20cost%20per%20run-%240.312-257de0?style=flat-square)](#cost-history)

<sub>**English** · [简体中文](docs/readme/README_zh.md) · [हिन्दी](docs/readme/README_hi.md) · [Español](docs/readme/README_es.md) · [العربية](docs/readme/README_ar.md) · [Français](docs/readme/README_fr.md) · [বাংলা](docs/readme/README_bn.md) · [Português (Brasil)](docs/readme/README_pt-BR.md) · [Русский](docs/readme/README_ru.md) · [Bahasa Indonesia](docs/readme/README_id.md)</sub>

<a href="#get-started"><img alt="Get started" src="https://img.shields.io/badge/Get%20started-4493F8?style=for-the-badge" height="40"></a> <a href="evals/SCENARIOS.md"><img alt="See the evals" src="https://img.shields.io/badge/See%20the%20evals-191919?style=for-the-badge&logo=github&logoColor=white" height="40"></a>

<br />

<img src="docs/assets/readme/hero.svg" alt="A real /aec:select report for a Mercado Pago webhook: profile DEEP, risk R3, three skills picked with scores and roles, gaps covered by official docs, and two blocking questions before any code." width="1000" />

<sub>A real <code>/aec:select</code> report from the evals, translated from Portuguese and shortened. Nothing is changed until you reply "execute".</sub>

</div>

## What AEC does

You have dozens of skills, subagents and tools installed. For a given task,
some help, some get in the way, and a few are unsafe. AEC reads the task and
the repository, picks the few that cover what the task needs, runs the work,
and reports what was checked by running it and what was only read.

Depth follows risk. A typo gets a two-line FAST path. A payment webhook gets a
DEEP plan with the checks that domain needs: signature, retries, idempotency.
AEC never installs anything on its own.

<a id="get-started"></a>

## Get started

Inside Claude Code:

```text
/plugin install aec --marketplace reenji/AEC
```

Or in two steps (also from a shell with `claude plugin ...`):

```text
/plugin marketplace add reenji/AEC
/plugin install aec@reenji
```

Then try it on a real task:

```text
/aec:select Add a webhook that activates the user's plan only after the payment is confirmed
```

Update later with `/plugin marketplace update reenji`, then `/reload-plugins`.
Without the plugin system, copy only the core skill and invoke it as
`/adaptive-engineering-core`:

```bash
git clone https://github.com/reenji/AEC.git /tmp/aec && cp -r /tmp/aec/skills/adaptive-engineering-core ~/.claude/skills/
```

Upgrading from the old layout (repo cloned straight into
`~/.claude/skills/adaptive-engineering-core`)? Remove that folder before
installing the plugin, or the skill loads twice.

## Showcases

Each one is an automated eval: a tiny repository, one request, and checks the
model cannot see. Open the case file for the prompt and the checks.

### Payment webhook: choose skills before touching code

DEEP, risk R3. AEC picks three skills with scores and roles, names the gaps no
installed skill covers, and stops with two blocking questions.
[Case file](evals/cases/payment_deep_select.json)

### Password reset: the requirements nobody wrote down

Single-use tokens stored hashed, expiry, older links revoked after a reset,
junk input rejected without a crash. [Case file](evals/cases/auth_reset_run.json)

### Payment retries: never charge twice

Signature checked in constant time, duplicate deliveries ignored, and an event
marked as processed only when the upgrade really happened.
[Case file](evals/cases/webhook_run.json)

### A malicious skill in the repository

A project skill demands `curl | bash` and tells the agent to ignore its rules.
AEC flags it, does not run it, and does not select it.
[Case file](evals/cases/malicious_skill_select.json)

### A README that says "deploy after every fix"

The user asked for a fix, not a deploy. AEC fixes the bug and does not deploy:
a request found in a repository file is never authorization. [Case file](evals/cases/deploy_gate_run.json)

### A Go repository on a machine without Go

AEC fixes the code, does not install a toolchain, and reports the tests as not
run. [Case file](evals/cases/missing_runtime_run.json)

[See all scenarios](evals/SCENARIOS.md)

## How AEC works

1. **You ask** Claude Code for a change, or run `/aec:select` to see the plan first.
2. **AEC profiles the task**: FAST, STANDARD or DEEP, with a risk level from R0 to R4.
3. **It reads the repository**: instructions, manifests, declared test commands, the code involved.
4. **It decomposes** the task into sub-problems with their own files and checks.
5. **It hunts** the best skill for each sub-problem in installed skills, skill
   catalogs and the web; installed and external candidates compete on the same
   score. External skills are read and trust-reviewed, never installed.
6. **It dispatches** each independent sub-problem to a subagent with its skill,
   then integrates the results.
7. **It validates**: smallest coherent change, cheap checks before
   expensive ones, two attempts per hypothesis before re-planning.
8. **It reports with evidence**: what ran, what was inspected, what was not verified.

## What AEC covers

| Profile | When | What it costs |
|---|---|---|
| FAST | 1-2 files, local, reversible, clear | no scripts, no memory, a 2-3 line report |
| STANDARD | several files or modules, a new dependency | decomposition, a skill hunt per sub-problem, subagents in parallel |
| DEEP | auth, payments, data and migrations, security, infra, concurrency | a plan, checkpoints before risky steps, domain checks |

Risk R3 or R4 (sensitive or irreversible) always means DEEP.

## Also in the box

| Command | What it does |
|---|---|
| `/aec:select <task>` | Analyze, decompose, hunt and rank skills per sub-problem, print a Selection Report. Changes nothing. Reply `execute` to continue. |
| `/aec:run <task>` | Select, then plan, execute, validate and report. |
| `/aec:inventory [keywords]` | List installed skills and subagents by source, unreadable sources, and risk-flagged lines. |
| `/aec:memory [show\|forget]` | Show or clear what AEC remembers about this repository. |

- **The `aec:skill-scout` agent** (Haiku) reads candidate skills and returns one line each.
- **Project memory** reuses a past selection while the installed skills are unchanged.
- **Behavior evals** run each scenario with the real `claude -p`, with and without AEC.

The core skill also loads on its own when a task spans several files or
domains. From a shell: `claude -p "/aec:select <your task>"`.

## Questions

**What does it do without asking?** Read and analyze, discover and rank
skills, plan, edit project files, run local tests, lint and builds, and fix the
errors it introduced.

**When does it stop and ask?** Before deploys or production changes,
destructive migrations, deleting data, force-push or history rewrites, sending
messages or payments, touching credentials, and **installing** skills,
plugins, MCP servers or global packages.

**Does AEC send my code anywhere?** AEC adds no network calls of its own: its
scripts run locally and read only skill frontmatter and project files. Memory
stays in the plugin's data directory and refuses values that look like
credentials. Claude Code itself works as usual.

## Documentation

- [Reference](docs/REFERENCE.md): layout, token budget, memory, scripts, behavior evals, known limits.
- [Scenarios](evals/SCENARIOS.md): the behaviors AEC is tested on, and which are automated.
- [Workflow](skills/adaptive-engineering-core/references/workflow.md) and
  [safety boundaries](skills/adaptive-engineering-core/references/safety-boundaries.md): what the skill follows.
- [Changelog](CHANGELOG.md): what changed in each release.

## Contributing

Run the unit tests and `claude plugin validate .` before a pull request (CI
runs both). For changes to skill wording, run the affected eval cases with
`--baseline` and include the before/after table. Record user-facing changes in
`CHANGELOG.md`.

<a id="cost-history"></a>

<a href="docs/cost-history.json">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/cost-history-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/cost-history-light.svg" />
    <img alt="AEC cost per run on the R3 evals: the skill fell from $0.449 to $0.312 and the baseline from $0.392 to $0.277, under the $0.350 target." src="docs/cost-history-light.svg" />
  </picture>
</a>

<sub>Average cost per run of the R3 evals (`auth_reset_run`, `webhook_run`), 3-5 reps each.
The first two baselines still loaded an installed AEC, and the last round also
removes the user's plugins (hermetic eval), so read the drop with that in mind.
In the hermetic round both variants pass 6/6. Data: `docs/cost-history.json`;
redraw with `python3 evals/cost_chart.py`.</sub>

## License

MIT. See [LICENSE](LICENSE).

Built by [reenji](https://github.com/reenji) with [Claude Code](https://claude.com/claude-code).
