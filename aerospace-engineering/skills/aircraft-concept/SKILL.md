---
name: aircraft-concept
description: Screen civil aircraft concepts against mission requirements and mass, energy and uncertainty budgets in a desktop study.
---

# Compare civilian aircraft concepts

Last updated: 2026-12-29

Establish the civil use case, payload, mission segments, operating assumptions and target service. Identify the configuration, model version, source dates, evidence quality and exclusions. Ask for the applicable authority and supplied design constraints before discussing regulatory criteria. Work within an offline feasibility study.

1. Define measurable requirements and a comparison baseline. Use the same mission, units, margins and accounting boundary for each concept. Separate values supplied by the owner from estimates and unknowns.
2. Build mass and energy ledgers by subsystem and mission segment. Track installed versus usable capacity and distinguish reserves, losses and contingency so each is counted once. Reconcile subsystem sums with the declared totals. Use energy-balance if metering boundaries differ.
3. Check interfaces and coupling. For example, a packaging change can alter usable payload. Hand off unresolved physical fit to mechanical-design. Vary uncertain drivers together and record where the preferred concept changes or becomes infeasible.
4. Return a trade table, binding constraint, unsupported assumptions and evidence needed to reject each concept. Send only the selected claims to aerospace-verification.

Use [NASA's systems engineering methods](https://www.nasa.gov/reference/systems-engineering-handbook/) for traceability. Keep analytical estimates distinct from qualified evidence. Do not prescribe flight procedures or infer airworthiness, certification or permission to operate.

Use the [worksheet](templates/worksheet.md) for a handoff or check the [worked example](examples/case.md) for a boundary case.

## Chain Rules

Select only the relevant handoff. Return the supporting evidence and any open question to the caller.

- `aerospace-verification`
- `energy-balance`
- `mechanical-design`
