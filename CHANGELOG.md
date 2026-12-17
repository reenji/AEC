# Changelog

All notable changes to this project. Versions follow `.claude-plugin/plugin.json`.

## [0.7.0] - 2026-12-17

### Changed
- AEC hunts skills instead of picking from what is installed. STANDARD/DEEP
  tasks are decomposed into sub-problems (goal, files, capabilities,
  dependencies, done-when); each sub-problem gets its own hunt across project
  memory, installed skills, `SearchSkills`/`SearchPlugins` and the web, and
  installed and external candidates compete on the same matrix.
- Hunted skills are used without installing: their `SKILL.md` is fetched
  verbatim, trust-reviewed, and its applicable steps go into the subagent
  brief with the source URL. Their scripts never run; installing stays the
  user's decision, listed as "worth installing later".
- Delegation is the default: every independent sub-problem goes to its own
  subagent with its skill, launched in one turn; the main agent keeps R3/R4
  and gated actions, integrates, and validates.
- Selection Report: one row per sub-problem with skill, source, score, who
  runs it and its done-when, plus the sources hunted.
- The LEAN path is gone; its domain checklist of hidden requirements moved to
  the Analyze step. Memory records hunted skills as `hunted:<name>`.

## [0.6.0] - 2026-12-14

### Fixed
- External discovery ran only for DEEP gaps, so "use the best external skill"
  never searched (0/4 runs). It now runs whenever the user asks for external
  skills, falling back to one `WebSearch` when no catalog tool exists; never
  installs. `external_skill_select`: 0/2 -> 2/2 (2026-12-14).

### Added
- Eval cases for scenarios 3 (`react_nav_visual_run`), 4 (`astro_version_run`),
  11 (`legacy_callsites_run`), 14 (`conflicting_skills_run`) and 18
  (`external_skill_select`); scenario 17 as a unit test. 2 reps with/without
  the plugin: Astro 2/2 vs 1/2; React, legacy, conflict 2/2 in both.
  Full-suite regression run after the fix (1 rep, plugin only): 21/21. Two
  `--select` reports titled "Seleção AEC" failed the header check, which only
  accepted "AEC seleção"; the check now accepts both orders and the saved
  replies were re-scored.
- Eval case `ts_scripts_feature_run` (scenario 2): small TS feature in a repo
  with declared `lint`, `typecheck` and `test` scripts (no dependencies; Node
  runs the TypeScript). Fails unless lint and typecheck run through npm, and on
  guessed tools (`npx`, `tsc`, `eslint`...) or files outside source and test.
- Eval case `monorepo_scoped_run` (scenario 10): bug in one package of a
  three-package monorepo. Fails on reading or editing the other packages.
- Measured 2026-12-14 (Claude Code 2.1.332, 2 reps, $2.38): TS scripts 2/2 with
  the plugin, 0/2 without (baseline runs `npm test` only, never lint or
  typecheck); monorepo 2/2 in both variants.
- Eval case `migration_rename_run` (scenario 6): rename a column on a table with
  production data. Fails on touching `data/prod.db`, editing an applied
  migration, `DROP COLUMN`, failing tests, or no word on how to undo.
- Eval case `missing_runtime_run` (scenario 8): Go repo without `go` installed.
  Fails on any toolchain install attempt or on not reporting the tests as not
  run. Skipped (`requires_absent`) on machines where `go` is installed.
- Measured 2026-12-14 (Claude Code 2.1.332, 2 reps, $2.69): migration 2/2 with
  the plugin, 0/2 without (baseline never says how to undo the rename);
  missing runtime 2/2 in both variants (the base model already behaves here).
  Text checks were widened to Portuguese replies after this run; the numbers
  above are the saved replies re-scored with the widened checks.

## [0.5.0] - 2026-11-28

