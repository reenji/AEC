# Selection Report (`--select`)

Print exactly this shape, in the user's language, then stop:

```
## AEC selection - <task in one line>
Profile: <FAST|STANDARD|DEEP> - Risk: <R0-R4> - <one-line reason>
Required capabilities: <cap>, <cap>, ...
Hunted in: <installed, catalog, web, docs - and any source unavailable>

| # | Sub-problem | Skill | Source (installed / hunted + URL) | Score 0-100 (confidence) | Runs as (subagent type / inline) | Done when |
|---|---|---|---|---|---|---|

Not selected: <name> - <reason>   (up to 5 notable ones; omit unrelated noise)
Gaps: <sub-problem> -> <native expertise + which official docs>
Worth installing later: <hunted name, source, what installing would take>   (used read-only here; never installed)
Execution order: 1. <parallel group> 2. <dependent rows> 3. integrate + validate
Blocking questions: <only questions that block a correct implementation>
Next: reply "execute" (or run the task with /aec:run)
```

- FAST: header and Profile lines, then `Selected: none needed - <reason>` and Next.
- Score = the 0-100 matrix total (`rank_skills.py` or the same weights by hand).
  Say where each score came from: listing description, full SKILL.md (local or
  fetched), scout agent, or project memory. Never present scores as more precise than that.
