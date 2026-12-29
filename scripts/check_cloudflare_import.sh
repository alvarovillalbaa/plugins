#!/usr/bin/env bash
# Cloudflare Agents SDK code source, without a Worker, R2 or model call.
set -euo pipefail
[[ "${CI:-}" == true && "${GITHUB_ACTIONS:-}" == true && -d "${RUNNER_TEMP:?}" ]]
work="$(mktemp -d "$RUNNER_TEMP/cloudflare.XXXXXXXX")"
trap 'rm -rf -- "$work"' EXIT
export HOME="$work" DO_NOT_TRACK=1
python3 scripts/portable_plugins.py --export "$work/skills" --plugin career --skill career-fit
python3 - "$work" <<'PY'
import json
from pathlib import Path
import sys
sys.path.insert(0, "scripts")
from validate_skills import parse_frontmatter

folder = Path(sys.argv[1]) / "skills/career-fit"
entry = folder / "SKILL.md"
fields = parse_frontmatter(entry)
assert fields["name"] == "career-fit"
body = entry.read_text().split("\n---\n", 1)[1]
resources = []
for old in ("references/portable-graph.json", "templates/worksheet.md", "examples/case.md", "LICENSE"):
    new = "references/" + Path(old).name
    body = body.replace("(" + old + ")", "(" + new + ")")
    resources.append({"path": new, "content": (folder / old).read_text()})
skill = dict(name=fields["name"], description=fields["description"], body=body,
             license="MIT", resources=resources)
(Path(sys.argv[1]) / "manifest.json").write_text(json.dumps({"id": "career-check", "skills": [skill]}))
PY
cd "$work"
npm install --prefix "$work" --ignore-scripts --no-save --no-audit --no-fund agents@0.38.1
node --input-type=module <<'JS'
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { loadSkillCatalog, manifest, renderSkillResource } from "agents/skills";
const input = JSON.parse(await readFile("manifest.json", "utf8"));
const catalog = await loadSkillCatalog([manifest(input)]);
assert.deepEqual(catalog.diagnostics, []);
assert.deepEqual(catalog.skills.map(entry => entry.skill.name), ["career-fit"]);
const result = catalog.activate("career-fit");
assert.ok(result.ok && result.value.includes("Evaluate a career move"));
assert.equal(catalog.activate("application-prep").ok, false);
for (const { path, content } of input.skills[0].resources) {
  const file = await catalog.readResource({ name: "career-fit", path });
  assert.ok(file.ok && renderSkillResource(file.value).includes(content.trim()), path);
}
console.log("Cloudflare activated one skill, read all four resources and rejected its absent sibling");
JS
