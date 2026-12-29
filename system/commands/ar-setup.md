---
name: ar:setup
description: Create and validate the configuration for one metric-driven autoresearch experiment.
argument-hint: "[domain/experiment-name] [--target PATH] [--eval CMD] [--metric NAME] [--direction lower|higher]"
allowed-tools: [Read, Write, Bash, AskUserQuestion, Skill]
---

Use skill: **loops** — `skills/loops/SKILL.md`.

1. **Resolve the experiment** — Gather a portable slug, one target, objective, constraints, evaluation command, metric name and direction, time budget, and project- or user-scoped storage choice.
2. **Validate prerequisites** — Require a version-controlled project for keep/discard behavior, an existing target, and an evaluator that prints the named numeric metric. Do not initialize or commit a repository unless the user explicitly requests it.
3. **Create state** — Use `.autoresearch/<domain>/<name>/` for the project runner. A user-only store needs a compatible host. Preserve existing experiments and keep private state out of version control.
4. **Write the contract** — Create `program.md` with objective, constraints, strategy, total time, spend and iteration limits. Use the loops skill's `templates/loop-config.md` for `config.cfg` and the results ledger. Confirm the exact evaluator and its effects before running it.
5. **Protect generated output** — Add only experiment result and log patterns to the nearest applicable ignore file. Preserve existing ignore rules.
6. **Test once** — Within the approved limits, run the evaluator, confirm exactly one finite metric and record the unchanged target digest and metric as a `baseline` row. Resolve unexpected effects before proceeding.
7. **Deliver** — Report the experiment path, verified evaluation command, baseline, metric direction, constraints, and the exact `ar:run` or `ar:loop` invocation.

## Boundary

This command creates experiment state only. Use `ar:run` for one iteration, `ar:loop` for repeated iterations, and `ar:status` for read-only inspection.
