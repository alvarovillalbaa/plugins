# Evaluate a synthetic title-length rule

The goal is to reduce titles over a fixed limit without losing key terms.
The fixture is a local copy. No publishing or traffic measurement is involved.

1. With an approved `autoresearch/marketing/titles` branch already selected,
   prepare the [loop contract](../templates/loop-config.md) in
   `.autoresearch/marketing/titles/`. Set a two-trial, 90-second, zero-cost
   limit. Review the evaluator for side effects.
2. Record the target digest and the evaluator's initial count of overlong
   titles as a baseline. Preserve the current file privately. Try one shorter
   pattern. Verify key terms independently.

```ini
target = titles.txt
evaluate_cmd = python3 count_long_titles.py
metric = overlong
metric_direction = lower
```

3. With 60 seconds remaining in this example, run from the project root.

```sh
python3 system/skills/loops/scripts/run_experiment.py \
  --experiment marketing/titles --single --timeout-seconds 60 \
  --description "Remove duplicate category suffix"
```

4. If the count falls from four to two and all key terms remain, record
   the provisional keep. If a later trial removes a required term, reject it
   even if the metric improves. Restore only that trial's verified edit and
   start a fresh comparison if the prior ledger can no longer be trusted.
   Report the remaining two cases and the consumed budget.
