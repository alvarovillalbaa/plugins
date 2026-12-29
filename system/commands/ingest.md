---
name: ingest
description: Catalog one local or external source, verify any authorized Drive transfer and optionally compile readable evidence into maintained pages.
argument-hint: "[URL, tweet ID, file path, or paste raw text]"
allowed-tools: [Read, Write, Bash, WebFetch, AskUserQuestion, Skill]
---

Last updated: 2026-12-29

The `allowed-tools` field retains its existing built-in pre-approvals. In current
Claude Code, unlisted connector tools still use the client's normal permission
flow; this command grants no automatic Drive permission. Discover the connector
and obtain any client-required approval before using it. A missing or denied
capability blocks preservation; never bypass the client or account boundary.

Use skill: **brain** — `skills/brain/SKILL.md`. Route source-specific extraction through `skills/ingestion/SKILL.md`.
Also read:
- `skills/brain/references/brain_contract.md` for the active brain boundary and folder mapping.
- `skills/ingestion/references/ingest_sources.md` for source-specific fetch and parse instructions.

## Steps

1. **Confirm the brain boundary**

   Select the requested workspace; read root and applicable scoped `AGENTS.md`,
   indexes, and owner pages. Nested instructions do not create competing roots.
   Resolve ownership and the intended destination. Use the workspace's `raw/`
   for temporary material that may be shared there. Keep external originals in
   place and record a stable source link. For Drive preservation, verify the
   account and destination first. Missing access blocks that transfer. Never
   substitute a repository copy for a denied remote operation.

2. **Classify the source**

   Detect what was provided:
   - Twitter/X URL or tweet ID → use `xurl` per the ingest_sources playbook
   - YouTube URL → use `yt-dlp --skip-download --write-auto-sub`
   - LinkedIn URL → use `defuddle` or `agent-browser`
   - Any other web URL → use `defuddle parse <URL> --md`
   - Local file path (`.pdf`, `.md`, `.txt`, `.srt`, `.vtt`, `.json`, `.csv`, image, archive, office file) → use the matching source rule
   - Pasted raw text → capture in temporary staging, then follow the approved retention route

3. **Fetch or extract the content**

   Use the appropriate tool from `skills/ingestion/references/ingest_sources.md`. If the tool is unavailable, fall back to the next option in that section and note the fallback used.

   Check originals and derived captures for credentials and secrets before any
   external upload, including local files, archives and pasted payloads. Inspect
   archive members without executing them; if content cannot be inspected,
   keep it blocked. Credentials must remain ephemeral under the root contract.
   Do not upload a flagged original or silently redact it and call the result
   unchanged. Retain the local source and report a sanitized blocker.

   If the source yields only metadata, a preview, a login wall, deleted media, unsupported binary data, or unreadable text, save or update the raw entry with `status: blocked` and `blocked_reason`. Do not promote it to canonical knowledge.

4. **Preserve and catalog**

   For a Drive transfer, preserve the original and extracted content with the authorized Drive
   connector. Verify the uploaded bytes by remote download and SHA256 before
   removing an explicitly migrated original. Record stable artifact URL, member
   path, size, checksum, and reading status in `SOURCES.md`. For local intake or
   Slack #raw, record the relative path or accessible permalink and status.
   Never commit a temporary path, restricted content or signed URL. Extraction
   metadata uses:
   ```
   source: <type>
   url: <original URL or ID>
   fetched: YYYY-MM-DD
   status: unprocessed
   ```

5. **Immediate compile (optional)**

   If the user wants the content compiled now rather than queued:
   - Read `AGENTS.md` to learn the workspace's structure.
   - Run the ingest mode from `references/operational_modes.md`.
   - Update the existing owner: unique generalized synthesis belongs in
     `knowledge/`; facts, decisions, repo procedures, and research use their
     appropriate maintained surfaces. Copied source summaries stay source material.
   - Refresh `INDEX.md` and the current dated log or local equivalent.
   - Mark the source catalog entry `status: processed` after successful writes;
     retain the original in its approved location.

6. **Report**

   Tell the user:
   - What was fetched and from where.
   - The source location, preservation status and catalog entry.
   - If compiled: which canonical pages were created or updated and what contradictions or open threads were found.
   - If blocked: which source could not be extracted and the exact reason.
   - If queued: confirm the file is ready for the next `compile-raw` pass.

## Boundary

This command captures one new source. Use `compile-raw` for a queue or corpus of sources already present in the raw layer.
