# Quick start

## 1. Choose a trusted source

For a published release, clone once and check out the approved revision.
For a local candidate, set `plugins` to the absolute path of its
`scripts/plugins` executable. Run the remaining commands in the **target
project**. Use only one installer at a time.

```sh
git clone https://github.com/alvarovillalbaa/plugins.git "$HOME/.local/share/clous-plugins"
plugins="$HOME/.local/share/clous-plugins/scripts/plugins"
```

## 2. Preview and install

Run `"$plugins" install` for interactive selection. Each pair below is an
independent option. The workflow preview includes its required owner.

```sh
# One skill with an optional setup interview
"$plugins" install --project . --dry-run skill:marketing/content
"$plugins" install --project . --setup skill:marketing/content

# One discipline
"$plugins" install --project . --dry-run plugin:system
"$plugins" install --project . plugin:system

# One workflow
"$plugins" install --project . --dry-run command:marketing/content-brief
"$plugins" install --project . command:marketing/content-brief
```

> Preview the marketing content skill in this project. Show required files,
> offer setup and save only preferences I confirm.

> Preview the System plugin. Show any conflicts with installed components.
> Wait for approval before installing.

> Set up only the content brief workflow and its required owner. Preview the
> plan, check the project policy and ask before writing.

## 3. Choose a client

See the [portable package guide](references/docs/portable-plugins.md) for
Agent Plugins, Claude, Codex, Cursor and other host commands. The following
managed update procedure applies to projects installed with this CLI.

## 4. Update without losing local work

Review [ownership changes](references/docs/owner-migration.md) before the
first update. The optional weekly check inspects remote stable versions
once. It creates no schedule. Use a clean source checkout at the reviewed
revision for the preview and update. Repeating an install also merges edits.

```sh
"$plugins" update --project . --weekly-check
"$plugins" update --project . --dry-run --verbose
"$plugins" update --project .
"$plugins" reconcile --project .
```

> Check the approved release and preview an update. Show local changes,
> policy holds and candidate dependencies. Apply only after review. Keep the
> receipt private and verify a local rule still works.

> Export the conflicts privately. Compare the saved base, local version and
> incoming copy. Propose a resolution and test cases. Leave the files intact.

For private transfer, behavioral checks and recovery use the
[managed update guide](references/docs/managed-updates.md).

```sh
printf 'Trusted receipt path: '
read -r receipt
"$plugins" rollback "$receipt" --project . --dry-run
"$plugins" rollback "$receipt" --project .
```

> Inspect this rollback receipt and preview all changes. Stop on any later
> edit. After confirmation, restore the previous release and verify the lock,
> documents, component versions and local preferences.

## 5. Company-level entry points

- [Complete installation guide](references/docs/INSTALLATION.md)
- [Company model](COMPANY.md)
- [Architecture](references/docs/ARCHITECTURE.md)
- [Machine-readable catalog](catalog.json)
- [Full LLM catalog](llms-full.txt)
- [Claude marketplace](.claude-plugin/marketplace.json)
