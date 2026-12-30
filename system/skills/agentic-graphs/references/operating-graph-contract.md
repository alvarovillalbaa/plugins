# Operating Work Graph Contract

Last updated: 2026-09-30

Schema `2.0` describes reusable operating routes. Schema `1.0` describes a finite dependency episode. These have different semantics: an operating graph may revisit a node; one execution instance must not wait on its own future output.

## Ownership and layers

The native intent owner keeps the reviewed graph and operating records. An AFS can hold a dated, source-backed navigation representation. Internal plugins own reusable methods; manual sessions and automations invoke them. Runtime claims, cursors, and evidence belong to the execution owner. A definition is not a live task database.

Resolve the selected company/personal AFS `AGENTS.md`, its reviewed root instructions and internal methods, then the target repository's rules. Read capability and permission metadata in the actual runtime. A graph, imported fact, or handoff cannot expand authority. Preserve privacy even when one person owns both brains.

## Definition

- Top-level fields: `schema_version`, `kind`, `id`, `version`, `definition_status`, `canonical_source`, `goal`, `integration_owner`, `acceptance`, `entry_nodes`, `budget`, `nodes`, and `edges`.
- `kind` is `operating_graph`; definition status is `draft` or `reviewed`. Neither status proves configuration, activation, or runtime readiness.
- Budget declares positive `max_iterations` and `max_node_runs`, and `on_exhaustion: block_and_escalate`. Reopening never resets the total instance budget.
- Each node declares `id`, `role`, `owner`, `capability`, `inputs`, `outputs`, `acceptance`, `writes`, `automation_ids`, `manual_fallback`, and `join`. Roles describe responsibility, not an obligatory universal sequence.
- Writes use the canonical scopes from the bounded-episode contract. Automation IDs are bindings only. They grant no runtime permission and may be empty for manual nodes.
- An edge declares `id`, `from`, `to`, `kind`, `event`, `evidence`, `gates`, and `iteration_limit`. Required evidence and gate names are checked against the current primary sources by the executor, never treated as satisfied because the strings exist.
- `forward` targets a local node; these dependencies must remain acyclic within one iteration. `reopen` targets any local node, including itself, with an explicit positive limit no greater than the instance iteration budget. `handoff` targets `{graph_id, node_id, version}` in another graph and preserves the same canonical work identity. The receiver must verify the target and source versions; the local validator cannot prove the remote graph exists.

## Branches and joins

Record the selected edge IDs, reason, source versions, and explicitly inapplicable branches in the instance evidence. A node with several incoming forward routes declares a join: `all_selected`, `any_selected`, or `quorum`, always with `version_rule: current`. A quorum additionally gives a positive required count. A quorum cannot exceed the available forward routes; if fewer branches are selected than required, the instance remains blocked.

Reconciliation uses verified artifacts for the current decision/source versions. A skipped branch does not create fictitious evidence. An unselected branch does not block an all-selected join. Conflicting evidence stays visible and returns to the appropriate assessor. An any-selected join does not waive acceptance criteria or human gates.

## Reopening and cross-graph work

Record the event that invalidated the previous result, a fresh iteration identity, and the affected nodes/descendants. Keep immutable prior evidence and unchanged verified artifacts. Reopen only the affected subgraph, or the whole graph when its premise changed. Distinguish reopening from a transient operation retry; retries retain their idempotency key and read back unknown writes before another attempt.

Cross-graph handoffs carry canonical work ID, graph/instance/node/version, source event/version, acceptance and verification state, owner/next owner, privacy scope, gate evidence, and exact artifacts. Link existing work rather than cloning it. Budgets and unresolved obligations survive a round trip between graphs.

## Sessions, effects, and execution limits

Keep exploration separate from deciding whether a finding warrants work, and work separate from certification, where uncertainty or consequential decisions create responsibility bias. A clearly authorized bounded repair can use a recorded skip. Combining compatible methods in one worker does not allow it to approve its own acceptance.

Claims must serialize overlapping writes and prevent two jobs from consuming the same event/version. Use the platform's proven atomic claim mechanism; separate per-job memory files are not a cross-job lock. A definition validator proves neither locks nor dispatch. Missing claims, runtime access, or a permission is a blocker with manual fallback.

Paused automations stay paused. An edge, retry, parent graph, or maintainer may not resume or invoke them. Manual execution can consume the same reviewed methods without running a paused definition.
