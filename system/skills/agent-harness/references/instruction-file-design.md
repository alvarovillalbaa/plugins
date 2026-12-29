# Instruction File Design

Last updated: 2026-12-29

Use this reference for repo-local `AGENTS.md`, `CLAUDE.md`, rules, and harness maps. Use external skill `writing-for-agents` for skill authoring quality, skill splitting, descriptions, progressive disclosure, and context-load methodology.

## Local owner boundary

- This file owns where repo instructions live, how they route to local docs, and how harness validation checks them.
- `writing-for-agents` owns how to write or prune reusable `SKILL.md` files.
- Keep repo-specific paths, commands, invariants, and ownership rules local.
- Replace generic skill-writing doctrine with installable external-skill references.

If the optional skill is missing, preview its pinned source before an approved installation.

```sh
python3 scripts/install-external-skills.py --skill writing-for-agents --agent codex --dry-run
```

## Maintain uppercase files by scope

Apply this review to every existing uppercase Markdown file, including
`AGENTS.md`, `README.md`, `TESTS.md`, `PRODUCT.md`, `USER.md` and `VOICE.md`.
Use ownership and content to choose an action. A filename never grants access.

1. Establish the exact workspace and owner, including symlinks, generated
   sections and nested instructions. Read the current diff and history for
   ambiguous changes, reversals or conflicting guidance. Use a private,
   redacted before-state when the owner has no revision history.
2. Obtain user confirmation for the file, section and type of edit. Standing
   opt-in can cover recurring, reversible factual repairs. Within that scope
   update links, verified commands and paths autonomously. Preserve local prose
   and user edits. Fix generated content in its source.
3. Show a proposed diff with evidence for changes to authority, safety,
   identity, voice, intent, or inferred preferences. Require explicit review
   of the behavior change even under routine maintenance consent.
4. Verify the corrected command or link and check the smallest affected
   workflow. Compare the resulting diff with the approved scope. Record the
   changed sections, evidence and recovery reference. Revert only your own
   change if validation fails and no concurrent edit would be lost.

For example, an approved setup section may receive a tested replacement
command. The same run must leave an inferred change of product direction in
the owner's review queue.

## AGENTS.md as the repo map

Root `AGENTS.md` should be short enough to stay always-loaded and concrete enough to prevent wrong first moves.

Include:

- the repo objective in one paragraph
- instruction hierarchy and required local skills
- commands agents must know before touching code
- pointers to architecture, testing, CI, product context, and runbooks
- Always / Ask / Never boundaries that are truly repo-wide

Exclude:

- framework tutorials
- full architecture manuals
- complete command inventories
- skill-writing guidance
- long examples that belong in subsystem docs or references

For large repos, add subsystem `AGENTS.md` files next to high-risk code. Each subsystem guide should state the interface, invariants, anti-patterns, debug path, and specialized skills to load.

## CLAUDE.md and Cursor rules

Use these as environment-specific entrypoints, not duplicate handbooks.

- Point to the same canonical repo docs as `AGENTS.md`.
- Keep tool-specific command syntax local only when the tool actually differs.
- Put reusable operating rules in shared docs, then link from each entrypoint.
- Avoid copying `SKILL.md` content into rule files; reference the skill by path or name.

## Rules vs Procedures

Keep rule files declarative and procedure files operational.

| File type | Owns |
| --- | --- |
| rules | always/never constraints, security boundaries, style preferences |
| procedures | step-by-step workflows, runbooks, debug paths |
| skills | task-specific recipes and external installable methodology |

When a local rule grows into a reusable task recipe, evaluate whether it belongs in a local skill. If so, use `writing-for-agents` before creating or rewriting the skill.

## Validation

Add lightweight checks when possible:

- referenced files exist
- root and subsystem instruction files link to canonical docs
- stale links are reported before release
- high-risk directories have an instruction owner
- local skills named in instruction files still exist

Instruction files should help agents load the right local context quickly. External skill methodology should stay external unless it encodes a repo-specific rule.
