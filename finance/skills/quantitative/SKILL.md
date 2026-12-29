---
name: quantitative
description: Use for quantitative finance analysis, modeling, scenario sensitivity, statistical analysis, and structured numerical decision support. Child of `finance`.
---

# Quantitative Analysis

Define the question, horizon, input units, cash flow timing, data cutoff
and decision threshold. Trace each assumption to a source or label it as
a scenario. Keep assumptions, calculations and outputs separate.

Use the [methods guide](references/quantitative-methods.md) to choose a model.
Compare with a simple baseline. Check signs, units, missing values, correlated
drivers and boundary cases. Backtest forecasts on later observations where
available. Report sensitivity, uncertainty and failure conditions alongside
the calculation.

Return calculations to the requesting owner. [Portfolio review](../../../investing/skills/portfolio-review/SKILL.md)
owns asset allocation, portfolio risk interpretation and comparisons against
a mandate. Avoid inferring investment instructions from numerical results.

Return to the [Finance router](../finance/SKILL.md) when the decision changes.

## Chain Rules

- `portfolio-review`

- Chain to `reporting`, `research`, `product-marketing` when the task crosses this child's boundary.
- Use repo-local personalization documents for company, product, voice, cloud, QA, or finance facts instead of hardcoding them here.
- Preserve parent safety and approval rules for destructive, security-sensitive, finance-sensitive, or cloud-costly work.

## Shared Map

See [`../../../skills-chaining-map.md`](../../../skills-chaining-map.md) for the complete skills-chaining graph.
