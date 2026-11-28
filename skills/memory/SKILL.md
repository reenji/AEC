---
name: memory
description: Show or clear what AEC remembers about this repository (verified commands, past skill selections).
argument-hint: "[show|forget]"
disable-model-invocation: true
---

Action: $ARGUMENTS (default: show)

- show: `python3 -I ${CLAUDE_SKILL_DIR}/../adaptive-engineering-core/scripts/memory.py get --data-dir "${CLAUDE_PLUGIN_DATA}"`
- forget: same script with `forget` instead of `get`.

Relay the output in the user's language in a few lines. Do nothing else.
