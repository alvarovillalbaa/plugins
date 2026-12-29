---
name: storage-dispatch
description: Simulate battery schedules, peak shaving and tariff scenarios under power, energy and reserve constraints.
---

# Compare storage dispatch strategies

Last updated: 2026-12-29

Start with a verified interval balance or ask energy-balance to reconcile the inputs. Define location, tariff dates, demand windows, source of forecasts, efficiencies, degradation assumptions and usable capacity. The [System Advisor Model dispatch guide](https://samrepo.nlr.gov/help/battery_dispatch_fom.html) illustrates how limits affect schedules.

1. Compare a no-storage baseline, a simple feasible rule and the candidate on identical data. Keep perfect-foresight results separate from decisions made with the forecasts available at each step.
2. Use nonnegative grid-side charge and discharge power. In a simple model without self-discharge, update stored kWh by adding charge kW times hours times charge efficiency, then subtracting discharge kW times hours divided by discharge efficiency. Use separate one-way efficiencies in the interval (0, 1]. Avoid counting losses twice.
3. Check every interval for simultaneous charging and discharging, energy bounds, reserve, power, import and export constraints. Track curtailed energy and unmet demand explicitly. Match the terminal inventory or disclose and value the difference.
4. Reprice the actual billing windows. Separate energy, demand and fixed charges from wear assumptions. Use quantitative for sensitivity to rates or degradation. Stress a forecast miss and a capacity reduction.

Return feasible schedules, interval violations and what drives any savings. Keep the work offline. No controller writes, installation advice or unverified savings claims.

Use the [worksheet](templates/worksheet.md) for a handoff or check the [worked example](examples/case.md) for a boundary case.

## Chain Rules

Select only the relevant handoff. Return the supporting evidence and any open question to the caller.

- `energy-balance`
- `quantitative`
