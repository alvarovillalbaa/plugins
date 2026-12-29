# Plugin architecture verification

Source baseline [0dbda47](https://github.com/alvarovillalbaa/plugins/commit/0dbda47907240e26de8b741914cb15d32f281da6).
This record describes the review candidate. Compare any later head before integration.
The [migration guide](../../../../references/docs/owner-migration.md) covers
transfers and the [quick start](../../../../QUICK_START.md) covers new installs.

| Inventory | Baseline | Candidate |
| --- | ---: | ---: |
| Plugins | 7 | 21 |
| Skills | 147 | 171 |
| Commands | 49 | 49 |
| Agents | 26 | 38 |
| Plugin rules | 7 | 21 |
| Discovery nodes | 319 | 377 |
| Discovery edges | 1,435 | 2,135 |

## Routing

The [structural cases](../../../../scripts/tests/test_catalog_routes.py) select
the following candidates explicitly. The selected count includes the owner.
Unrestricted discovery reached 224 candidates from each of these four owners.
This comparison measures reachable IDs only. It cannot establish model
routing accuracy, tokens loaded, execution or cost.

| Request | Baseline relationship | Candidate selection | Count |
| --- | --- | --- | ---: |
| Critique one screen | Product owned critique | Design critique alone | 1 |
| Qualify a named account | General research routed to Productivity | Research and Sales prospect | 2 |
| Evaluate a security for investment | No independent investment owner | Finance and investment thesis | 2 |
| Split execution and verify a join | Engineering owned coordination | Agentic development, multi-agent and agentic graphs | 3 |

Every skill supports direct selection. The graph also records 67 pinned
provider skills and 10 read-only sources. The setup preview required no
install. Tests cover a missing optional UI check, a malformed citation and the
conditional AFS requirement. A pinned path identifies a revision. It does
not certify the provider's safety, license or future availability. Social
posts remain unverified leads.

## Local checks

- The bundled runner discovered 453 tests across 35 files. Locally, 452
  passed and one disk-backed test was reserved for CI. Source structure,
  ownership conflicts, metadata, agent coverage, skill validation, JSON,
  the runtime and graph schemas, routes and generated discovery checks passed.
- A temporary project installed and updated all 279 managed components,
  preserved a direct edit and resolved all 797 local Markdown destinations
  checked in the installed skill entry points and support guides on both runs.
- The [update cases](../../../../scripts/tests/test_managed_updates.py) cover
  repeated reinstall, explicit transfers, a clean merge rejected by policy,
  partial reinstall of a held group, independent progress, private restore,
  interrupted writes and receipt rollback. A separate baseline installer
  rehearsal transferred five components and restored 19 changed paths.
- The [replay case](../../../../system/skills/agentic-graphs/references/checkpoint.md)
  preserves an accepted API result, reopens the UI and verifies the join.
  The authorized host remains responsible for durable claims and actual effects.
- Storage tests covered a synthetic adapter and bounded in-memory SQLite.
  Success, a SQL exception, cancellation and interruption closed the owned
  connection and preserved an unrelated one. The hosted trial below used
  a separate disk-backed fixture and measured remaining bytes for each case.
- [Package checks](../../../../references/docs/portable-plugins.md) included
  schema validation, standalone skill exports and isolated native installs
  and updates in Codex and Claude. Vercel Skills copied the graph skill into
  five client layouts. The installed validator ran in each.
- A supervised routing trial chose Investing for a portfolio decision, Sales
  for account qualification, direct editing for a typo and System for a
  resumable join. A separate agent using the standalone export kept current
  API evidence, reopened a stale UI and its join, retained the remaining
  budget and withheld an uncertain notification. These small synthetic
  trials establish behavior in the tested scenarios only.
- The [reviewed policy option](../../../../references/docs/managed-updates.md)
  holds any unseen component version until the owner reviews the candidate
  and its cases. Rewording or changing helper scripts invalidates approval.
  Human review determines meaning and whether the cases pass.

## Before integration

- The [first hosted run](https://github.com/alvarovillalbaa/plugins/actions/runs/52585022309/job/162711539705)
  passed at `c021af5`. SQLite reported zero remaining fixture bytes and
  no fixture directory after success, a SQL exception, cancellation
  and interruption. The unrelated database remained readable.
- The [client jobs](https://github.com/alvarovillalbaa/plugins/actions/runs/52587811867)
  at `5fcd1c8` passed. See the [loading results](../../../../references/docs/portable-plugins.md#disposable-runner-checks-on-29-december-2026)
  for the exact clients, versions and limits.
- Compare overlapping AFS changes with the current source. Preserve existing
  local work and re-run the checks on the final revision.
- Review the workflow filters and their coverage test separately. The
  original path lists miss renamed and new disciplines. Check publication
  targets before expanding push triggers.
- The [source review](../../../../references/docs/PRIVACY.md#reviewing-source-moves)
  checked 29 existing files containing credential-like examples. The
  reviewed hashes cover full file contents. Both endpoints still require
  independent verification, including removed paths and old owner policies.
  No filesystem metadata moves are part of the change.
- Check candidate availability in each host before applying qualified name
  changes. Keep local evidence private. No scheduler, marketplace or deployment
  was activated by these checks.

## Reproduce from the source root

```sh
python3 scripts/skill_routes.py --check
python3 scripts/component_graph.py build --check
python3 scripts/generate_discovery_catalog.py --check
python3 scripts/skillctl.py structure check --root .
python3 scripts/skillctl.py meta check --root . --require-all
python3 scripts/skillctl.py conflicts check --root .
python3 scripts/validate_skills.py .
python3 scripts/audit_agents.py .
bash scripts/validate-json.sh .
python3 scripts/run_skill_tests.py .
python3 scripts/portable_plugins.py --check
python3 scripts/install-external-skills.py --all --agent project --dry-run
git diff --check
```
