---
name: run
description: Run a task with AEC - pick the skills, execute, validate, report.
argument-hint: "<task>"
disable-model-invocation: true
---

Task: $ARGUMENTS

Invoke the `aec:adaptive-engineering-core` skill with the Skill tool and the
task above as arguments; follow its workflow. Empty task: use the current
request, or ask.
