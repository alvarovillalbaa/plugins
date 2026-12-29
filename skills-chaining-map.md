# Skills Graph

Edit external routes here and maintain internal ownership and handoffs in each skill’s Children and Chain Rules sections. Run `python3 scripts/skill_routes.py` to refresh the internal table. Link directly to current owners.

Use a single skill for a direct action. Choose a bounded loop for serial refinement. For approvals, joins or resumable handoffs use the [Work Graph contract](references/docs/skills-graphs.md). The host selects and authorizes work. Discovery never dispatches it.

## Rules

- Parent skills remain compact routers.
- Child skills contain lane-specific assets and execution depth.
- `Children` means ownership. Route-only delegation belongs in `Chains To`.
- `parent/child` notation is valid only when the child is owned by that parent in this map.
- Include supporting assets only when useful. Load the selected branch on demand.
- Local skill rules, repo facts, safety gates, product/channel constraints, and explicit local exceptions win over external guidance when they conflict.
- `alvarovillalbaa/plugins` is the canonical upstream source. Runtime installs, caches, rendered overlays, and local personalization files are not source owners.
- Engineering and product-spec work should chain to `quality-assurance` and `code-documentation` by default unless the task is explicitly read-only, trivial, or the user forbids tests/docs.
- Prefer hard cuts over compatibility residue: no backfills, compatibility shims, backward-compat aliases, facade layers, or routing files unless the user explicitly opts into a temporary production-migration path.
- Treat wrong data payload shapes as producer bugs. Do not hide them with frontend normalization or payload transformations; fix the canonical owner and reject invalid shapes at the boundary.
- Product specs are manually driven or externally driven product contracts. Keep them focused on user outcomes, scope, success criteria, and acceptance; include only small technical hints needed to prevent obvious implementation mistakes.
- For UI work, defer Fluid Functionalism details to the `fluid-functionalism` reference source; keep local skills focused on repo, product, and channel constraints.

## External Chains

Review provider pins in [`references/external-skills.yaml`](references/external-skills.yaml) before setup. Citations in [`references/external-sources.yaml`](references/external-sources.yaml) can only supply evidence. The graph records the action, condition and missing-skill behavior. Only AFS work requires `use-afs`. A missing optional skill skips that check with a reason.

