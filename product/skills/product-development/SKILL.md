---
name: product-development
description: Router for product strategy, discovery, PRDs, experiments, and user stories.
---

# Product Development Router

## Children

- [`strategy`](../strategy/SKILL.md) - Strategy work.
- [`discovery`](../discovery/SKILL.md) - Discovery work.
- [`prds`](../prds/SKILL.md) - Prds work.
- [`experiments`](../experiments/SKILL.md) - Experiments work.
- [`user-stories`](../user-stories/SKILL.md) - User Stories work.

## Route

| Request | Use |
| --- | --- |
| Decide where to invest limited product capacity | [`strategy`](../strategy/SKILL.md) |
| Validate a need or investigate a new invention | [`discovery`](../discovery/SKILL.md) |
| Specify an outcome, scope and acceptance criteria | [`prds`](../prds/SKILL.md) |
| Test a risky assumption against a baseline | [`experiments`](../experiments/SKILL.md) |
| Break an approved outcome into testable slices | [`user-stories`](../user-stories/SKILL.md) |

## Project management

- For one small change, confirm its owner and acceptance check. For larger
  work, map deliverables to owners, prerequisites, milestones, capacity,
  decision dates and evidence. Mark critical dependencies and uncertain dates.
- Link parallel work to the same approved specification and version. On a
  change, identify affected milestones, stale acceptance evidence and trade-offs.
  Keep approved scope intact until the owner accepts the revision.
- Report delivered, verified and blocked items separately. Link acceptance
  evidence, residual risk and the next decision. Name who owns the handoff.

## Chain Rules

- `design`

Chain to these skills when the task crosses this skill's boundary:

- `product-marketing`
- `frontend/onboarding-flows`
- `quality-assurance/testing`
- `quality-assurance`
- `code-documentation`
- `reporting`

## Operating Rules

- Keep this parent compact; use children for lane-specific execution depth.
- Prefer the child skill's bundled resources when a child owns the request.
- Preserve local skill rules, repo facts, safety gates, product/channel constraints, and explicit local exceptions over external guidance when they conflict.
- Treat specs as product contracts driven manually or from external systems. Keep them focused on user outcomes, scope, acceptance criteria, and success metrics.
- Include technical hints only when they prevent a known implementation mistake; send detailed architecture and test design to `agentic-development` and `quality-assurance`.

## Shared Map

See [`../../../skills-chaining-map.md`](../../../skills-chaining-map.md) for the complete skills-chaining graph.
