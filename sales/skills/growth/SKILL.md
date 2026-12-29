---
name: growth
description: Evaluate commercial expansion, renewal terms and revenue experiments using verified account outcomes. Route adoption and churn diagnosis to Customer Success.
---

# Growth Router

## Children

- [`revenue-ops`](../revenue-ops/SKILL.md) - Revenue Ops work.

## Route

| Request | Use |
| --- | --- |
| revenue ops requests | [`revenue-ops`](../revenue-ops/SKILL.md) |
| Expansion and renewal opportunities | Use `references/customer-growth-playbook.md` after confirming delivered value and the customer's commercial intent. |
| Unmet commitments, adoption, or churn risk | [Customer health](../../../customer-success/skills/customer-health/SKILL.md) owns the diagnosis and recovery plan. Do not treat risk as a sales signal. |
| New account handoff and first value | [Onboarding](../../../customer-success/skills/customer-onboarding/SKILL.md) owns milestones. |

## Chain Rules

Chain to these skills when the task crosses this skill's boundary:

- `go-to-market`
- `sales-pipeline`
- `reporting`
- `product-marketing`
- `product-development`
- `outreach`
- `prospect`
- `research`
- `customer-health`
- `customer-onboarding`

## Operating Rules

- Keep this parent compact; use children for lane-specific execution depth.
- Prefer the child skill's bundled resources when a child owns the request.
- Preserve local skill rules, repo facts, safety gates, product/channel constraints, and explicit local exceptions over external guidance when they conflict.

## Shared Map

See [`../../../skills-chaining-map.md`](../../../skills-chaining-map.md) for the complete skills-chaining graph.
