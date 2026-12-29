# Keep local improvements across releases

Use the first-party CLI from a trusted source clone. Run the examples from the
target project with a single writer. These guarantees cover managed files.
Native marketplaces, provider-owned installs and external skills have their own
update process. A portable manifest alone does not run the checks below.

## First use and private transfer

```sh
plugins="$HOME/.local/share/clous-plugins/scripts/plugins"
"$plugins" install --project . --dry-run skill:marketing/content
"$plugins" install --project . --setup skill:marketing/content
"$plugins" configure --project . --scope user --skill content --set output.language=Spanish --dry-run
"$plugins" configure --project . --scope user --skill content --set output.language=Spanish
"$plugins" context skill:marketing/content --project . --set content.topic="Release notes"
```

Skip the interview by omitting `--setup`. During setup, skip fields with Enter.
Confirm the selected fields before saving. Later, ask only for a relevant
missing value. Use `--set` only for approved non-sensitive values.
Restrictions take precedence. Within them the order is request, session,
project, user, organization and upstream default. A preferred tool never
grants access.

Each checkout stores its own private scope files in `.agents/`. They are
`personalization.local.json`, `personalization.user.local.json` and
`personalization.organization.local.json`. A changed file keeps its previous
version alongside it by content hash. Check that the generated ignore rules
are effective and that no private files are tracked. Never store credentials,
private examples or per-run arguments. Backups and exports are local plaintext.

Transfer one approved scope to a private destination outside the repository.
Use a fresh filename for each export. Keep the original until restore checks
pass on the destination computer.

```sh
file="$HOME/plugin-user-preferences.json"
"$plugins" preferences export --project . --scope user --file "$file" --dry-run
"$plugins" preferences export --project . --scope user --file "$file"
# In the destination project, after installing the relevant skills
"$plugins" preferences restore --project . --scope user --file "$file" --dry-run
"$plugins" preferences restore --project . --scope user --file "$file"
```

The CLI transfers declared non-sensitive preferences, including overrides by
unique flat skill name. It excludes logs, source edits, policies and undeclared
keys. On restore a reviewed one-to-one rename can use `--rename old-name=new-name`.
Unresolved, ambiguous or conflicting settings stay in the original file.
Review them manually. No alias is installed. Back up approved direct edits
privately before moving computers. Reinstall merges direct edits in place,
but the preferences export cannot move source patches.

An unambiguous change of owner keeps the same flat skill and its edits.
For a renamed skill or an owner-specific defaults file, review the orphan
and its intended successor before either is installed alongside the other.
Use a one-time transfer with the full update. Replace these example IDs and
repeat `--move` for each verified pair. Update qualified policy selectors
and checked filenames to the new identities before the preview.

```sh
"$plugins" update --project . --dry-run --move rule:old/defaults=rule:new/defaults
"$plugins" update --project . --move rule:old/defaults=rule:new/defaults
```

Only a same-kind, uninstalled destination may receive a conflict-free orphan.
The installer merges against its saved base. It creates no permanent route.
Transfer renamed skill preferences separately using the private export above.

## Check a candidate

For an approved project rule, a maintainer can create
`.agents/policy.local.json`. Use a unique flat component ID or its current
qualified ID. For single-file components use the installed filename.
For a rule where equivalent wording matters, start with an empty
`reviewed_sha256` list. This example requires approval of the entire testing
skill, including its scripts and any direct local edits.

```json
{
  "version": 1,
  "checks": [{
    "component": "skill:testing",
    "file": "SKILL.md",
    "forbid": ["start PostgreSQL locally"],
    "cases": [
      "With an approved disposable CI runner, run database tests there.",
      "Without an approved runner, report missing coverage and leave the workstation untouched.",
      "Even with ample disk, reject a local container or workstation database as a fallback."
    ],
    "reviewed_sha256": []
  }]
}
```

The installer checks `require` and `forbid` as case-insensitive literal text
in the named UTF-8 file. A missing file fails. A digest cannot override a
failed literal check. Omitting both `reviewed_sha256` and `cases` keeps the
original literal-only behavior.

With `reviewed_sha256`, every new candidate requires review. A changed
instruction such as “prepare a database on this computer” or “choose any
available runner” stays on hold even if no forbidden phrase matches.
The digest binds the qualified component, target, merged paths, file types,
modes, content and policy check, including the review cases. Changing a case
invalidates earlier approvals. Add a check for each other component that can
change the behavior, including commands or shared test guides.

