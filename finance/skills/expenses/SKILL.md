---
name: expenses
description: Use for expense operations, bill monitoring, receipt intake, categorization, recurring bill calendars, and spend alerts. Child of `finance`.
---

# Expense Bill Ops

For each authorized receipt or transaction, capture date, vendor, currency,
amount, tax treatment if documented and source. Check duplicate invoices,
refunds, recurring bills, pending charges and internal transfers before
grouping spend. Mark unresolved classifications for review.

Compare the period with a comparable budget and explain the largest
variances. Use the [expense report](templates/expense-ops-report.md).
Flag due dates and missing approvals without initiating a payment.

Return to the [Finance router](../finance/SKILL.md) when the decision changes.

## Chain Rules

- Chain to `reporting`, `research`, `product-marketing` when the task crosses this child's boundary.
- Use repo-local personalization documents for company, product, voice, cloud, QA, or finance facts instead of hardcoding them here.
- Preserve parent safety and approval rules for destructive, security-sensitive, finance-sensitive, or cloud-costly work.

## Shared Map

See [`../../../skills-chaining-map.md`](../../../skills-chaining-map.md) for the complete skills-chaining graph.
