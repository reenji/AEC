---
name: select
description: Show which installed skills, subagents and tools AEC would use for a task, with scores and an execution order, without changing anything.
argument-hint: "<task description>"
disable-model-invocation: true
---

Task: $ARGUMENTS

Invoke the `aec:adaptive-engineering-core` skill with the Skill tool, passing
the arguments `--select ` followed by the task above, and follow it exactly:
selection only, no edits and no state-changing commands, then print its
Selection Report. If the task above is empty, ask what the task is.
