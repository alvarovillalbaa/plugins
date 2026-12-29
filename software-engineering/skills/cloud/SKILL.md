---
name: cloud
description: Route infrastructure, infrastructure as code, cloud resources, deployments, incidents, provider operations, architecture and migrations.
---

# Cloud Router

Last updated: 2026-12-29

## Infrastructure decisions

Identify the account, environment, state owner, service objectives and failure
domains. Compare versioned infrastructure as code with approved read-only
inventory and change history. Explain drift before proposing reconciliation.
Trace network, identity, data, compute and storage dependencies. Include
backups, restore evidence, capacity, observability and ongoing cost.

Route architecture choices to `cloud-architecture`, inventory to `resources`
and runner configuration to `cicd`. For database tests prefer approved
ephemeral runners with bounded storage and verified teardown. Check for
persistent disks on self-hosted runners. Document the expected diff, cost,
rollback and health checks before any authorized change. Discovery grants no
permission to provision, deploy, alter access, delete resources or incur cost.

## Children

- [`resources`](../resources/SKILL.md) - Resources work.
- [`cicd`](../cicd/SKILL.md) - Cicd work.
- [`cloud-incidents`](../cloud-incidents/SKILL.md) - Cloud Incidents work.
- [`aws-ops`](../aws-ops/SKILL.md) - Aws Ops work.
- [`azure-ops`](../azure-ops/SKILL.md) - Azure Ops work.
- [`gcp-ops`](../gcp-ops/SKILL.md) - Gcp Ops work.
- [`paas-ops`](../paas-ops/SKILL.md) - Vercel, Heroku, and Railway platform ops.
- [`cloud-architecture`](../cloud-architecture/SKILL.md) - Cloud Architecture, multi-cloud, and migration work.

## Route

| Request | Use |
| --- | --- |
| resources requests | [`resources`](../resources/SKILL.md) |
| cicd requests | [`cicd`](../cicd/SKILL.md) |
| cloud incidents requests | [`cloud-incidents`](../cloud-incidents/SKILL.md) |
| aws ops requests | [`aws-ops`](../aws-ops/SKILL.md) |
| azure ops requests | [`azure-ops`](../azure-ops/SKILL.md) |
| gcp ops requests | [`gcp-ops`](../gcp-ops/SKILL.md) |
| vercel, heroku, or railway requests | [`paas-ops`](../paas-ops/SKILL.md) |
| cloud architecture, multi-cloud, or migration requests | [`cloud-architecture`](../cloud-architecture/SKILL.md) |

## Chain Rules

Chain to these skills when the task crosses this skill's boundary:

- `quality-assurance`
- `agentic-development/release-landing`
- `backend`
- `ai-engineering`
- `pentest`

## Operating Rules

- Keep this parent compact; use children for lane-specific execution depth.
- Prefer the child skill's bundled resources when a child owns the request.
- Preserve local skill rules, repo facts, safety gates, product/channel constraints, and explicit local exceptions over external guidance when they conflict.

## External Skill Chains

- `browserbase-browser`: Use only for an approved browser session. Check provider setup documentation separately. Setup after review: `python3 scripts/install-external-skills.py --skill browserbase-browser --agent project`.

Use live external skills when they are installed. If one is missing, report the fallback command instead of copying its guidance inline. Local skill rules, repo-specific facts, safety gates, product/channel constraints, and explicit local exceptions win over external guidance when they conflict.

- `clous-remote-mcp-integration`: Use Clous-owned remote MCP integration guidance for tool-server integrations. Install: `python3 scripts/install-external-skills.py --skill clous-remote-mcp-integration --agent codex`.
- `clous-platform-operation`: Use Clous-owned platform operation guidance for runtime and workspace operations. Install: `python3 scripts/install-external-skills.py --skill clous-platform-operation --agent codex`.
- `clous-mcp-use`: Use Clous-owned MCP usage guidance for connected tool workflows. Install: `python3 scripts/install-external-skills.py --skill clous-mcp-use --agent codex`.

Registry: [`../../../references/external-skills.yaml`](../../../references/external-skills.yaml).
Reference-only sources: [`../../../references/external-sources.yaml`](../../../references/external-sources.yaml).

## Shared Map

See [`../../../skills-chaining-map.md`](../../../skills-chaining-map.md) for the complete skills-chaining graph.