| Internal skill | External skills |
| --- | --- |
| `agentic-development` | `codex-loop`, `claude-loop`, `ralph`, `no-mistakes`, `how-to-ralph-wiggum`, `ralph-playbook`, `clous-agent-runs`, `clous-platform-operation` |
| `agent-harness` | `codex-loop`, `claude-loop`, `ralph`, `no-mistakes`, `writing-for-agents`, `use-afs`, `clous-agent-runs` |
| `multi-agent` | `codex-loop`, `claude-loop`, `ralph`, `clous-agent-runs` |
| `agentic-loops` | `codex-loop`, `claude-loop`, `ralph`, `clous-agent-runs` |
| `agentic-graphs` | `clous-agent-runs` |
| `agentic-goals` | `codex-loop`, `claude-loop`, `clous-agent-runs` |
| `release-landing` | `codex-loop`, `claude-loop`, `ralph`, `no-mistakes`, `clous-sdk-release` |
| `loops` | `codex-loop`, `claude-loop`, `ralph`, `no-mistakes` |
| `prds` | `codex-loop`, `claude-loop`, `ralph-prd`, `ralph-playbook` |
| `user-stories` | `codex-loop`, `claude-loop`, `ralph-prd`, `ralph-playbook` |
| `quality-assurance` | `deslop`, `thermo-nuclear-code-quality-review`, `no-mistakes`, `improve`, `browserbase-ui-test` |
| `ai-evals` | `open-evals` |
| `code-review` | `deslop`, `thermo-nuclear-code-quality-review`, `no-mistakes`, `improve` |
| `prs` | `deslop`, `thermo-nuclear-code-quality-review`, `no-mistakes`, `improve` |
| `tech-debt` | `deslop`, `thermo-nuclear-code-quality-review`, `improve`, `codebase-design`, `improve-codebase-architecture`, `grill-with-docs`, `tdd` |
| `testing` | `deslop`, `thermo-nuclear-code-quality-review`, `no-mistakes`, `improve`, `codebase-design`, `improve-codebase-architecture`, `grill-with-docs`, `tdd` |
| `simplify` | `deslop` |
| `flake` | `deslop`, `thermo-nuclear-code-quality-review`, `no-mistakes`, `improve` |
| `architecture` | `codebase-design`, `improve-codebase-architecture`, `grill-with-docs`, `tdd` |
| `backend` | `clous-a2a-integration`, `clous-api-integration`, `clous-api-use`, `clous-oauth-integration`, `clous-webhook-integration`, `clous-webhook-operations`, `browserbase-browser-to-api` |
| `apis` | `clous-a2a-integration`, `clous-api-integration`, `clous-api-use`, `clous-oauth-integration`, `clous-webhook-integration`, `clous-webhook-operations`, `browserbase-browser-to-api` |
| `cloud` | `clous-remote-mcp-integration`, `clous-platform-operation`, `clous-mcp-use`, `browserbase-browser` |
| `cicd` | `clous-cli-integration`, `clous-cli-use`, `clous-sdk-release`, `browserbase-browser` |
| `prompt-engineering` | `browserbase-webmcp-gen`, `browserbase-functions`, `clous-mcp-use`, `skill-authoring-guide` |
| `context-engineering` | `clous-knowledge-retrieval`, `use-afs` |
| `ai-engineering` | `browserbase-agent-experience`, `browserbase-webmcp-gen`, `browserbase-functions`, `clous-agent-runs` |
| `frontend` | `hallmark`, `taste-skill`, `impeccable`, `emil-design-eng`, `userinterface-wiki`, `transitions-dev`, `animate-text`, `browserbase-browser`, `browserbase-safe-browser`, `fluid-functionalism`, `deslop-ui` |
| `frontend-e2e` | `browserbase-ui-test`, `browserbase-browser`, `browserbase-browser-trace`, `browserbase-autobrowse`, `browserbase-safe-browser`, `browserbase-browser-to-api`, `browserbase-cookie-sync`, `browserbase-browser-use-to-stagehand` |
| `accessibility` | `userinterface-wiki`, `browserbase-ui-test`, `hallmark` |
| `performance` | `userinterface-wiki`, `improve-animations`, `transitions-dev`, `browserbase-browser-trace` |
| `onboarding-flows` | `hallmark`, `taste-skill`, `userinterface-wiki`, `browserbase-ui-test` |
| `design` | `hallmark`, `taste-skill`, `impeccable`, `emil-design-eng`, `userinterface-wiki`, `fluid-functionalism` |
| `direction` | `hallmark`, `taste-skill`, `impeccable`, `fluid-functionalism` |
| `critique` | `hallmark`, `improve-animations`, `userinterface-wiki`, `impeccable`, `deslop-ui` |
| `taste` | `hallmark`, `taste-skill`, `impeccable`, `fluid-functionalism` |
| `polish` | `hallmark`, `impeccable`, `emil-design-eng`, `improve-animations`, `deslop-ui`, `taste-skill` |
| `design-systems` | `hallmark`, `userinterface-wiki`, `impeccable`, `emil-design-eng` |
| `visualization` | `hallmark`, `visual-explainer`, `frontend-slides`, `userinterface-wiki` |
| `images` | `hallmark`, `visual-explainer`, `taste-skill` |
| `slides` | `hallmark`, `frontend-slides`, `visual-explainer` |
| `video` | `hyperframes`, `remotion`, `manim-video`, `animate-text`, `transitions-dev`, `improve-animations` |
| `content` | `unslop`, `stop-slop` |
| `coursify` | `teach`, `frontend-slides`, `visual-explainer`, `manim-video`, `animate-text` |
| `humanizing` | `unslop`, `stop-slop` |
| `copywrite` | `unslop`, `stop-slop` |
| `geo` | `unslop`, `stop-slop`, `llm-seo` |
| `outreach` | `unslop`, `stop-slop` |
| `voice` | `unslop`, `stop-slop` |
| `x-posts` | `unslop`, `stop-slop` |
| `x-articles` | `unslop`, `stop-slop` |
| `linkedin-posts` | `unslop`, `stop-slop` |
| `linkedin-articles` | `unslop`, `stop-slop` |
| `communication-style` | `unslop`, `stop-slop`, `ste-standard` |
| `code-documentation` | `unslop`, `stop-slop`, `writing-for-agents`, `teach`, `grilling`, `grill-me`, `grill-with-docs`, `visual-explainer`, `use-afs`, `ste-standard` |
| `auto-improve` | `writing-for-agents`, `teach`, `use-afs` |
| `plugins-management` | `writing-for-agents`, `teach`, `grilling`, `grill-me`, `grill-with-docs`, `use-afs`, `agent-plugins-spec`, `skill-authoring-guide`, `prompt-guide-lead` |
| `skill-eval-loop` | `writing-for-agents`, `teach`, `grilling`, `grill-me`, `grill-with-docs`, `use-afs` |
| `documentation-drift` | `writing-for-agents`, `teach`, `grilling`, `grill-me`, `grill-with-docs`, `use-afs` |
| `knowledge-base` | `writing-for-agents`, `teach`, `grilling`, `grill-me`, `grill-with-docs`, `use-afs`, `clous-knowledge-retrieval`, `vafs-use` |
| `brain` | `writing-for-agents`, `teach`, `grilling`, `grill-me`, `grill-with-docs`, `use-afs`, `clous-knowledge-retrieval`, `vafs-use` |
| `ingestion` | `writing-for-agents`, `teach`, `grilling`, `grill-me`, `grill-with-docs`, `use-afs`, `clous-knowledge-retrieval` |
| `memory` | `use-afs`, `writing-for-agents`, `teach` |
| `learning` | `teach`, `writing-for-agents` |
| `lessons` | `teach`, `writing-for-agents` |
| `improve-me` | `office-hours`, `grilling` |
| `roast-me` | `grill-me`, `grilling` |
| `my-performance` | `office-hours` |
| `research` | `last30days`, `browserbase-search`, `browserbase-fetch`, `browserbase-company-research`, `browserbase-competitor-analysis` |
| `market-competitor-research` | `last30days`, `browserbase-competitor-analysis`, `browserbase-search`, `browserbase-fetch` |
| `discovery` | `last30days`, `browserbase-company-research`, `browserbase-search`, `browserbase-fetch` |
| `prospect` | `last30days`, `browserbase-company-research`, `browserbase-event-prospecting`, `browserbase-search`, `browserbase-fetch` |
| `seo-competitor-gap` | `browserbase-search`, `browserbase-fetch`, `browserbase-competitor-analysis` |
| `diligence-vendor-research` | `last30days`, `browserbase-company-research`, `browserbase-search`, `browserbase-fetch` |
| `go-to-market` | `last30days`, `office-hours`, `browserbase-company-research`, `browserbase-competitor-analysis`, `browserbase-event-prospecting` |
| `first-customers` | `office-hours`, `browserbase-company-research`, `browserbase-event-prospecting` |
| `technical-sales` | `clous-api-use`, `clous-platform-operation`, `browserbase-company-research` |
| `sales-pipeline` | `clous-object-management`, `clous-platform-operation` |
| `commercial-docs` | `unslop`, `stop-slop` |
| `product-marketing` | `hallmark`, `browserbase-competitor-analysis`, `office-hours` |
| `cro` | `hallmark`, `browserbase-ui-test`, `userinterface-wiki` |
| `discoverability` | `browserbase-search`, `browserbase-fetch`, `browserbase-competitor-analysis` |
| `technical-seo` | `browserbase-search`, `browserbase-fetch` |
| `aeo` | `browserbase-search`, `browserbase-fetch`, `unslop`, `stop-slop` |
| `seo` | `browserbase-search`, `browserbase-fetch`, `browserbase-competitor-analysis`, `unslop`, `stop-slop` |
| `social-media` | `unslop`, `stop-slop`, `animate-text`, `visual-explainer` |
| `explain-yourself` | `ste-standard` |
| `scene-rendering` | `rendering-leads` |
| `game-design` | `rendering-leads` |

