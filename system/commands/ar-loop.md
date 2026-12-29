---
name: ar:loop
description: Run a bounded series of metric experiments under one shared budget and preserve verification and recovery evidence.
argument-hint: "[domain/experiment-name] [--max-iterations N] [--max-minutes N]"
allowed-tools: [Agent, Read, Bash, Skill]
---

Use skill: **loops** — `skills/loops/SKILL.md`.

## Steps

1. Confirm the experiment, matching branch, baseline, authorized evaluator,
   permitted target and acceptance criteria. Read the host's approval and
   the program's remaining iteration, time and spend limits. Apply whichever
   is stricter. Without finite bounds, propose a single supervised `ar:run`.
2. Record one deadline and the starting counters. Give `experiment-runner`
   the target, evaluator, current evidence and remaining limits. Follow
   `ar:run` once per hypothesis. Debit attempts including failures. Preserve
   the private before-state and never replay an uncertain effect.
3. At each decision, check scope, current evidence, remaining limits and
   rollback status. Stop on acceptance, cancellation, a blocker, crash,
   exhausted budget or repeated lack of progress. Continue only after a
   verified keep or a confirmed reversal of the previous trial.
4. Save the work ID, best candidate, evidence, spent limits and next
   action. For branches or approvals, hand them to `agentic-graphs`.
   Inspect a paused run with `ar:status`. Only the host can authorize resumption.

## Boundary

This command repeats one configured metric experiment. It never schedules
another run, switches branches, commits or publishes. Use `ar:run` for one
iteration, `dev-loop` for task convergence and `harness-loop` for harness work.
