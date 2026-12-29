---
name: agentic-graphs
description: Coordinate selected branches, approvals, joins or resumable handoffs in a Work Graph. Validate dependencies and reopen stale work without repeating accepted steps.
---

# Agentic Graphs

Use one controller and one work ID. The host chooses, authorizes and executes
work. This skill supplies a method and offline checks. The Skills Graph lists
possible relationships. Only the current request or reviewed workspace
definition determines which branches to take.

Use the domain skill directly for a single step and a bounded loop for serial
refinement. Multiple references alone do not justify a Work Graph.

For a reusable route, read the [operating graph contract](references/operating-graph-contract.md)
and [schema 2.0 example](templates/operating-work-graph.json). Validate a JSON
representation with `python3 scripts/validate_graph.py <graph.json>`. Check
source parity and cross-graph targets separately. A bounded reopen starts a
new iteration within the same budget. Keep the selected episode acyclic as
described below for schema 1.0. Validation never starts work.

## Select the work

1. Read the current definition, intent owner and source version from the
   approved workspace, such as Notion or an AFS. For a manual request the
   request itself can define the work. Verify installed capabilities and
   policy before using them. Load only relevant inputs.
2. Record the event ID, source version, intended effect and work ID. Link
   retries to the same record. An authorized goal or configured event may wake
   a host. Proactive signals without authority produce proposals. Preserve
   paused jobs and all approval boundaries.
3. Select applicable branches and record each exclusion and why. Express this
   episode as a finite acyclic graph. Each join requires the current versions
   of every selected input. Missing required evidence pauses its consumers.
4. Inherit explicit host limits for attempts, elapsed time and spend. Without
   limits, use one supervised pass with zero spend. Require limits before any
   retry or unattended work. Checkpoint as soon as a limit is reached.

## Build and execute the graph

1. Define the overall outcome, global constraints, integration owner, and final acceptance criteria.
2. Create atomic nodes with one objective, dependencies, acceptance checks and per-criterion results, expected artifacts, canonical write scope, retry limit, and assigned capability.
3. Validate the graph before dispatch. Reject duplicate IDs, self-dependencies, missing dependencies, cycles, noncanonical scope aliases, and simultaneously running nodes with overlapping write scopes.
4. Mark nodes `ready` only when every dependency is complete. Dispatch independent ready nodes in parallel when capacity and risk permit.
5. Give each worker only its node contract and required upstream artifacts. Require a handoff with evidence, changed artifacts, verification, residual risks, and discovered work.
6. Validate each handoff against node acceptance. Require verification evidence and changed artifacts declared by the node, plus explicit residual risks and discovered work. Mark it complete only after every check passes; otherwise retry within budget or mark failed.
7. Add, split, merge, or rewire nodes when new evidence changes the work. Require revision IDs to resolve to graph nodes and back every `replaces` relationship with one revision that adds the replacement and supersedes the old node. Reject replacement cycles and any revision that supersedes a node before an earlier revision introduces it. Revalidate the entire graph after every structural revision.
8. Let the controller resolve merge conflicts, shared interfaces, and final integration. Finish only when all required nodes and global acceptance criteria pass and the integration owner records global verification evidence.

## Coordinate writes and failures

- Serialize nodes whose explicit files, resources, schemas, branches, or external systems overlap. Compare canonical, Unicode-normalized, case-folded scopes so aliases cannot bypass overlap detection.
- Never let a worker broaden its node, mutate upstream contracts, or create downstream work silently; return discoveries to the controller.
- Stop downstream dispatch when an upstream node fails or its artifact becomes stale.
- Preserve stable node IDs across replans when identity is unchanged. Record replacement lineage when splitting or superseding a node.
- Immediately stop dispatch to a revision-superseded node and mark it `superseded`; never leave stale work planned, ready, or running after its replacement becomes authoritative.
- Keep lifecycle states coherent: `planned` graphs contain only planned nodes; a node with passing acceptance and a complete handoff is complete; a fully verified running graph transitions to complete.
- Preserve all ordinary approval boundaries. A graph edge never transfers authority.
- Claim shared effects through the host before writes. Without exclusive
  claims, use serialized supervision or pause the contested work. On an
  unknown outcome read back the authoritative target before retrying.
- Preserve the private handoff in the approved owner record. On resume,
  recheck scope, versions and evidence. Reopen the failed or stale node and
  its affected descendants only. Retain prior attempts and cumulative budget.

## Use bundled resources

- Read [`references/work-graph-contract.md`](references/work-graph-contract.md) for scheduling and lifecycle invariants.
- Start from [`templates/work-graph.json`](templates/work-graph.json), then run `python3 scripts/validate_graph.py <graph.json>`.
- Consult [`examples/release-work-graph.json`](examples/release-work-graph.json) for dependencies, parallel lanes, and integration.
- For resumable work use [the checkpoint protocol](references/checkpoint.md)
  and `python3 scripts/validate_checkpoint.py <checkpoint.json> --previous <last.json>`.
  The checker only replays recorded evidence. It never schedules or claims work.
- Use [`evals/behavioral.jsonl`](evals/behavioral.jsonl) to test cycle detection, replanning, write serialization, and handoff validation.

## Chain Rules

- Chain to `agentic-loops` for one adaptive cycle, `agentic-goals` for a persistent outcome, `council` for deliberation or `multi-agent` for delegation.
- Chain to `loops` for recurring experiments and learning.
