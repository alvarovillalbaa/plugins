---
name: research
description: Investigate scientific questions, evaluate AI research, track technology developments and synthesize evidence. Route commercial and product questions by decision owner.
---

# Research Router

## Children

- [`market-competitor-research`](../market-competitor-research/SKILL.md) - Market Competitor Research work.

## Route

| Request | Use |
| --- | --- |
| market competitor research requests | [`market-competitor-research`](../market-competitor-research/SKILL.md) |
| diligence vendor research requests | [`diligence-vendor-research`](../../../procurement/skills/diligence-vendor-research/SKILL.md) |
| Customer interviews, product needs or segment hypotheses | [Product discovery](../../../product/skills/discovery/SKILL.md) |
| seo competitor gap requests | [`seo-competitor-gap`](../../../marketing/skills/seo-competitor-gap/SKILL.md) |
| Account enrichment, buyer research or lead qualification | [Sales prospect research](../../../sales/skills/prospect/SKILL.md) |
| Scientific synthesis, a reproducible study or technology intelligence | Handle here |

## Evidence and scientific research

1. Frame the question, decision and date range. Record search terms, inclusion
   criteria, conflicting evidence and sources checked. Trace claims to primary
   material and distinguish independent findings from repeated citations.
2. Before a study, define the hypothesis, competing explanation, unit of
   analysis, baseline, primary outcome, uncertainty measure and stopping rule.
   Record exclusions, permissions, safety constraints and any protocol changes.
3. Use a comparison that isolates the factor of interest. Check selection bias,
   missing observations, confounding and independence. For AI research, freeze
   model revisions, prompts, tools, decoding settings and budgets. Separate
   development and held-out examples. Use [AI evaluations](../../../ai-engineering/skills/ai-evals/SKILL.md)
   for graders, leakage checks and repeat runs.
4. Report effect size, uncertainty, negative results, limitations and the evidence
   that would change the conclusion. Separate exploratory findings from tests
   of the original hypothesis. Label synthetic data and simulations.
5. Record the protocol, input versions, seeds where relevant, commands, results
   and next replication step with the authorized owner. Keep sensitive inputs
   private. Distinguish a proposed method from a completed study.

## Technology intelligence

Date each signal and verify the underlying release, paper, standard or public
artifact. Compare availability, maturity, license, dependencies, cost and
performance on the same task. Distinguish announced capability from a
reproducible result. Recommend an evaluation, monitoring trigger or rejection
with reasons and a review owner. A watchlist does not start a schedule.
Use [the synthesis template](templates/research-synthesis-report.md) for a handoff.

## Chain Rules

Chain to these skills when the task crosses this skill's boundary:

- `reporting`
- `go-to-market`
- `product-development`
- `outreach`
- `diligence-vendor-research`
- `seo-competitor-gap`
- `prospect`
- `discovery`
- `ai-evals`

## Operating Rules

- Keep this parent compact; use children for lane-specific execution depth.
- Prefer the child skill's bundled resources when a child owns the request.
- Preserve local skill rules, repo facts, safety gates, product/channel constraints, and explicit local exceptions over external guidance when they conflict.

## External Skill Chains

Use live external skills when they are installed. If one is missing, report the fallback command instead of copying its guidance inline. Local skill rules, repo-specific facts, safety gates, product/channel constraints, and explicit local exceptions win over external guidance when they conflict.

- `last30days`: Use recent-30-days research guidance when freshness is part of the task. Install: `python3 scripts/install-external-skills.py --skill last30days --agent codex`.
- `browserbase-search`: Use Browserbase search guidance for web discovery tasks. Install: `python3 scripts/install-external-skills.py --skill browserbase-search --agent codex`.
- `browserbase-fetch`: Use Browserbase fetch guidance for web retrieval tasks. Install: `python3 scripts/install-external-skills.py --skill browserbase-fetch --agent codex`.
- `browserbase-company-research`: Use browser-backed company research workflows for account and market context. Install: `python3 scripts/install-external-skills.py --skill browserbase-company-research --agent codex`.
- `browserbase-competitor-analysis`: Use browser-backed competitor analysis workflows for market and SEO comparisons. Install: `python3 scripts/install-external-skills.py --skill browserbase-competitor-analysis --agent codex`.

Registry: [`../../../references/external-skills.yaml`](../../../references/external-skills.yaml).
Reference-only sources: [`../../../references/external-sources.yaml`](../../../references/external-sources.yaml).

## Shared Map

See [`../../../skills-chaining-map.md`](../../../skills-chaining-map.md) for the complete skills-chaining graph.
