---
name: run
description: Run a task with AEC - select the best skills for it, then plan, execute, validate and report.
argument-hint: "<task description>"
disable-model-invocation: true
---

Task: $ARGUMENTS

Invoke the `aec:adaptive-engineering-core` skill with the Skill tool, passing
the task above as its arguments, and follow its full workflow. If the task
above is empty, use the user's current request; if there is none, ask.
