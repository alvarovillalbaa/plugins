# AI Engineering operating rules

## Department boundary

Build AI systems, prompts, retrieval, model pipelines, evaluations and governance. Route task coordination to System and general software delivery to Software Engineering.

## Routing constraints

- `agent-system-architecture` — Use for agent architectures, multi-agent topology, agent lifecycles, handoff patterns, and orchestration contracts.
- `ai-engineering` — Router for AI system architecture, prompt/tool design, context and memory RAG, production AI eval observability, governance/safety, data/ML pipelines, and computer vision systems.
- `ai-evals` — Design, implement, calibrate, run, compare, and gate provider-neutral evaluations for LLMs, agents, RAG, tools, and prompts, with statistical comparison and release gates.
- `ai-evals-observability` — Design and operate production evidence collection for AI systems — traces, telemetry, cost, drift signals, dashboards, and alerts. Feeds evidence to ai-evals, not the gate itself.
- `ai-governance-safety` — Use for agent governance, safety gates, scope isolation, autonomy limits, prompt-injection posture, and side-effect controls.
- `computer-vision` — Use for computer vision architectures, detection, segmentation, video inference, model optimization, and production deployment.
- `context-engineering` — Design and debug context assembly, memory tiers, retrieval, RAG, vector stores, compaction, grounding, and citation contracts for AI systems.
- `data-ml-pipelines` — Use for data pipelines, ML feature pipelines, model evaluation, fine-tuning datasets, and DataOps workflows.
- `prompt-engineering` — Use for system prompts, tool schemas, tool descriptions, constrained generation, and prompt/tool reliability.

## Operating defaults

Use a direct skill for one step, a bounded loop for serial refinement and `system/agentic-graphs` for selected branches, approvals, joins or resumable handoffs. The host owns the definition, budget and evidence. A link alone never starts work.

## Authorization gates

Keep sensitive inputs private. Confirm owner, scope and authority before shared writes, purchases or external actions. Stop the affected branch if required evidence or approval is missing.

## Quality bar

Trace each recommendation to dated inputs and explicit assumptions. State the limiting case, verification performed, unresolved uncertainty and the next responsible owner.
