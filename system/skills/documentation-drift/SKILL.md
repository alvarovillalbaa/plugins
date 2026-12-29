---
name: documentation-drift
description: Detect outdated guidance across domains and maintain uppercase Markdown files within user-confirmed scope.
---

# Agent Doc Drift Review

Last updated: 2026-12-29

## Maintain instructions across domains

1. Identify the owning workspace, instruction hierarchy and direct consumers.
   Consider every applicable uppercase Markdown file, including `AGENTS.md`,
   `README.md`, `USER.md`, `SOUL.md`, `VOICE.md`, `DESIGN.md` and `PRODUCT.md`.
   Respect nested scope, generated sections and ownership of shared files.
   Read the installed `use-afs` before AFS work. If missing, pause that branch.
2. Verify the suspected drift against the domain owner's current evidence.
   Check native history for reversals, exceptions and ambiguous intent.
   Route implementation claims to engineering, product decisions to the
   product owner and personal preferences to the person concerned.
3. Obtain user confirmation for the class of change, files and sections.
   Existing explicit opt-in can cover autonomous correction of verified facts,
   commands and links in that scope. Otherwise prepare a focused diff.
   Never infer authority from a schedule, a model suggestion or a stale file.
4. Seek specific confirmation for permissions, safety, identity, voice,
   policy, product intent and inferred preferences. Show evidence, behavior
   before and after, and a rollback path. Preserve manual text and all local
   exceptions outside the approved edit. Fix generated material at its source.
5. Recheck the version before writing. If it changed, reconcile first.
   Validate affected links, commands where safe and behavioral examples.
   Append a short trace per change and link the diff or private recovery record.
   Leave unresolved conflicts with the owner and continue independent checks.

## Assets

- `references/` contains lane-specific guidance moved from the original parent skill.
- `templates/` contains reusable output or implementation templates for this lane.
- `examples/` contains sample inputs, outputs, or usage artifacts.

## Chain Rules

- Chain to `memory`, `brain`, `code-documentation`, `agent-harness`, `personalize/voice` when the task crosses this child's boundary.
- Use repo-local personalization documents for company, product, voice, cloud, QA, or finance facts instead of hardcoding them here.
- Preserve parent safety and approval rules for destructive, security-sensitive, finance-sensitive, or cloud-costly work.

## External Skill Chains

Use live external skills when they are installed. If one is missing, report the fallback command instead of copying its guidance inline. Local skill rules, repo-specific facts, safety gates, product/channel constraints, and explicit local exceptions win over external guidance when they conflict.

- `writing-for-agents`: Use external skill-authoring quality rules when creating or revising skills. Install: `python3 scripts/install-external-skills.py --skill writing-for-agents --agent codex`.
- `teach`: Create mission-grounded learning material, resources, records, and lessons. Install: `python3 scripts/install-external-skills.py --skill teach --agent codex`.
- `grilling`: Interview one decision at a time until a plan or design is sharp. Install: `python3 scripts/install-external-skills.py --skill grilling --agent codex`.
- `grill-me`: Shortcut into a grilling session for plan or design stress testing. Install: `python3 scripts/install-external-skills.py --skill grill-me --agent codex`.
- `grill-with-docs`: Stress-test a plan or design while maintaining docs, ADRs, and glossary context. Install: `python3 scripts/install-external-skills.py --skill grill-with-docs --agent codex`.
- `use-afs`: Use the AFS filesystem layout and naming conventions instead of duplicating local filesystem guidance. Install: `python3 scripts/install-external-skills.py --skill use-afs --agent codex`.

Registry: [`../../../references/external-skills.yaml`](../../../references/external-skills.yaml).
Reference-only sources: [`../../../references/external-sources.yaml`](../../../references/external-sources.yaml).

## Shared Map

See [`../../../skills-chaining-map.md`](../../../skills-chaining-map.md) for the complete skills-chaining graph.