## Chains

### Aerospace Engineering

| Parent | Children | Chains To |
| --- | --- | --- |
| `aerospace-verification` | — | `aircraft-concept`, `quality-assurance` |
| `aircraft-concept` | — | `aerospace-verification`, `energy-balance`, `mechanical-design` |

### AI Engineering

| Parent | Children | Chains To |
| --- | --- | --- |
| `agent-system-architecture` | — | `ai-evals`, `quality-assurance/security`, `backend`, `cloud`, `plugins-management`, `brain` |
| `ai-engineering` | `ai-evals`, `agent-system-architecture`, `prompt-engineering`, `context-engineering`, `ai-evals-observability`, `ai-governance-safety`, `data-ml-pipelines`, `computer-vision` | `quality-assurance/security`, `backend`, `cloud`, `plugins-management`, `brain` |
| `ai-evals` | — | `ai-evals-observability`, `testing` |
| `ai-evals-observability` | — | `ai-evals` |
| `ai-governance-safety` | — | `ai-evals`, `quality-assurance/security`, `backend`, `cloud`, `plugins-management`, `brain` |
| `computer-vision` | — | `ai-evals`, `quality-assurance/security`, `backend`, `cloud`, `plugins-management`, `brain` |
| `context-engineering` | — | `ai-evals`, `quality-assurance/security`, `backend`, `cloud`, `plugins-management`, `brain` |
| `data-ml-pipelines` | — | `ai-evals`, `quality-assurance/security`, `backend`, `cloud`, `plugins-management`, `brain` |
| `prompt-engineering` | — | `ai-evals`, `quality-assurance/security`, `backend`, `cloud`, `plugins-management`, `brain` |

