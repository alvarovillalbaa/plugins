---
name: review
description: Review any deliverable, process or decision against acceptance criteria. Report quality risks and route specialist checks.
---

# Review Router

## Children

- [`grill`](../grill/SKILL.md) - Grill work.

## Route

| Request | Use |
| --- | --- |
| code review requests | [`code-review`](../../../software-engineering/skills/code-review/SKILL.md) |
| design review requests | [`critique`](../../../design/skills/critique/SKILL.md) |
| grill requests | [`grill`](../grill/SKILL.md) |
| documentation drift requests | [`documentation-drift`](../../../system/skills/documentation-drift/SKILL.md) |
| Evaluate a report, operational process, policy, service or physical deliverable | Handle here with the relevant domain owner |

## General quality assurance

1. Identify the exact artifact or process version, user need, applicable
   requirements, tolerances, severity rules and acceptance authority. Ask
   the owner to resolve conflicting requirements before declaring a pass.
2. Map each requirement to a check, expected outcome and evidence source.
   Include a normal case, an edge case and a failure or recovery case.
   For sampled work state population, selection method and coverage limits.
3. Independently compare actual evidence to the criterion. For a report,
   recompute a key figure from the underlying records. For a service, trace a
   request through handoffs and exception handling. For physical work, verify
   inspection evidence and measurement conditions with the qualified owner.
4. Mark each criterion passed, failed, blocked or untested. Record impact,
   evidence, proposed correction and responsible owner. Never average away a
   failed mandatory gate. Reserve certification and formal sign-off for the
   authorized reviewer.
5. After a correction, verify the affected criteria and dependent outputs
   against the new version. Preserve prior evidence and distinguish your own
   retest from independent acceptance. A review request alone grants no edit.

## Chain Rules

Chain to these skills when the task crosses this skill's boundary:

- `quality-assurance`
- `frontend`
- `product-development`
- `prs`
- `code-review`
- `critique`
- `documentation-drift`

## Operating Rules

- Keep this parent compact; use children for lane-specific execution depth.
- Prefer the child skill's bundled resources when a child owns the request.
- Preserve local skill rules, repo facts, safety gates, product/channel constraints, and explicit local exceptions over external guidance when they conflict.

## Shared Map

See [`../../../skills-chaining-map.md`](../../../skills-chaining-map.md) for the complete skills-chaining graph.
