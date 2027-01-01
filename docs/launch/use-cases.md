# Five ways to equip a project

Last updated: 2027-01-01

Open [the offline planner](index.html) locally to try these selections. Each pair is a suggestion drawn from [the catalog](../../catalog.json). Each example describes a task to give your agent **after** installing the skills. Use sanitized inputs. Review outputs before applying changes or sharing them.

## 1. Check an AI support release

**Select** [ai-evals](../../engineering/skills/ai-evals/SKILL.md) and [ai-evals-observability](../../engineering/skills/ai-evals-observability/SKILL.md).

Give the agent a redacted set of support questions, reference answers and traces from two candidate versions. Ask it to match both runs on question ID and compare answer correctness and latency. Define the allowed regression before the comparison. Expect a table of paired failures, missing traces and a release recommendation tied to the threshold. Treat absent traces as missing evidence.

## 2. Scope a product change from interviews

**Select** [discovery](../../product/skills/discovery/SKILL.md) and [prds](../../product/skills/prds/SKILL.md).

Provide five anonymized interview notes about failed CSV imports. Ask which failure recurs, what users do next and where reports disagree. Turn the strongest finding into a one-page brief for a column mapping preview. Require an acceptance test for a renamed column and tie each requirement to a note or an explicit hypothesis.

## 3. Reproduce a keyboard regression

**Select** [frontend-e2e](../../engineering/skills/frontend-e2e/SKILL.md) and [accessibility](../../engineering/skills/accessibility/SKILL.md).

Point your agent at a local fixture containing a settings dialog. Ask it to open the dialog with the keyboard, traverse all controls and dismiss with Escape. Keep the failing trace and a repeatable browser test that verifies focus returns to the opener. Recheck manually with a screen reader before treating the fix as complete.

## 4. Check a documentation migration

**Select** [seo](../../marketing/skills/seo/SKILL.md) and [technical-seo](../../marketing/skills/technical-seo/SKILL.md).

Supply the old sitemap, a staging export and a list of redirects. Ask for a mapping from old URLs to final destinations with canonical tags and crawl directives. Inspect at least one retired page, one renamed guide and one unchanged page. Flag loops and accidental indexing restrictions for review before launch.

## 5. Turn a review into a follow-up brief

**Select** [meetings](../../productivity/skills/meetings/SKILL.md) and [reporting](../../productivity/skills/reporting/SKILL.md).

Use approved project review notes and the prior decision log. Ask the agent to identify newly agreed actions, separate proposals from decisions and draft a weekly summary with supporting references. Leave unassigned owners and unconfirmed dates open. Compare every commitment against the notes before distributing the brief.

[Installation and update behavior](../../references/docs/INSTALLATION.md) · [Contribution guide](../../CONTRIBUTING.md) · [License](../../LICENSE)