### Career

| Parent | Children | Chains To |
| --- | --- | --- |
| `application-prep` | — | `career-fit`, `communication-style` |
| `career-fit` | — | `application-prep`, `my-performance` |

### Customer Success

| Parent | Children | Chains To |
| --- | --- | --- |
| `customer-health` | — | `customer-onboarding`, `sales-pipeline`, `contract-review` |
| `customer-onboarding` | — | `customer-health`, `onboarding-flows` |

### Design

| Parent | Children | Chains To |
| --- | --- | --- |
| `critique` | — | `product-development`, `product-marketing`, `testing/frontend-e2e`, `quality-assurance`, `code-documentation`, `images`, `visualization` |
| `design` | `game-design`, `scene-rendering`, `taste`, `direction`, `design-systems`, `polish`, `critique` | `frontend`, `product-development`, `product-marketing`, `testing/frontend-e2e`, `code-documentation`, `visualization` |
| `design-systems` | — | `product-development`, `product-marketing`, `testing/frontend-e2e`, `quality-assurance`, `code-documentation`, `images`, `visualization` |
| `direction` | — | `product-development`, `product-marketing`, `testing/frontend-e2e`, `quality-assurance`, `code-documentation`, `images`, `visualization` |
| `game-design` | — | `scene-rendering`, `accessibility`, `testing` |
| `polish` | — | `product-development`, `product-marketing`, `testing/frontend-e2e`, `quality-assurance`, `code-documentation`, `images`, `visualization` |
| `scene-rendering` | — | `game-design`, `video`, `performance` |
| `taste` | — | `product-development`, `product-marketing`, `testing/frontend-e2e`, `quality-assurance`, `code-documentation`, `images`, `visualization` |

### Energy Engineering

| Parent | Children | Chains To |
| --- | --- | --- |
| `energy-balance` | — | `storage-dispatch`, `reporting` |
| `storage-dispatch` | — | `energy-balance`, `quantitative` |

### Entrepreneurship

| Parent | Children | Chains To |
| --- | --- | --- |
| `venture-model` | — | `venture-validation`, `fundamentals`, `planning`, `fundraising` |
| `venture-validation` | — | `discovery`, `first-customers`, `venture-model` |

### Finance

| Parent | Children | Chains To |
| --- | --- | --- |
| `expenses` | — | `reporting`, `research`, `product-marketing` |
| `finance` | `expenses`, `reconciliation`, `planning`, `taxes`, `fundraising`, `fiscal-close`, `quantitative`, `fundamentals`, `macro` | `reporting`, `research`, `product-marketing`, `investment-thesis`, `portfolio-review` |
| `fiscal-close` | — | `reporting`, `research`, `product-marketing` |
| `fundamentals` | — | `investment-thesis`, `reporting`, `research`, `product-marketing` |
| `fundraising` | — | `reporting`, `research`, `product-marketing` |
| `macro` | — | `reporting`, `research`, `product-marketing` |
| `planning` | — | `reporting`, `research`, `product-marketing` |
| `quantitative` | — | `portfolio-review`, `reporting`, `research`, `product-marketing` |
| `reconciliation` | — | `reporting`, `research`, `product-marketing` |
| `taxes` | — | `reporting`, `research`, `product-marketing` |

