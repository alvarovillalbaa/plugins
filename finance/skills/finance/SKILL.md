---
name: finance
description: Route company and household budgeting, cash flow, books, taxes, fundraising and financial analysis to the relevant finance workflow.
---

# Finance Router

## Children

- [`expenses`](../expenses/SKILL.md) - Expenses work.
- [`reconciliation`](../reconciliation/SKILL.md) - Reconciliation work.
- [`planning`](../planning/SKILL.md) - Planning work.
- [`taxes`](../taxes/SKILL.md) - Taxes work.
- [`fundraising`](../fundraising/SKILL.md) - Fundraising work.
- [`fiscal-close`](../fiscal-close/SKILL.md) - Fiscal Close work.
- [`quantitative`](../quantitative/SKILL.md) - Quantitative work.
- [`fundamentals`](../fundamentals/SKILL.md) - Fundamentals work.
- [`macro`](../macro/SKILL.md) - Macro work.

## Route

| Request | Use |
| --- | --- |
| expenses requests | [`expenses`](../expenses/SKILL.md) |
| reconciliation requests | [`reconciliation`](../reconciliation/SKILL.md) |
| Operating budget, personal finances, cash flow or runway | [`planning`](../planning/SKILL.md) |
| taxes requests | [`taxes`](../taxes/SKILL.md) |
| Should a company raise capital, when and how much? | [`fundraising`](../fundraising/SKILL.md) |
| fiscal close requests | [`fiscal-close`](../fiscal-close/SKILL.md) |
| Model assumptions, uncertainty or a numerical sensitivity | [`quantitative`](../quantitative/SKILL.md) |
| Assess business quality, statement reliability or unit economics | [`fundamentals`](../fundamentals/SKILL.md) |
| Model operating exposure to rates, prices or currency | [`macro`](../macro/SKILL.md) |
| Screen a security, value it for an investor or assess an investment thesis | [Investment thesis](../../../investing/skills/investment-thesis/SKILL.md) |
| Compare asset allocation, portfolio risk or performance | [Portfolio review](../../../investing/skills/portfolio-review/SKILL.md) |

## Chain Rules

Chain to these skills when the task crosses this skill's boundary:

- `reporting`
- `research`
- `product-marketing`
- `investment-thesis`
- `portfolio-review`

## Operating Rules

- Confirm whose decision is being made. Separate an issuer's financing plan
  from an investor's assessment even when both use the same financial statements.
- For any handoff, include source dates, entity, period, currency, basis,
  formulas, assumptions, uncertainty and unresolved differences. Keep private
  records inside authorized systems. Advice, filings, trades, payments and
  commitments require their own qualified owner and appropriate authorization.
- Preserve local skill rules, repo facts, safety gates, product/channel constraints, and explicit local exceptions over external guidance when they conflict.

## Shared Map

See [`../../../skills-chaining-map.md`](../../../skills-chaining-map.md) for the complete skills-chaining graph.
