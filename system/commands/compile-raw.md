---
name: compile-raw
description: Compile a scoped queue of previously captured raw sources into canonical knowledge with provenance and contradiction tracking.
argument-hint: "[workspace, raw path, SOURCES.md entry, or Drive artifact URL]"
allowed-tools: [Read, Write, Bash, Glob, AskUserQuestion, Skill]
---

Last updated: 2026-12-29

The existing `allowed-tools` grants remain unchanged. In current Claude Code,
unlisted Drive tools remain subject to the client's normal permission flow.
Discover the connector and obtain any client-required approval; missing or
denied access blocks migration rather than authorizing another route.

Use skills: **brain** and **ingestion**.
Read `skills/brain/references/brain_contract.md`, `skills/brain/references/operational_modes.md`, and `skills/ingestion/references/wiki_compiler.md` before writing.

1. **Resolve one workspace** — Select the explicit target; read root and applicable scoped `AGENTS.md`. Nested instruction files refine scope, rather than creating ambiguous brains.
2. **Read the contract** — Resolve maintained owners, navigation, logs and `SOURCES.md`. Use the selected shell's `raw/` for temporary intake. Confirm the account before any remote operation.
3. **Inventory the queue** — Inspect the scoped local files and source catalog. Use authorized connectors for Slack #raw or Drive. The inventory helper reports only local status metadata. Check uncataloged files separately. Preserve unread originals and record unprocessed, blocked and processed counts by location. Before an authorized Drive migration, apply credential checks, verify the private destination and compare downloaded bytes and SHA256. Retain the original until preservation is verified and removal explicitly authorized.
4. **Extract faithfully** — Use the source-specific ingestion guidance. Keep metadata-only, inaccessible, encrypted, or unsupported sources blocked with an exact reason; never synthesize claims from missing content.
5. **Absorb per source** — Update the nearest canonical owner, preserve evidence and dates, record contradictions or supersessions, and create a new page only for a durable topic. Unique generalized synthesis belongs in knowledge; operations, facts, decisions, and research have their own owners. Mark the catalog entry processed only after its write succeeds; retain the original.
6. **Checkpoint and rebuild** — Rebuild the index and inspect edited pages at bounded intervals. Apply the brain's retention rule to exact processed pointers only.
7. **Report** — Return processed and blocked counts, pages created or updated, contradictions, unresolved decisions, source retention state, and verification evidence.

## Boundary

This command compiles a queued raw corpus. Use `ingest` to capture one new source, with optional immediate compilation of only that source.