### Fitness

| Parent | Children | Chains To |
| --- | --- | --- |
| `training-plan` | — | `training-review` |
| `training-review` | — | `training-plan` |

### Hardware Engineering

| Parent | Children | Chains To |
| --- | --- | --- |
| `hardware-architecture` | — | `hardware-verification`, `mechanical-design`, `sourcing` |
| `hardware-verification` | — | `hardware-architecture`, `quality-assurance` |

### Investing

| Parent | Children | Chains To |
| --- | --- | --- |
| `investment-thesis` | — | `fundamentals`, `macro`, `portfolio-review` |
| `portfolio-review` | — | `investment-thesis`, `quantitative` |

### Legal

| Parent | Children | Chains To |
| --- | --- | --- |
| `contract-review` | — | `legal-research`, `commercial-docs` |
| `legal-research` | — | `research` |

### Marketing

| Parent | Children | Chains To |
| --- | --- | --- |
| `aeo` | — | `content`, `product-marketing/cro`, `frontend/performance`, `reporting` |
| `content` | `content-audit`, `humanizing`, `repurposing`, `syndication`, `keywords`, `context-to-content`, `coursify`, `copywrite` | `discoverability`, `social-media`, `product-marketing` |
| `content-audit` | — | `discoverability/geo`, `seo`, `social-media`, `product-marketing` |
| `context-to-content` | — | `discoverability/geo`, `seo`, `social-media`, `product-marketing` |
| `copywrite` | — | `discoverability/geo`, `seo`, `social-media`, `product-marketing` |
| `coursify` | — | `content`, `slides`, `images`, `video`, `visualization`, `frontend`, `code-documentation`, `quality-assurance` |
| `discoverability` | `seo`, `aeo`, `geo` | `content`, `product-marketing/cro`, `frontend/performance`, `reporting` |
| `geo` | — | `content`, `product-marketing/cro`, `frontend/performance`, `reporting` |
| `growth-engine` | — | `content`, `social-media`, `keywords`, `reporting` |
| `humanizing` | — | `discoverability/geo`, `seo`, `social-media`, `product-marketing` |
| `images` | — | `slides`, `visualization`, `video` |
| `keywords` | — | `discoverability/geo`, `seo`, `social-media`, `product-marketing` |
| `launches` | `virality` | `content`, `social-media`, `video`, `images`, `go-to-market` |
| `linkedin-articles` | — | `repurposing`, `linkedin-posts` |
| `linkedin-posts` | — | `linkedin-articles`, `visualization` |
| `repurposing` | — | `discoverability/geo`, `seo`, `social-media`, `product-marketing` |
| `seo` | `seo-competitor-gap`, `technical-seo` | `geo`, `content`, `product-marketing/cro`, `frontend/performance`, `reporting` |
| `seo-competitor-gap` | — | `content`, `product-marketing/cro`, `frontend/performance`, `reporting` |
| `slides` | — | `images`, `visualization` |
| `social-media` | `x-posts`, `linkedin-posts`, `x-articles`, `linkedin-articles` | `content/repurposing`, `personalize/positioning`, `launches/virality`, `images`, `video` |
| `syndication` | — | `technical-seo`, `repurposing` |
| `technical-seo` | — | `content`, `product-marketing/cro`, `frontend/performance`, `reporting` |
| `video` | — | `scene-rendering`, `content`, `social-media`, `images`, `slides` |
| `virality` | — | `content/repurposing`, `personalize/positioning`, `launches`, `images`, `video` |
| `visualization` | — | `slides`, `quality-assurance`, `agentic-development`, `code-documentation` |
| `x-articles` | — | `x-posts`, `syndication` |
| `x-posts` | — | `content/repurposing`, `personalize/positioning`, `launches`, `images`, `video` |

### Mechanical Engineering

| Parent | Children | Chains To |
| --- | --- | --- |
| `mechanical-design` | — | `tolerance-analysis`, `hardware-architecture` |
| `tolerance-analysis` | — | `mechanical-design`, `sourcing` |

### Procurement

