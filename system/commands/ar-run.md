---
name: ar:run
description: Evaluate one authorized experiment change against its baseline and report a reversible keep or discard decision.
argument-hint: "[domain/experiment-name]"
allowed-tools: [Agent, Read, Bash, Skill]
---

Run one iteration of an autoresearch experiment.

Use skill: **loops** — `skills/loops/SKILL.md`.

## Steps

1. **Validate** — confirm `.autoresearch/{domain}/{name}/config.cfg` exists. If no argument, list available experiments from `.autoresearch/`.

2. Verify the current branch matches `autoresearch/{domain}/{name}`. If it
   differs, stop. Check the target, baseline, remaining budget, exact
   evaluator and scope. Preserve the private before-state before editing.

3. **Spawn experiment-runner** agent (`agents/experiment-runner.md`) with the experiment path as context.

4. **Runner gate** — the agent must call:
   ```bash
   python3 system/skills/loops/scripts/run_experiment.py --experiment {domain}/{name} --single --timeout-seconds {remaining_seconds} --description "<one change>"
   ```
   The runner evaluates the candidate and records a decision only. For a
   rejected or crashed trial, reverse only the exact authorized edit if the
   target is unchanged since evaluation. Otherwise preserve it for review.

5. **Report** — after the agent completes one iteration, show:
   - Result: KEEP / DISCARD / CRASH
   - Metric value and delta from best
   - Candidate digest, recovery status and evidence reference
   - Suggestion for next run

To run autonomously in a loop: `/ar:loop {domain}/{name}`

## Boundary

This command runs exactly one configured experiment iteration; it does not create the experiment or start an unattended loop.
