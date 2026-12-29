# Moving an installed project to the new owners

Start from an approved source revision. Keep a private backup of the target
and the original installer until the new selection passes its acceptance cases.
The seven existing packages have breaking changes. Their candidate version is
5.0.0. The fourteen additional disciplines start at 1.0.0. These are source
versions. Check release availability separately.

## Choose a capability

- Software Engineering owns delivery, infrastructure, tests and code review.
  AI Engineering builds and evaluates AI systems. System coordinates agents,
  goals, loops, graphs, councils, harnesses and documentation drift.
- Finance owns operating and personal finance. Investing owns securities and
  portfolio decisions. Reuse valuation and quantitative methods from Finance.
- Product owns user needs, positioning, pricing and experiments. Design owns
  visual decisions, interaction, critique and rendering. The former design
  review checklist is part of critique.
- Marketing owns content audits, distribution, launches, virality and SEO.
  Sales owns prospect research, qualification and commercial conversations.
  Customer Success handles onboarding and account health. Procurement owns
  supplier diligence. Productivity retains general research and review.
- Use the [discipline index](../../README.md#active-plugins) to select additional
  capabilities. A transfer preserves installed selections. New siblings require
  an explicit install.

## Move a managed installation

1. Inspect the old project lock, changed local files and scope files. Export
   approved preferences before changing machines or renaming a skill. Compare
   old and new behavior with representative cases, including a forbidden one.
2. Run the preview from the **target project** using the new source checkout.
   A unique same-kind flat name can move to its new owner automatically.
   Check the reported orphans. Review all qualified policy IDs and filenames.

```sh
plugins="$HOME/.local/share/clous-plugins/scripts/plugins"
"$plugins" update --project . --dry-run --verbose
```

3. Use only the following pairs present as orphans in the old lock. Each
   destination must be absent. These are one-time inputs to the merge.
   Inspect the preview before repeating it without `--dry-run`.

```sh
"$plugins" update --project . --dry-run \
  --move rule:engineering/defaults=rule:software-engineering/defaults \
  --move rule:finances/defaults=rule:finance/defaults \
  --move skill:finances/finances=skill:finance/finance
```

4. Review the old design review separately. If both reviews were installed,
   compare the former review's base and edits with the current critique.
   Preserve both until a reviewer transfers and verifies useful local rules.
   If critique was absent, preview the following pair alongside the others
   only after confirming equivalent intent.

```sh
"$plugins" update --project . --dry-run \
  --move skill:productivity/design-review=skill:design/critique
```

5. Investigate holds before retrying. Use [managed updates](managed-updates.md)
   for preference transfer, policy replay, conflict review and receipt rollback.
   Retest a direct request, one cross-owner handoff and a blocked action.
   Preserve the old copy when a split or local edit remains ambiguous.

## Rebind consumers after discovery

Use the previous release catalog to distinguish known prior owners from
unrelated providers. The local audit reads structured automation files with
Python 3.11 or newer. It checks explicit `$plugin:skill` references and emits
counts. Add `--details` only for private review. A report can contain
identifiers and fingerprints. Keep it outside shared source.

```sh
# Run in the source checkout. Set PREVIOUS_REVISION to the installed revision.
baseline="$(mktemp)"
git show "${PREVIOUS_REVISION:?Set the previous source revision}:catalog.json" > "$baseline" &&
python3 scripts/audit_skill_bindings.py "$HOME/.codex/automations" --baseline "$baseline"
```

Verify each candidate in the actual host, including its scope and installed
version. Check unqualified names, paths, prompts and workflow documents
manually. Recheck the prompt fingerprint before an authorized change. Keep
the original trigger, approval boundaries, history and paused status. Review
unresolved renames with the owner. Never install a compatibility redirect or
infer execution authority from this audit.
