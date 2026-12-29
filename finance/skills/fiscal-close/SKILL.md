---
name: fiscal-close
description: Use for month-end close calendars, owners, blockers, dependencies, close dashboards, T+ cadences, and accelerated close work. Child of `finance`.
---

# Month End Close

Confirm entity, cutoff, applicable close policy, materiality and responsible
approvers. Build the [close sequence](references/close-management.md)
around source completeness, subledger reconciliation, draft adjustments,
review and sign-off.

Track each dependency, due date, evidence link and blocker. Compare the
draft statements with source totals. Flag open exceptions for the accountable
reviewer. Preserve the audit trail before any authorized correction.
Never finalize books or mark a period closed without verified sign-off.

Return to the [Finance router](../finance/SKILL.md) when the decision changes.

## Chain Rules

- Chain to `reporting`, `research`, `product-marketing` when the task crosses this child's boundary.
- Use repo-local personalization documents for company, product, voice, cloud, QA, or finance facts instead of hardcoding them here.
- Preserve parent safety and approval rules for destructive, security-sensitive, finance-sensitive, or cloud-costly work.

## Shared Map

See [`../../../skills-chaining-map.md`](../../../skills-chaining-map.md) for the complete skills-chaining graph.
