---
name: diligence-vendor-research
description: Assess supplier viability, product fit and operational risks for a buyer before purchase, renewal or integration.
---

# Diligence Vendor Research

Start with the buyer's intended use, service criticality, data sensitivity,
jurisdiction, budget owner and mandatory controls. Verify the contracting
entity, product edition, service location and relevant subcontractors.

1. Use the [diligence checklist](references/diligence.md) to compare dated
   supplier claims with contract terms, independent references and test
   evidence. Check each report's scope, exclusions and current validity.
2. Examine operational continuity, support commitments, service history,
   concentration, financial viability, switching costs and exit terms.
   Ask for evidence of data portability and recovery. Flag unverified claims.
3. Rank risks by exposure and reversibility. For each unresolved requirement,
   give a mitigation, accountable owner, evidence request and deadline. Keep
   mandatory gaps open regardless of price or weighted score.
4. Recommend proceeding, setting conditions, holding or declining. Identify
   the approval still needed and a renewal review trigger. Never contact
   suppliers, share bids, sign, order or make payments without authorization.

## Chain Rules

Use sourcing to compare bids, contract review for obligations, security for
defensive control evidence and fundamentals for financial statement analysis.

- `sourcing`
- `contract-review`
- `security`
- `fundamentals`

## External Skill Chains

Use live external skills when they are installed. If one is missing, report the fallback command instead of copying its guidance inline. Local skill rules, repo-specific facts, safety gates, product/channel constraints, and explicit local exceptions win over external guidance when they conflict.

- `last30days`: Use recent-30-days research guidance when freshness is part of the task. Install: `python3 scripts/install-external-skills.py --skill last30days --agent codex`.
- `browserbase-company-research`: Use browser-backed company research workflows for account and market context. Install: `python3 scripts/install-external-skills.py --skill browserbase-company-research --agent codex`.
- `browserbase-search`: Use Browserbase search guidance for web discovery tasks. Install: `python3 scripts/install-external-skills.py --skill browserbase-search --agent codex`.
- `browserbase-fetch`: Use Browserbase fetch guidance for web retrieval tasks. Install: `python3 scripts/install-external-skills.py --skill browserbase-fetch --agent codex`.

Registry: [`../../../references/external-skills.yaml`](../../../references/external-skills.yaml).
Reference-only sources: [`../../../references/external-sources.yaml`](../../../references/external-sources.yaml).

## Shared Map

See [`../../../skills-chaining-map.md`](../../../skills-chaining-map.md) for the complete skills-chaining graph.