| Parent | Children | Chains To |
| --- | --- | --- |
| `diligence-vendor-research` | — | `sourcing`, `contract-review`, `security`, `fundamentals` |
| `sourcing` | — | `diligence-vendor-research`, `contract-review`, `planning` |

### Product

| Parent | Children | Chains To |
| --- | --- | --- |
| `buyer-psychology` | — | `content`, `discoverability`, `go-to-market`, `frontend`, `reporting` |
| `content-led` | — | `content`, `discoverability`, `go-to-market`, `frontend`, `reporting` |
| `cro` | — | `content`, `discoverability`, `go-to-market`, `frontend`, `reporting` |
| `discovery` | — | `product-marketing`, `frontend/onboarding-flows`, `quality-assurance/testing`, `reporting`, `go-to-market`, `outreach`, `prospect` |
| `experiments` | — | `product-marketing`, `frontend/onboarding-flows`, `quality-assurance/testing`, `reporting` |
| `lead-magnets` | — | `content`, `discoverability`, `go-to-market`, `frontend`, `reporting` |
| `prds` | — | `product-marketing`, `frontend/onboarding-flows`, `quality-assurance/testing`, `quality-assurance`, `code-documentation`, `reporting` |
| `product-development` | `strategy`, `discovery`, `prds`, `experiments`, `user-stories` | `design`, `product-marketing`, `frontend/onboarding-flows`, `quality-assurance/testing`, `quality-assurance`, `code-documentation`, `reporting` |
| `product-marketing` | `cro`, `content-led`, `lead-magnets`, `buyer-psychology` | `content`, `discoverability`, `go-to-market`, `frontend`, `reporting` |
| `strategy` | — | `product-marketing`, `frontend/onboarding-flows`, `quality-assurance/testing`, `reporting` |
| `user-stories` | — | `product-marketing`, `frontend/onboarding-flows`, `quality-assurance/testing`, `quality-assurance`, `code-documentation`, `reporting` |

### Productivity

| Parent | Children | Chains To |
| --- | --- | --- |
| `grill` | — | `quality-assurance`, `frontend`, `product-development`, `prs` |
| `improve-me` | `roast-me`, `my-performance` | `memory`, `personalize/calibration`, `reporting` |
| `market-competitor-research` | — | `reporting`, `go-to-market`, `product-development`, `outreach`, `prospect` |
| `meetings` | — | `memory`, `reporting`, `research` |
| `my-performance` | — | `improve-me` |
| `reporting` | — | `research`, `finance`, `product-development`, `pentest`, `content-audit` |
| `research` | `market-competitor-research` | `reporting`, `go-to-market`, `product-development`, `outreach`, `diligence-vendor-research`, `seo-competitor-gap`, `prospect`, `discovery`, `ai-evals` |
| `review` | `grill` | `quality-assurance`, `frontend`, `product-development`, `prs`, `code-review`, `critique`, `documentation-drift` |
| `roast-me` | — | `improve-me` |

### Sales

| Parent | Children | Chains To |
| --- | --- | --- |
| `collateral` | — | `commercial-docs`, `technical-sales` |
| `commercial-docs` | — | `product-marketing`, `product-development`, `outreach`, `sales-pipeline`, `prospect`, `research` |
| `first-customers` | — | `product-marketing`, `product-development`, `outreach`, `sales-pipeline`, `prospect`, `research` |
| `follow-up` | — | `prospect`, `go-to-market/first-customers`, `sales-pipeline`, `personalize/communication-style` |
| `go-to-market` | `first-customers`, `technical-sales`, `lead-signals`, `revenue-intelligence`, `prospect` | `product-marketing`, `product-development`, `outreach`, `sales-pipeline`, `research` |
| `growth` | `revenue-ops` | `go-to-market`, `sales-pipeline`, `reporting`, `product-marketing`, `product-development`, `outreach`, `prospect`, `research`, `customer-health`, `customer-onboarding` |
| `initial` | — | `prospect`, `sequence` |
| `lead-signals` | — | `prospect`, `research`, `revenue-intelligence`, `sales-pipeline`, `outreach` |
| `linkedin-dms` | — | `content/repurposing`, `personalize/positioning`, `launches`, `images`, `video` |
| `outreach` | `initial`, `sequence`, `follow-up`, `linkedin-dms`, `x-dms` | `prospect`, `go-to-market/first-customers`, `sales-pipeline`, `personalize` |
| `prospect` | — | `research`, `discovery`, `outreach/follow-up` |
| `revenue-intelligence` | — | `lead-signals`, `product-marketing`, `product-development`, `outreach`, `sales-pipeline`, `prospect`, `research` |
| `revenue-ops` | — | `product-marketing`, `product-development`, `outreach`, `sales-pipeline`, `prospect`, `research` |
| `sales-pipeline` | `commercial-docs`, `collateral` | `go-to-market`, `outreach`, `growth`, `customer-onboarding`, `customer-health` |
| `sequence` | — | `initial`, `follow-up` |
| `technical-sales` | — | `product-marketing`, `product-development`, `outreach`, `sales-pipeline`, `prospect`, `research` |
| `x-dms` | — | `prospect`, `follow-up` |

