---
name: reconciliation
description: Use for bank reconciliation, GL/subledger tie-outs, receipt matching, variance explanation, and evidence tracking. Child of `finance`.
---

# Reconciliation

Confirm the account scope, period, opening balance, currency and authoritative
sources. Match unique references first. Review amount and date candidates
for duplicate, partial, aggregate, fee or currency effects before pairing them.

Use the [reconciliation playbook](references/reconciliation-playbook.md).
Show the closing bridge, unmatched items, supporting evidence and owner
for each unresolved difference. Never force a match or post a balancing
adjustment to hide a discrepancy.

Return to the [Finance router](../finance/SKILL.md) when the decision changes.

## Chain Rules

- Chain to `reporting`, `research`, `product-marketing` when the task crosses this child's boundary.
- Use repo-local personalization documents for company, product, voice, cloud, QA, or finance facts instead of hardcoding them here.
- Preserve parent safety and approval rules for destructive, security-sensitive, finance-sensitive, or cloud-costly work.

## Shared Map

See [`../../../skills-chaining-map.md`](../../../skills-chaining-map.md) for the complete skills-chaining graph.
