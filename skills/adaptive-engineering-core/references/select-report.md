# Selection Report (`--select`)

Print exactly this shape, in the user's language, then stop:

```
## AEC selection - <task in one line>
Profile: <FAST|STANDARD|DEEP> - Risk: <R0-R4> - <one-line reason>
Required capabilities: <cap>, <cap>, ...

| # | Skill / agent | Source | Covers | Score 0-100 (confidence) | Role and when it runs |
|---|---|---|---|---|---|

Not selected: <name> - <reason>   (up to 5 notable ones; omit unrelated noise)
Gaps: <capability> -> <native expertise + which official docs>
Recommended, not installed: <name, source, why>   (only if found; never installed)
Execution order: 1. ... 2. ...
Blocking questions: <only questions that block a correct implementation>
Next: reply "execute" (or run the task with /aec:run)
```

- FAST: header and Profile lines, then `Selected: none needed - <reason>` and Next.
- Score = the 0-100 matrix total (`rank_skills.py` or the same weights by hand).
  Say where each score came from: listing description, full SKILL.md, scout
  agent, or project memory. Never present scores as more precise than that.
