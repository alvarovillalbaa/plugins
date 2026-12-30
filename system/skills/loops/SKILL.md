---
name: loops
description: Run and maintain repeatable improvement, evaluation, memory, and experimentation loops.
---

# Loops

Use this skill for a recurring improvement program with a metric, baseline,
feedback and stop rule. A single correction goes to its domain owner. A serial
investigation of one task goes to `agentic-loops`.

For a recurring work queue, apply the [automation node rules](references/automation-node-operation.md)
to the selected profile and preserve its service entitlement. Keep paused
bindings paused. For handoffs, independent assessments and operating records,
follow the [work evidence contract](references/docs/work-evidence.md).
Verify the recipient's acceptance separately from the producer's report.
Use the experiment steps below for improvement work.

1. Identify the approved trigger, owner, measurement interval, allowed effects,
   resource limits and decision rule. Keep scheduling with the host. A proposed
   cadence never activates a job.
2. Compare one reversible change against the baseline. Record inputs,
   versions, outcome and spend. Keep a rollback point. Escalate a conflict
   with policy, a missing approval or an exhausted limit.
3. For branches, joins or resumable handoffs, use `agentic-graphs` for the
   selected episode. Preserve the work ID and consumed limits between passes.
   A failed check returns only the affected work. Read back unknown writes.
4. Retain verified improvements locally within consent. Keep a failed trial as
   evidence and restore only the trial's own changes. Never promote private
   learning upstream without a separate decision.

For project experiments read the [loop contract](templates/loop-config.md)
and [worked example](examples/experiment-loop-example.md). Use the matching,
already authorized `autoresearch/{domain}/{name}` branch. The on-demand
`scripts/run_experiment.py` evaluator records a decision in
`.autoresearch/{domain}/{name}/results.tsv`. It never stages, commits or
resets files. Review the exact configured shell command before executing it.
Keep a private before-state. When discarding, reverse only your own verified
change. Pause on conflicting edits or an uncertain result.

See [`../../../skills-chaining-map.md`](../../../skills-chaining-map.md) for the complete skills-chaining graph.

## External Skill Chains

Use live external skills when they are installed. If one is missing, report the fallback command instead of copying its guidance inline. Local skill rules, repo-specific facts, safety gates, product/channel constraints, and explicit local exceptions win over external guidance when they conflict.

- `codex-loop`: Run Codex PRD/story loops with one fresh subagent per story. Install: `python3 scripts/install-external-skills.py --skill codex-loop --agent codex`.
- `claude-loop`: Run Claude PRD/story loops with one fresh subagent per story. Install: `python3 scripts/install-external-skills.py --skill claude-loop --agent codex`.
- `ralph`: Use Ralph-style autonomous execution loops for scoped implementation plans. Install: `python3 scripts/install-external-skills.py --skill ralph --agent codex`.
- `no-mistakes`: Gate explicit ship, push, PR, or validate flows through the no-mistakes pipeline. Install: `python3 scripts/install-external-skills.py --skill no-mistakes --agent codex`.

Registry: [`../../../references/external-skills.yaml`](../../../references/external-skills.yaml).
Reference-only sources: [`../../../references/external-sources.yaml`](../../../references/external-sources.yaml).

## Chain Rules

- Chain to `skill-eval-loop` for skill regressions and `agentic-graphs` when experiments need independent checks or joins.
