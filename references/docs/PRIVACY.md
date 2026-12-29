# Privacy And Data Handling

This repository is designed as a local source package for agent skills and
department plugins. It does not transmit data externally by itself.

## Personalization

Personalization must be overlay-only:

- `personalize.local.yml`
- `*.local.yml`
- `.overlays/**`
- `.company/**`
- `.user/**`
- `.generated/**`

Do not commit user, company, customer, credential, local-path, or private
workflow data. Generic placeholders, schemas, templates, examples, and rendering
scripts may go upstream after diff classification.

## Runtime Installs

Keep scope files, project policies, private exports, reconciliation bundles,
receipts, Work Graph checkpoints and automation binding reports private.
The [managed installer](managed-updates.md) saves local plaintext for
recovery. Check file permissions and Git ignore behavior before storing
preferences. A receipt can contain previous versions of managed files.

## Reviewing source moves

The publication check compares both Git revisions with rename detection
disabled. It checks each skill's owner, declared paths and exclusions against
that revision's profile and metadata. A removed file requires verified
historical ownership. Unknown paths, missing records, aliases and unreadable
inputs block the check.

Some instructional files contain placeholder credentials, calls to secret
stores, or patterns for detecting keys. The [example review](../reviewed-example-blobs.json)
binds those decisions to exact SHA-256 file contents and paths. A skill keeps
its relative example path when it changes discipline. The classifier pins
the review file itself. It still checks the repository and owner separately.
Inspect both revisions before accepting an example. Prefer removing misleading
examples. Never approve a real credential or generate approvals from scan
output. Any changed example that still matches requires a fresh review.

Runtime folders such as `~/.codex/skills`, `~/.cursor/skills`,
`~/.openclaw/skills`, and Claude plugin/cache paths are install targets, not
source owners. Trace provenance through `.skillmeta.yml` or a lockfile before
using runtime changes as upstream proposals.

## Tools And MCP

Department `mcp.json` files are source declarations. Any actual tool or MCP
server call is controlled by the runtime configuration and user action. Do not
hardcode secrets in this repo.
