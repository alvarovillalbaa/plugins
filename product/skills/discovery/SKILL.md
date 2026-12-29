---
name: discovery
description: >-
  Customer discovery, qualitative interviews, theme/pain synthesis, JTBD,
  opportunity mapping, and RICE/ICE/WSJF prioritization. Child of
  `product-development`.
---

# Discovery Prioritization

This child skill owns customer discovery, qualitative research, interviews, theme and pain synthesis, ICP learning, JTBD, opportunity mapping, prioritization, and assumption testing.

## Use When

- The request is primarily about customer discovery, JTBD, opportunity mapping, RICE/ICE/WSJF prioritization, and assumption testing.
- The parent router [`../product-development/SKILL.md`](../product-development/SKILL.md) selects this child.
- The work needs this lane's references, scripts, examples, or templates.
- Use this skill to learn which users share a problem. For named accounts,
  enrichment, lead qualification or a ranked queue, use [Sales prospect research](../../../sales/skills/prospect/SKILL.md).

## Discovery and invention

1. Define the user, situation and observable unmet need. Review existing
   decisions, support evidence and contrary cases before asking for new input.
   Draft neutral questions about the last real occurrence. Obtain permission
   before contacting or recording anyone.
2. Record the observed workaround, frequency, impact, switching cost and sample
   limitations. Separate what someone did from what they said they would do.
   Look for a plausible alternative explanation.
3. For invention, express the constraint as a measurable function. Compare the
   current approach, an adaptation from a neighboring field and a different
   mechanism. Search earlier work and record the closest match, its limits and
   the unproven difference. Refer novelty and rights questions to qualified
   counsel before disclosure. Keep trade secrets in approved stores.
4. Choose the smallest safe comparison that could disprove the proposed
   advantage. Name its baseline, success threshold, failure condition and owner.
   Hand off a problem statement, evidence, options and unresolved risks.
   Leave a hypothesis open when the sample or comparison is insufficient.

## Assets

- `references/` contains lane-specific guidance moved from the original parent skill.
- `scripts/` contains executable helpers owned by this lane.
- `templates/` contains reusable output or implementation templates for this lane.
- `examples/` contains sample inputs, outputs, or usage artifacts.

Use [interview methods](references/customer-research.md) for individual
experiences and [ICP research](references/icp-research.md) for segment
hypotheses. Pass approved segment criteria to Sales without raw interview data.

## Chain Rules

- Chain to `product-marketing`, `frontend/onboarding-flows`, `quality-assurance/testing`, `reporting`, `go-to-market`, `outreach`, `prospect` when the task crosses this child's boundary.
- Use repo-local personalization documents for company, product, voice, cloud, QA, or finance facts instead of hardcoding them here.
- Preserve parent safety and approval rules for destructive, security-sensitive, finance-sensitive, or cloud-costly work.

## External Skill Chains

- `last30days`: Use recent-30-days research guidance when freshness matters. Install: `python3 scripts/install-external-skills.py --skill last30days --agent codex`.
- `browserbase-company-research`: Use browser-backed company research for account and market context. Install: `python3 scripts/install-external-skills.py --skill browserbase-company-research --agent codex`.
- `browserbase-search`: Use Browserbase search for web discovery. Install: `python3 scripts/install-external-skills.py --skill browserbase-search --agent codex`.
- `browserbase-fetch`: Use Browserbase fetch for web retrieval. Install: `python3 scripts/install-external-skills.py --skill browserbase-fetch --agent codex`.

Registry: [`../../../references/external-skills.yaml`](../../../references/external-skills.yaml).

## Shared Map

See [`../../../skills-chaining-map.md`](../../../skills-chaining-map.md) for the complete skills-chaining graph.
