# Experiment contract

Use one private `.autoresearch/<domain>/<name>/` directory per comparable
experiment. Keep the same target, evaluator, metric and data version.

## program.md

- Work ID, owner, authorized branch and exact target
- Hypothesis, observable acceptance criteria and failure conditions
- Evaluator version, reviewed effects, data version and baseline evidence
- Maximum iterations, total elapsed time, cost ceiling and current consumption
- Before-state, recovery method, last result, next hypothesis and stop reason

## config.cfg

```ini
target = relative/path/to/target
evaluate_cmd = python3 evaluate.py
metric = score
metric_direction = higher
```

Use a reviewed shell command that prints exactly one finite number as
`score=1.0`. Set direction to `higher` or `lower`. A changed metric or
evaluator requires separate results and a fresh baseline.

## results.tsv

Use tab-separated columns `candidate`, `metric`, `status`, `description`. Record
the starting SHA-256 digest and measured value as `baseline` before editing.
The runner records `keep`, `discard` or `crash`. Compare strict improvements
against the baseline and prior keeps. Without a baseline the first valid
measurement initializes the comparison and proves no improvement.

## Recovery

Record the initial bytes privately before each permitted edit. On rejection
reverse only the exact trial diff after verifying the current candidate.
Retain pending evidence on conflict. Never use a branch reset for recovery.
