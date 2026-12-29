# Architecture

Choose a [plugin](../../README.md#active-plugins) for a discipline that can be
installed independently. Add a skill for a distinct trigger, outcome and
acceptance test. Include a near miss to check routing. Keep examples and deep
methods with their owner. Reuse shared methods through conditional links.

## Where decisions live

| Question | Authority |
| --- | --- |
| Which skill owns this work? | Plugin profile, skill instructions and [generated catalog](../../catalog.json) |
| What else might help? | Children and Chain Rules, [external routes](../../skills-chaining-map.md), [typed graph policy](../component-graph.json) |
| What is selected and authorized? | Current request or workspace Work Graph and the host's scope and budget |
| What can a new agent resume? | [Versioned evidence and checkpoint](skills-graphs.md) in the authorized workspace |
| Which changes can be installed? | Reviewed release, [managed policy checks and merge](managed-updates.md) or the selected client contract |

Use Software Engineering to build software, AI Engineering to build AI systems
and System to coordinate work in any domain. Give each decision one owner.
[Ownership migration](owner-migration.md) covers the split and review steps.

## Department plugin contract

Each department is its own portable plugin surface for Claude, Codex, and Cursor.

```text
department/
├── plugin.json
├── .claude-plugin/plugin.json
├── .codex-plugin/plugin.json
├── .cursor-plugin/plugin.json
├── TEAM.md
├── profile.yaml
├── mcp.json
├── skills/
├── agents/
├── commands/
└── rules/
```

## Responsibilities

- **Company root**: company narrative, marketplace catalog, shared references, shared scripts, install guidance
- **Department plugin**: runtime-specific install surface plus the department's own skills, agents, commands, rules, MCP declaration, and metadata
- **Skills**: smallest portable capability unit; skill-owned `scripts/`, `references/`, `templates/`, and `examples/` live inside each skill folder
- **Commands**: stable end-to-end workflows
- **Agents**: generalized orchestrators for multi-step or cross-artifact work; every plugin skill has at least one same-plugin agent route, with overlap and handoff rules defined in [`agents.md`](agents.md)
- **Root scripts**: shared repo tooling such as validation, installs, provenance, and external-skill checks
- **Hooks**: registered lifecycle configuration. Claude plugin hooks use
  `<department>/hooks/hooks.json`; skill-scoped hook registrations use
  `SKILL.md` frontmatter. Their executable handlers live in `scripts/`.

See [`hooks-and-scripts.md`](hooks-and-scripts.md) for the required boundary and
cross-runtime fallback rule.

## Platform implications

Build [portable distribution packages](portable-plugins.md) separately from
the authoring tree. A standard client can load skills without extensions.

- **Portable project runtime (preferred)**: materialize complete plugins or
  selected components into `.agents/{skills,commands,rules,agents}` with the
  first-party interactive installer.
- **Claude**: the root marketplace remains available when Claude's namespaced
  plugin/cache model is preferable.
- **Codex and Cursor** use separate exports with `--marketplace codex` or
  `--marketplace cursor`. Codex 0.177.4 rejected mixed manifest layouts.
  Use the managed installer for durable project installs in `.agents`.
- **Agent company**: clone the whole repository to preserve source teams,
  departments, cross-functional coordination, and safe update provenance.

## Installed runtime contract

Plugin boundaries organize source ownership but do not partition installed
components. The project runtime is flat:

```text
.agents/
├── skills/<name>/
├── commands/<name>.md
├── rules/<name>.md
├── agents/<name>.md
├── .plugin-lock.json
├── registry.json
├── component-graph.json
└── runtime-contract.json
```

See [`INSTALLATION.md`](INSTALLATION.md) for collision and update semantics and
[`runtime-context.md`](runtime-context.md) for inherited personalization,
invocation variables, and cycle-safe recursive chaining.

## Validation

```bash
python3 scripts/skillctl.py structure check --root .
python3 scripts/skillctl.py meta check --root . --require-all
python3 scripts/skillctl.py conflicts check --root .
python3 scripts/validate_skills.py .
python3 scripts/audit_hooks_scripts.py .
python3 scripts/audit_commands.py .
python3 scripts/audit_agents.py .
```
