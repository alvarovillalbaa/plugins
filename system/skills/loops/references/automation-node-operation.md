# Automation node operation

Use this method in manual sessions and scheduled bindings. Read the selected
context root's `AGENTS.md`, reviewed `OPERATIONS.md`, and the exact scoped
contract before selecting installed domain skills. Instructions live in the
plugins; source identities, approved permissions, target profiles, and privacy
belong to the context owner. The execution binding supplies cadence and model.

Select one eligible target/profile per session. Check current primary evidence,
owner rules, acceptance criteria, human gates, environment, and available tools.
An empty verified queue returns `no_action_needed`; an unknown source or missing
approval is a blocker. Never make sample records to populate a queue.

For a consolidated queue, preserve each input profile's service entitlement.
Read its original cadence and last accepted service from native evidence. Serve
the most overdue eligible profile relative to its entitlement, break ties by
oldest unresolved event and stable profile ID, and rotate equal candidates.
Give every continuously eligible profile its reserved service before spending
surplus capacity. Keep cap-deferred events pending and preserve independent
source cursors, idempotency keys, permissions, and evidence destinations. An
unchanged intentional blocker is not an eligible retry.

Do not claim a shared lock from separate automation memories. When the runtime
does not expose a proven atomic cross-job claim, overlapping mutations require
one serialized manual session and a durable owner acceptance record. Scheduled
sessions may assess and prepare evidence but must stop before such a mutation.
Unknown writes require exact readback before replay; retain the same event key.

Discovery records evidence without choosing implementation. Assessment challenges
the finding and alternatives. Work produces the authorized artifact. Independent
review accepts or reopens it; an author's second self-review is insufficient.
Delivery proof, useful outcomes, and lifecycle updates are separate decisions.
Fold compatible preparation methods when another session would add no useful
independence. Keep interviews interactive: prepare unanswered questions in the
decision record, then conduct a manual interview when the founder is present.

Apply the reviewed Work Graph's selected routes, current-version joins, partial
or whole-graph reopening, cross-graph identity, privacy, gates, and total budgets.
Defaults for new definitions are three iterations, three times the node count
in node runs, and thirty minutes per session. Changed source evidence invalidates
dependent acceptance; skipped branches supply no evidence. A readiness record
does not dispatch another job, activate a binding, or change lifecycle state.

Persist inspected sources, decisions, artifact versions, checks, blocked access,
and next owner in the canonical evidence destination. Only the designated native
field writer applies an accepted transition. Report `Blocker fingerprint:` and
`State changed:` for changed blockers, and use app-managed memory persistence
for execution state. End with verified `Durable output path(s):`, or an exact
`No durable output created:` limitation. Never equate local work, merge, release,
delivery, and measured outcome.