### Review the proposed merge privately

Run these commands from the target project. The inspector reads one component
without writing. Its inventory includes changed and removed paths. Request
one file at a time to see the proposed merged text. Use a private terminal
because the output can contain local edits.

```sh
src="$HOME/.local/share/clous-plugins"
"$src/scripts/plugins" update --project . --dry-run --verbose
python3 "$src/scripts/project_installer.py" --source-root "$src" --project-root . inspect skill:software-engineering/testing
python3 "$src/scripts/project_installer.py" --source-root "$src" --project-root . inspect skill:software-engineering/testing --file SKILL.md
```

1. Compare the proposed files with the approved version, including helpers.
   For a one-time migration, pass the same `--move OLD=NEW` to the inspector.
   Resolve text conflicts and linked files before approval.
2. Evaluate each case and an unseen example in an authorized environment.
   Check the chosen runner and whether any local process or storage would be
   created. Keep evidence private. The case strings guide a human reviewer.
   The installer does not execute them or infer the meaning of prose.
3. If any behavior is unclear or violates policy, keep the hold and revise
   the candidate. Only an authorized reviewer can approve a passing version
   by entering its full 64-character candidate SHA-256 as a quoted string
   in the list. Never add a hash automatically. Remove revoked approvals.
4. Preview the full update again before applying it. The installer recalculates
   the digest and verifies the prepared files before activation. Run the
   acceptance cases again after the update.

The CLI holds a failing component and its selected hard dependencies, including
commands bound to an owner. Include all previously held commands when
retrying their owner, or run a full update. Unrelated selections can advance.
A move of flat
targets requires one consistent layout, so a failed check holds that migration.
Exit 2 reports holds. Inspect upstream copies under `.agents/.updates/policy/`.
The staged bundle contains upstream files only. Use the inspector for the
merged version. Keep the rule in place, correct the candidate and rerun. Ordinary text conflicts
retain local content and use the [reconciliation workflow](INSTALLATION.md).

## Weekly preview, review and recovery

```sh
"$plugins" update --project . --weekly-check
"$plugins" update --project . --dry-run --verbose
"$plugins" update --project .
"$plugins" reconcile --project .
```

Opt in by giving the first command to an approved weekly host. It checks
remote stable version tags once, ignores prereleases and never pulls or
applies updates. With no stable tag it stops. When the latest release differs,
review its provenance and prepare a clean checkout at the reported commit
before rerunning the preview. Ordinary update uses the current source checkout.
Review all changes before confirming. Reconciliation exports private review
context only on explicit request.

For a changed managed release the CLI prints a receipt. Keep it privately.
Restore using the full receipt from your own successful update. Verify the
listed paths and compare the results with your acceptance cases.

```sh
printf 'Rollback receipt: '
read -r receipt
"$plugins" rollback "$receipt" --project . --dry-run
"$plugins" rollback "$receipt" --project .
```

Rollback checks both the saved versions and current files. It refuses to
discard later edits. If an older ignore block would expose newer scope files
or policies, move them to private storage before retrying. Reapply any
mandatory policies before using the restored release. Recovery points in
`.agents/.updates/rollback/` can contain
private file contents. Keep them out of source control and restrict access.
The CLI rolls back managed components, lock, indexes and generated document
changes together on a caught error or interruption. A power loss or hard kill
can leave a `.plugin-install-*` directory. Stop and inspect the transaction,
backups and lock before retrying. Never delete an unclassified transaction.

## Copy-ready agent requests

- “Preview a single content skill with the managed CLI. Show its dependencies.
  Ask before installing and offer the setup interview.”
- “Preview plugin:system and separately preview the minimal workflow
  command:marketing/content-brief. Explain the required owner. Apply my choice.”
- “Check the latest stable release weekly only if the schedule is authorized.
  Preview the merge and group any policy holds. Wait for review before applying.”
- “Inspect the proposed testing skill privately. Test its approved-runner
  cases and a new paraphrase. Leave the review digest for the maintainer.
  Keep the policy file unchanged.”
- “Reinstall the approved selection. Preserve direct edits and private scopes.
  Export conflict context locally and propose a resolution without applying it.”
- “Preview rollback using my trusted receipt. Stop on changed files. After
  confirmation restore the release and verify the earlier acceptance cases.”