### Software Engineering

| Parent | Children | Chains To |
| --- | --- | --- |
| `accessibility` | — | `frontend`, `frontend-e2e` |
| `agentic-development` | `architecture`, `release-landing`, `tech-debt` | `multi-agent`, `agent-harness`, `frontend`, `backend`, `quality-assurance`, `code-documentation`, `cloud`, `prs`, `plugins-management` |
| `api-pentest` | — | `quality-assurance/security`, `cloud`, `backend` |
| `apis` | — | `quality-assurance/testing`, `quality-assurance/security`, `quality-assurance`, `code-documentation`, `cloud`, `ai-engineering` |
| `architecture` | — | `frontend`, `backend`, `quality-assurance`, `code-documentation`, `cloud`, `prs`, `plugins-management` |
| `aws-ops` | — | `quality-assurance`, `agentic-development/release-landing`, `backend`, `ai-engineering`, `pentest` |
| `azure-ops` | — | `quality-assurance`, `agentic-development/release-landing`, `backend`, `ai-engineering`, `pentest` |
| `backend` | `apis`, `databases` | `quality-assurance/testing`, `quality-assurance/security`, `quality-assurance`, `code-documentation`, `cloud`, `ai-engineering` |
| `cicd` | — | `quality-assurance`, `agentic-development/release-landing`, `backend`, `ai-engineering`, `pentest` |
| `cloud` | `resources`, `cicd`, `cloud-incidents`, `aws-ops`, `azure-ops`, `gcp-ops`, `paas-ops`, `cloud-architecture` | `quality-assurance`, `agentic-development/release-landing`, `backend`, `ai-engineering`, `pentest` |
| `cloud-architecture` | — | `quality-assurance`, `agentic-development/release-landing`, `backend`, `ai-engineering`, `pentest` |
| `cloud-incidents` | — | `quality-assurance`, `agentic-development/release-landing`, `backend`, `ai-engineering`, `pentest` |
| `code-documentation` | — | `documentation-drift`, `agent-harness` |
| `code-review` | — | `quality-assurance`, `frontend`, `product-development`, `prs` |
| `databases` | — | `quality-assurance/testing`, `quality-assurance/security`, `quality-assurance`, `code-documentation`, `cloud`, `ai-engineering` |
| `flake` | — | `pentest`, `ai-engineering/ai-evals-observability`, `frontend`, `backend`, `prs`, `cloud` |
| `frontend` | `performance`, `accessibility`, `onboarding-flows` | `polish`, `product-development`, `product-marketing`, `testing/frontend-e2e`, `quality-assurance`, `code-documentation`, `images`, `visualization`, `design` |
| `frontend-e2e` | — | `pentest`, `ai-engineering/ai-evals-observability`, `frontend`, `backend`, `prs`, `cloud` |
| `gcp-ops` | — | `quality-assurance`, `agentic-development/release-landing`, `backend`, `ai-engineering`, `pentest` |
| `onboarding-flows` | — | `product-development`, `product-marketing`, `testing/frontend-e2e`, `images`, `visualization` |
| `paas-ops` | — | `quality-assurance`, `agentic-development/release-landing`, `backend`, `ai-engineering`, `pentest`, `backend/databases`, `cloud-architecture` |
| `pentest` | `web-vuln-validation`, `api-pentest` | `quality-assurance/security`, `cloud`, `backend`, `quality-assurance/testing`, `reporting` |
| `performance` | — | `product-development`, `product-marketing`, `testing/frontend-e2e`, `images`, `visualization` |
| `prs` | — | `code-review`, `release-landing` |
| `quality-assurance` | `code-review`, `testing`, `simplify`, `security` | `ai-evals`, `pentest`, `ai-engineering/ai-evals-observability`, `frontend/performance`, `frontend`, `backend`, `prs`, `cloud` |
| `release-landing` | — | `frontend`, `backend`, `quality-assurance`, `code-documentation`, `cloud`, `prs`, `plugins-management` |
| `resources` | — | `quality-assurance`, `agentic-development/release-landing`, `backend`, `ai-engineering`, `pentest` |
| `security` | — | `pentest`, `ai-engineering/ai-evals-observability`, `frontend`, `backend`, `prs`, `cloud` |
| `simplify` | — | `agentic-development/tech-debt`, `frontend`, `backend`, `quality-assurance/testing`, `code-documentation`, `prs` |
| `tech-debt` | — | `frontend`, `backend`, `quality-assurance/simplify`, `code-documentation`, `cloud`, `prs`, `plugins-management` |
| `testing` | `frontend-e2e`, `flake` | `pentest`, `ai-engineering/ai-evals-observability`, `frontend`, `backend`, `prs`, `cloud` |
| `web-vuln-validation` | — | `quality-assurance/security`, `cloud`, `backend` |

