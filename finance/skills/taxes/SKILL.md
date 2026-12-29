---
name: taxes
description: Use for tax document readiness, evidence packaging, tax-year checklists, entity scoping, and filing-prep organization. Child of `finance`.
---

# Taxes

Identify the taxpayer, entity type, jurisdiction, reporting year and
requested preparation scope. Verify current requirements and deadlines
against the appropriate tax authority for that period. Link the official
source and record the date checked.

Use the [document checklist](templates/tax-document-checklist.md) to
reconcile source records with totals. Redact personal identifiers in
summaries. Separate missing documents from questions that require an
accountant or qualified tax adviser. Return a private preparation packet
without submitting forms or making payments.

Return to the [Finance router](../finance/SKILL.md) when the decision changes.

The `scripts/` directory contains the local preparation helpers.

## Chain Rules

- Chain to `reporting`, `research`, `product-marketing` when the task crosses this child's boundary.
- Use repo-local personalization documents for company, product, voice, cloud, QA, or finance facts instead of hardcoding them here.
- Preserve parent safety and approval rules for destructive, security-sensitive, finance-sensitive, or cloud-costly work.

## Shared Map

See [`../../../skills-chaining-map.md`](../../../skills-chaining-map.md) for the complete skills-chaining graph.
