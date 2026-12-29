# Skills Graphs and Work Graphs

Use the [component graph](../../component-graph.json) to find relevant
capabilities. Use the reviewed workspace definition to decide which work to
perform. The same skill can support a manual request, a goal, or a scheduled
workflow across many disciplines.

| Decision | Owner | Record |
| --- | --- | --- |
| What can help? | Component author | Conditional references to skills, commands, agents, rules and sources |
| What work should happen? | User or workflow owner | Current request or versioned definition in the owning workspace, such as Notion or an AFS |
| What may run now? | Authorized host | Trigger, exact scope, available capabilities, claims, limits and approvals |
| What passed? | Node owner and integration reviewer | Private evidence, source versions, accepted outputs and remaining work |

## Choose the smallest method

1. For a one-step change, load only the owning skill. A typo correction
   needs no orchestration.
2. For serial refinement, use [a bounded loop](../../system/skills/agentic-loops/SKILL.md).
   Keep the same measurable outcome and cumulative limits. A recurring
   experiment belongs to [loops](../../system/skills/loops/SKILL.md).
3. Use [agentic-graphs](../../system/skills/agentic-graphs/SKILL.md) when
   branches, joins, approvals or resumable handoffs matter. A single host
   can execute the selected work sequentially. An explicit [goal](../../system/skills/agentic-goals/SKILL.md)
   can span episodes without granting extra authority.

The [managed runtime rule](../agent-runtime-rule.md) applies to every
installed component. Traverse relevant candidate links breadth first, once
per node, without an arbitrary depth limit. Report cycles. A reference grants
neither installation nor execution. Clients without the managed rule can use
the same method manually. Never assume a native host loads other plugins.

## Bind a workflow

Read the current definition, user scope and target instructions. Record a
stable work ID, versioned event, owner, desired result, acceptance checks,
available methods, write scopes, gates and remaining limits. Select branches
by their conditions. Describe exclusions. Keep required missing capabilities
as blockers on their dependent work. Continue unrelated work when safe.

For example, a supplier review may select commercial terms and delivery
reliability, exclude a software compatibility check for a physical purchase,
and join both reports before a purchase recommendation. A changed quote
invalidates the terms and recommendation. Preserve the still-current delivery
evidence. The recommendation itself never places an order.

Serialize overlapping writes. Use the native owner for event claims and
effect deduplication. Reconcile unknown outcomes before retry. A paused
binding stays paused. A proactive signal creates a proposal unless an
existing policy authorizes the exact action. Without explicit limits, allow
one supervised pass with no spend. Require limits for retries and unattended
work. This package starts no schedules and supplies no durable lock.

## Hand off and resume

Keep private state with the owner. Link a redacted checkpoint from approved
repository documentation or an authorized workspace record where appropriate.
Include the work ID, source versions, selected branches, decisions and
exclusions, evidence references, effects, consumed limits, outstanding
approvals, next owner and next action. Follow the workspace's AFS rules for
placement and history.

On resume, compare accepted versions with current sources. Reopen stale
results and affected descendants only. Retain prior attempts and charge all
retries to the original budget. Require every selected input to be current
before the integration owner verifies the result. For an offline example and
the validation boundary, see [checkpoint replay](../../system/skills/agentic-graphs/references/checkpoint.md).