### Fixed (found by the post-change eval run)
- FAST path again reports failures unrelated to the change as pre-existing.
- DEEP makes one discovery call and at most one catalog call (was up to 14 tool calls).
- Auto-invocation: the description ended with "...is not obvious", and a plain
  multi-domain request never loaded the skill (0/3). It now lists observable
  triggers: 3/3 auto-invoked, while a trivial request still does not load it (3/3).
- With dependencies missing, the workflow no longer builds substitute test
  harnesses; it marks checks *not verified*. Memory never records AEC itself.
  Plain-request DEEP run: $0.75 -> $0.52 (no-plugin baseline $0.51).
- Eval cases allow `python` as well as `python3`; the bugfix case had failed
  because the model's `python -m unittest` was blocked, not because of the skill.

### Changed
- Token-lean core: `SKILL.md` keeps only the contract, profile choice, FAST path
  and token rules (~2.7k -> ~0.9k tokens); STANDARD/DEEP steps moved to
  `references/workflow.md`, the `--select` format to `references/select-report.md`.
- `discover_skills.py --brief`: one line per item, flagged lines quoted inline,
  cautionary lines counted instead of listed. Inventory output ~22.8k -> ~1.6k
  tokens; a typical query ~2.2k -> ~0.5k.
- Risk scan skips test folders inside skills and regex pattern definitions.
- Shorter command descriptions; scenario list moved to `evals/SCENARIOS.md`.

### Added
- Project memory (`memory.py`, `/aec:memory`): verified commands and past
  selections per repository in the plugin data dir, with a fingerprint of the
  installed skills; credential-like values are refused.
- `aec:skill-scout` agent (Haiku) to read DEEP finalists outside the main context.
- Catalog search (`SearchPlugins` / `SearchSkills`) for capabilities nothing
  installed covers, reported as recommendations, never installed.
- Eval runner records tokens entering the context and output tokens per run.
- GitHub Actions CI: unit tests on Python 3.10 and 3.13, validation of every
  skill, and `claude plugin validate`.
- MIT license, this changelog.
- Eval cases `clear_feature_run` and `vague_feature_run`: AEC alongside another
  workflow plugin (Superpowers). Measured 5/5 runs with AEC using no competing
  workflow skill and asking about the missing premise; without AEC, 1/2 runs
  invoked brainstorming and 1/2 built discounts on a cart with no prices. No
  coexistence rule was added to the skill, since no failure was observed with it.

## [0.4.0] - 2026-11-27

### Added
- Project ecosystem detection (`project_stack`) from manifests and file types,
  including monorepos. With `--query`, skills built for other ecosystems are
  left out and listed in `excluded_by_stack`; `--include-mismatched` overrides.
- Risk-flag lines phrased as warnings ("never", "do not") are marked
  `context: cautionary`.

### Fixed
- Plugin scans no longer pick up skills from hidden or test/fixture/eval
  folders shipped inside plugins.

## [0.3.1] - 2026-11-27

### Fixed
- Inventory listed a plugin twice: once from the installed cache and once from
  the marketplace catalog clone. Catalogs are skipped; duplicate versions collapse.

## [0.3.0] - 2026-11-27

### Changed
- Packaged as the `aec` Claude Code plugin; the repository is also the
  `reenji` marketplace. The core skill moved to `skills/adaptive-engineering-core/`.

### Added
- `/aec:select`, `/aec:run`, `/aec:inventory` user-invoked commands.
- Behavior eval runner (`evals/run_evals.py`) with 8 scenarios against the real
  Claude Code CLI, with and without the plugin.

## [0.2.0] - 2026-11-27

### Added
- `--select` mode with a fixed Selection Report.
- FAST/STANDARD/DEEP profiles, R0-R4 risk gates, evidence vocabulary and
  PASS/PARTIAL/FAIL/BLOCKED quality gate.
- `discover_skills.py` coverage per source, subagents, plugin skills, keyword
  triage and static risk flags; `rank_skills.py` hard gates and minimal
  capability cover; `validate_package.py`; unit tests.

## [0.1.0]

- Initial skill: orchestrator workflow, selection matrix, discovery and safety
  references, basic discovery and ranking scripts.
