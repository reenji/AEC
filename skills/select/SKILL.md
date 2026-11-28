---
name: select
description: Show which skills AEC would use for a task, with scores and order, without changing anything.
argument-hint: "<task>"
disable-model-invocation: true
---

Task: $ARGUMENTS

Invoke the `aec:adaptive-engineering-core` skill with the Skill tool and the
arguments `--select ` plus the task above; follow it (selection only, no edits).
If the task is empty, ask for it.