### System

| Parent | Children | Chains To |
| --- | --- | --- |
| `agent-harness` | — | `documentation-drift`, `frontend`, `backend`, `quality-assurance`, `code-documentation`, `cloud`, `prs`, `plugins-management` |
| `agentic-goals` | — | `agentic-graphs`, `agentic-loops` |
| `agentic-graphs` | — | `agentic-loops`, `agentic-goals`, `council`, `multi-agent`, `loops` |
| `agentic-loops` | — | `loops`, `agentic-graphs`, `agentic-goals`, `council` |
| `auto-improve` | — | `plugins-management`, `plugins-management/skill-eval-loop`, `memory`, `brain/ingestion`, `personalize`, `loops`, `code-documentation`, `quality-assurance` |
| `brain` | `ingestion` | `documentation-drift`, `knowledge-base`, `memory`, `research`, `reporting` |
| `calibration` | — | `personalize` |
| `communication-style` | — | `memory`, `brain`, `code-documentation`, `agent-harness`, `personalize/voice` |
| `council` | — | `agentic-loops`, `agentic-graphs`, `agentic-goals`, `multi-agent`, `loops` |
| `documentation-drift` | — | `memory`, `brain`, `code-documentation`, `agent-harness`, `personalize/voice` |
| `explain-yourself` | — | `memory`, `code-documentation`, `reporting` |
| `icp` | — | `prospect`, `discovery` |
| `ingestion` | — | `knowledge-base`, `code-documentation`, `research`, `reporting` |
| `knowledge-base` | — | `memory`, `brain`, `code-documentation`, `agent-harness`, `personalize/voice` |
| `learning` | `lessons` | `knowledge-base`, `memory`, `brain`, `code-documentation` |
| `lessons` | — | `knowledge-base`, `auto-improve` |
| `loops` | — | `skill-eval-loop`, `agentic-graphs` |
| `memory` | — | `brain`, `knowledge-base`, `learning`, `lessons`, `code-documentation` |
| `multi-agent` | `council`, `agentic-loops`, `agentic-graphs`, `agentic-goals` | `quality-assurance`, `code-documentation`, `agent-harness` |
| `personalize` | `communication-style`, `voice`, `calibration`, `positioning`, `icp` | `outreach`, `content`, `product-marketing`, `research` |
| `plugins-management` | `skill-eval-loop` | `agentic-graphs`, `memory`, `knowledge-base`, `learning`, `loops`, `code-documentation` |
| `positioning` | — | `content`, `discoverability`, `go-to-market`, `frontend`, `reporting` |
| `skill-eval-loop` | — | `memory`, `brain`, `code-documentation`, `agent-harness`, `personalize/voice` |
| `voice` | — | `prospect`, `go-to-market/first-customers`, `sales-pipeline`, `personalize/communication-style` |

### Travel

| Parent | Children | Chains To |
| --- | --- | --- |
| `itinerary` | — | `travel-options` |
| `travel-options` | — | `itinerary`, `expenses` |
