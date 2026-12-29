# Agent Company

<!-- project-family:start -->
> **Project family:** [Agent Infrastructure](https://github.com/alvarovillalbaa#agent-infrastructure) · **Area:** Agent workflows
<!-- project-family:end -->

Install one capability or a complete discipline in your project. The managed
installer combines 21 plugins in a flat `.agents` tree and preserves local
edits across releases. The [quick start](QUICK_START.md) includes commands
and prompts. For an existing installation, start with the
[ownership migration](references/docs/owner-migration.md).

## Active Plugins

| Discipline | Choose it for |
| --- | --- |
| [System](system/) | Agent coordination, Work Graph handoffs, harnesses, goals, knowledge and local learning |
| [Software Engineering](software-engineering/) | Implementation, infrastructure, tests, security, code review and delivery |
| [AI Engineering](ai-engineering/) | Agent architecture, prompts, retrieval, model evaluation, governance and ML pipelines |
| [Hardware Engineering](hardware-engineering/) | Hardware architecture, interfaces and bench verification |
| [Mechanical Engineering](mechanical-engineering/) | Mechanisms, loads, fits and tolerances |
| [Energy Engineering](energy-engineering/) | Energy balances, storage and dispatch |
| [Aerospace Engineering](aerospace-engineering/) | Civil aircraft concepts and verification plans |
| [Product](product/) | Discovery, product strategy, positioning, pricing and experiments |
| [Design](design/) | Interaction, critique, visual systems, games and real-time rendering |
| [Marketing](marketing/) | Demand, search, campaigns, launches, distribution, images and video |
| [Sales](sales/) | Prospecting, qualification, outreach and commercial conversations |
| [Customer Success](customer-success/) | Onboarding, account health and retention risks |
| [Entrepreneurship](entrepreneurship/) | Venture validation, business models and early evidence |
| [Procurement](procurement/) | Sourcing, vendor research and supplier decisions |
| [Finance](finance/) | Expenses, close, budgets, personal finance, runway and fundraising |
| [Investing](investing/) | Investment theses, portfolio exposures and risk |
| [Legal](legal/) | Source-based legal research and contract issue spotting |
| [Productivity](productivity/) | General research, quality reviews, project coordination, meetings and reports |
| [Career](career/) | Role fit and evidence-based applications |
| [Fitness](fitness/) | Training plans and progress reviews |
| [Travel](travel/) | Comparing routes and building itineraries |

## Choose the amount of coordination

Use one skill for a direct task. A loop refines a result against a stopping
condition. For parallel branches, approval gates or resumable handoffs, an
authorized host can use a [Work Graph](references/docs/skills-graphs.md).
Skills supply capabilities. The workspace owns the workflow, its evidence
and permission to act. Inspect a small selection from the source checkout.

```sh
./scripts/plugins graph resolve skill:design/critique --direct
./scripts/plugins graph resolve skill:productivity/research --select skill:sales/prospect
```

## Install

The first-choice installer is this repository's own interactive command. Keep a
source clone, enter the project that should receive the components, and run:

```bash
git clone https://github.com/alvarovillalbaa/plugins.git ~/.local/share/clous-plugins
cd /path/to/your-project
~/.local/share/clous-plugins/scripts/plugins install
```

It installs complete plugins or individual skills, commands, rules, and agents
into one flat project-local tree:

```text
.agents/skills/<skill-name>/
.agents/commands/<command-name>.md
.agents/rules/<rule-name>.md
.agents/agents/<agent-name>.md
```

There are no `.agents/<plugin-name>/` runtime folders. The persistent lock keeps
source provenance, supports idempotent reinstall, and preserves personalization
and local edits through safe merges. If an update cannot merge safely, the
explicit `scripts/plugins reconcile --project <path>` command can export a
provider-neutral base/local/incoming review bundle. It never invokes AI, applies
patches, or changes managed project files. After a human reviews and manually
applies a component resolution, the separate confirmation-gated
`--accept-local <conflict-id>` mode can adopt only its metadata without editing
the target. Managed document blocks instead restore generated content inside
their markers and keep project customization outside. For explicit CI
selectors, update behavior, and secondary methods including `npx skills add`,
Claude/Codex marketplaces, runtime plugin directories, symlinks, and manual
copies, see the
[installation guide](references/docs/INSTALLATION.md).

## LLM And Agent Discovery

- [`llms.txt`](llms.txt): concise LLM-readable repository index
- [`llms-full.txt`](llms-full.txt): complete plugin and component catalog
- [`catalog.json`](catalog.json): machine-readable inventory with canonical source links
- [`context7.json`](context7.json): developer-agent indexing hints
- [`skills-chaining-map.md`](skills-chaining-map.md): human-readable relationship map
- [`component-graph.json`](component-graph.json): complete generated typed relationship graph
- [`references/component-graph.json`](references/component-graph.json): source overlay for explicit cross-element relationships and graph policy
- [`references/docs/REQUIREMENT-COVERAGE.md`](references/docs/REQUIREMENT-COVERAGE.md): requirement-by-requirement implementation and verification map

## Portable Skills And Hooks

See [portable packages and client checks](references/docs/portable-plugins.md)
for Agent Plugins 1.1.0, native marketplaces and individual skill exports.
Use [managed updates](references/docs/managed-updates.md) for private setup,
policy holds, weekly previews and recovery.
 Runtime hooks are explicit skill-owned adapters, not department-plugin root files. Agentic development hook wrappers live under `system/skills/agent-harness/hooks/runtimes/`.

## Source And Runtime Model

This repository is the canonical source for distributed components. Installed
`.agents` folders are managed runtime copies or symlinks. The source plugin is
provenance, not a runtime namespace. Use the first-party command to inspect
relationships and resolve dynamic context, and use `skillctl.py` for source
provenance and upstream-safe contribution flows.

```bash
python3 scripts/skillctl.py structure check --root .
python3 scripts/skillctl.py meta check --root .
./scripts/plugins graph resolve skill:system/auto-improve --direct
./scripts/plugins graph resolve skill:marketing/seo --project /path/to/project --available-only
./scripts/plugins configure --project /path/to/project --set project.name="Atlas"
python3 scripts/skillctl.py trace-origin system/skills/auto-improve
python3 scripts/skillctl.py diff-classify --base HEAD --head HEAD --fail-on-private
```

Run the full structural and bundled behavioral validation before publishing:

```bash
python3 scripts/validate_skills.py .
python3 scripts/audit_agents.py .
python3 scripts/skill_routes.py --check
python3 scripts/component_graph.py build --check
python3 scripts/portable_plugins.py --check
python3 scripts/run_skill_tests.py .
python3 scripts/generate_discovery_catalog.py --check
```

## External Skill Chains

Review the [pinned providers](references/external-skills.yaml) before installing a dependency. The [reading list](references/external-sources.yaml) provides evidence only. A citation cannot install a skill or run code.

Check local availability:

```bash
python3 scripts/check-external-skills.py --offline --all --agent project
```
