---
name: inventory
description: List installed skills and subagents by source, unreadable sources, and risk-flagged lines.
argument-hint: "[keywords]"
disable-model-invocation: true
---

Keywords (optional): $ARGUMENTS

Run (read-only; add `--query "<keywords>" --top 25`, safely quoted, only if keywords were given):

    python3 -I ${CLAUDE_SKILL_DIR}/../adaptive-engineering-core/scripts/discover_skills.py --brief

Answer in the user's language, compactly:
1. Stack, then coverage; name every NOT VERIFIED source (unreadable is not empty).
2. Skills and subagents grouped by source: name and a few-word purpose; with
   keywords, only the matches. Mention the excluded-ecosystem count.
3. Each risk flag: `skill - flag - file:line` plus a verdict from the quoted
   line (harmless example / needs review). Open a file only if the quote is unclear.
Never install, enable, run or change anything.
