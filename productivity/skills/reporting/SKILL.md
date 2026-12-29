---
name: reporting
description: Produce business intelligence, project and operations reports, dashboards, and evidence summaries from authorized sources.
---

# Reporting

## Route

| Request | Use |
| --- | --- |
| content audit requests | [`content-audit`](../../../marketing/skills/content-audit/SKILL.md) |
| Business metrics, recurring reports and delivery reviews | Handle here |
| Pentest findings, evidence packaging, severity calibration, remediation guidance, or disclosure communication | Handle directly with this skill |

## Business intelligence

1. Identify the audience, decision, baseline and comparison window. Define
   the metric owner, numerator, denominator, unit, currency, time zone,
   observation level, eligible population and exclusion rules.
2. Check permissions, refresh time, source versions and prior snapshots.
   Validate keys, duplicate rows, missing records, late events and join
   cardinality. Reconcile totals to the system of record. Separate open
   periods, missing data and actual zeroes.
3. Compare equivalent periods or cohorts. Explain changes in volume, mix and
   rates separately. For a rate use total eligible events over total eligible
   opportunities. Show counts as well as percentages. Check whether definitions
   or collection changes explain the result before proposing a cause.
4. Lead with the decision or exception. Include confidence, source links,
   cutoff, owner, next action and review date. Provide a reproducible query
   or calculation and disclose unavailable sources. Apply privacy controls to
   small groups. Obtain approval before sharing or scheduling distribution.

## Operations and project reporting

Reconcile opening backlog plus arrivals and reopened work minus completions
and withdrawals against ending backlog. Explain transfers and corrections.
Compare age, cycle time, capacity, service commitments and rework by stage.
Trace the bottleneck to one observed handoff and propose a reversible test.
For project reviews, compare promised and accepted milestones with the same
scope version. Show dependencies, blocked owners, mitigation, forecast range
and the next decision. Keep source records intact until a change is authorized.

## Pentest Reporting Workflow

1. Confirm the signed engagement scope, affected targets, dates, and audience.
2. Inventory stored evidence and run `scripts/check_pentest_evidence.sh` before drafting.
3. Calibrate severity consistently and distinguish verified impact from plausible risk.
4. Use `templates/full-pentest-report.md` or `scripts/pentest_report_generator.py` for a complete report structure.
5. Include reproduction steps, evidence handles, affected assets, remediation, retest status, and responsible-disclosure constraints.
6. Never invent evidence or silently omit missing proof; label unsupported or unevaluated claims explicitly.

## Chain Rules

Chain to these skills when the task crosses this skill's boundary:

- `research`
- `finance`
- `product-development`
- `pentest`
- `content-audit`

## Operating Rules

- Use only the checks needed for the decision. For recurring work, preserve
  approved snapshots and record source changes before comparing runs.
- Preserve local skill rules, repo facts, safety gates, product/channel constraints, and explicit local exceptions over external guidance when they conflict.

## Shared Map

See [`../../../skills-chaining-map.md`](../../../skills-chaining-map.md) for the complete skills-chaining graph.
