---
name: energy-balance
description: Reconcile electricity generation, consumption, losses and stored energy across meters or simulated intervals.
---

# Reconcile an energy balance

Last updated: 2026-12-29

Draw the accounting boundary, meter directions and conversion points. Mark whether readings represent interval averages, instantaneous samples, cumulative counters or energy totals. Record the time zone, coverage, units, sign convention and any resampling. See [EIA's electricity units guide](https://www.eia.gov/energyexplained/electricity/measuring-electricity.php).

1. Convert average power in kilowatts to kilowatt-hours by multiplying by the actual elapsed hours. Difference cumulative readings only within a continuous counter segment. Investigate resets, daylight-saving transitions, gaps and duplicated timestamps. Keep missing intervals visible.
2. For each aligned interval, calculate imports plus generation minus exports, end use, losses and the increase in stored energy. Count each flow once. If storage is outside the boundary, treat its metered exchange as a boundary flow instead.
3. Compare the signed residual and sum of absolute residuals to the documented meter uncertainty or agreed tolerance. Examine the largest discrepancies by interval. Never classify an unexplained difference as a measured loss.
4. Reconcile totals to an independent bill or model output. Publish coverage, imputation assumptions, sensitivity and unresolved residuals. Use storage-dispatch for scheduling alternatives and reporting for recurring summaries.

Keep scenarios clearly distinct from site observations. Do not write to meters or control equipment.

Use the [worksheet](templates/worksheet.md) for a handoff or check the [worked example](examples/case.md) for a boundary case.

## Chain Rules

Select only the relevant handoff. Return the supporting evidence and any open question to the caller.

- `storage-dispatch`
- `reporting`
