# Import one skill into Paperclip or Cloudflare Agents

Last updated: 2026-12-29

Use the [standalone export](portable-plugins.md#standalone-skills) to test
one procedure and its resources. The example uses Career's `career-fit`
skill with synthetic role data. It requires no scripts or model calls.

## Prepare a fresh copy

Run from the plugins checkout. For Paperclip, set `IMPORT_PARENT` to an
approved workspace directory visible at the same path on the Paperclip
server. Otherwise the command uses local temporary storage. Keep the
staging directory private and outside the source plugin.

```sh
stage="$(mktemp -d "${IMPORT_PARENT:-${TMPDIR:-/tmp}}/skill-check.XXXXXX")" &&
python3 -B scripts/portable_plugins.py --export "$stage/skills" \
  --plugin career --skill career-fit &&
export SKILL_DIR="$stage/skills/career-fit" &&
printf '%s\n' "$SKILL_DIR"
```

Check the output before importing. `SKILL.md` should link to the graph,
worksheet and example. No sibling skill should appear.

## Paperclip company library

The [local path rules](https://docs.paperclip.ing/guides/org/skills/)
require an approved directory. Use an existing authenticated
[Paperclip CLI](https://docs.paperclip.ing/reference/cli/skills/) with
the intended context. Set `COMPANY_ID` to the approved company ID.
Check for an existing skill or local edits before any write.

```sh
paperclipai skills list --company-id "${COMPANY_ID:?Select the test company}" --json
```

Only after approval to change that company's library, import the single
directory. Stop on conflicts or warnings about skipped files. Record its
returned ID as `SKILL_ID`. Importing a company skill does not assign it to
an agent.

```sh
paperclipai skills import "${SKILL_DIR:?Prepare the export first}" \
  --company-id "${COMPANY_ID:?Select the test company}" --json
```

Read back the imported files and compare the content. The graph should
identify `skill:career/career-fit`. Confirm that the worksheet and example
survived. Review the audit before considering assignment.

```sh
(
  set -eu
  paperclipai skills show "${SKILL_ID:?Use the returned ID}" --company-id "${COMPANY_ID:?Select the test company}"
  for file in SKILL.md references/portable-graph.json templates/worksheet.md examples/case.md; do
    paperclipai skills file "$SKILL_ID" --company-id "$COMPANY_ID" --path "$file" > "${stage:?Prepare the export first}/readback"
    diff -u "$SKILL_DIR/$file" "$stage/readback"
  done
  paperclipai skills audit "$SKILL_ID" --company-id "$COMPANY_ID"
)
```

A difference can be as small as a trailing newline. Inspect it before
continuing. If assignment is approved separately, inspect the agent first
with `paperclipai skills agent list "$AGENT_ID" --company-id "$COMPANY_ID"`.
Use `skills agent sync` with `--mode add` for the one approved skill.
Recheck the adapter's runtime state. For updates compare the new export
with the retained original and the current company copy. A project import
can reference live files, so confirm the source type before editing or
removing the staged folder.

## Cloudflare Agents without R2

Use a [code source](https://developers.cloudflare.com/agents/skills/sources/code/)
in an existing local Worker test. The [experimental API](https://developers.cloudflare.com/agents/skills/)
describes Agents SDK 0.32.0 and Think 0.23.0 or later. Check the project's
pinned exports first. The following conversion needs only Python. It maps
the worksheet and example into `references/`, preserves the graph and
license, and leaves evaluation fixtures out of runtime context.

```sh
python3 -B - "${SKILL_DIR:?Prepare the export first}" <<'PY'
import json, sys
from pathlib import Path
sys.path.insert(0, "scripts")
from validate_skills import parse_frontmatter

folder = Path(sys.argv[1])
entry = folder / "SKILL.md"
fields = parse_frontmatter(entry)
assert fields["name"] == "career-fit"
body = entry.read_text(encoding="utf-8").split("\n---\n", 1)[1]
resources = []
for old in ("references/portable-graph.json", "templates/worksheet.md", "examples/case.md", "LICENSE"):
    new = "references/" + Path(old).name
    body = body.replace("(" + old + ")", "(" + new + ")")
    resources.append({"path": new, "content": (folder / old).read_text(encoding="utf-8")})
skill = dict(name=fields["name"], description=fields["description"], body=body,
             license="MIT", resources=resources)
destination = folder.parent.parent / "career-fit.json"
with destination.open("x", encoding="utf-8") as file:
    json.dump({"id": "career-check", "skills": [skill]}, file, ensure_ascii=False)
print(destination)
PY
```

Use the printed JSON as the `input` argument in a local test that already
has these imports. The [catalog methods](https://developers.cloudflare.com/agents/tools/skills/)
can activate and read the resources directly. No script runner, model,
bucket or deployment is involved.

```js
import { loadSkillCatalog, manifest, renderSkillResource } from "agents/skills";

export async function checkCareerImport(input) {
  const catalog = await loadSkillCatalog([manifest(input)]);
  const name = "career-fit";
  if (catalog.diagnostics.length || catalog.skills.length !== 1 ||
      catalog.skills[0].skill.name !== name) throw new Error("Check catalog diagnostics");
  const result = catalog.activate(name);
  if (!result.ok || !result.value.includes("Evaluate a career move")) {
    throw new Error("Missing career instructions");
  }
  for (const { path, content } of input.skills[0].resources) {
    const file = await catalog.readResource({ name, path });
    if (!file.ok || !renderSkillResource(file.value).includes(content.trim())) {
      throw new Error("Missing or changed resource " + path);
    }
  }
  if (catalog.activate("application-prep").ok) throw new Error("Unexpected sibling");
  return catalog;
}
```

After an update, load a fresh catalog and repeat the content checks. The
first source wins duplicate names. A description-only comparison can miss
a changed resource. Keep the prior JSON until the replacement passes.

## Verification boundary

The [Paperclip check](../../scripts/check_paperclip_import.sh) reads a
local directory with the server importer and compares its source and file
inventory. The [Cloudflare check](../../scripts/check_cloudflare_import.sh)
activates a manifest through the Agents SDK, reads all four resources and
checks that the omitted skill is unavailable. Use disposable runners with
no account credentials. Neither check writes a company record, assigns an
agent, calls a model or deploys a Worker.
