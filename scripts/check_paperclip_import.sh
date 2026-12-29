#!/usr/bin/env bash
# Use the server's local directory importer without starting a server or writing a company record.
set -euo pipefail
[[ "${CI:-}" == true && "${GITHUB_ACTIONS:-}" == true && -d "${RUNNER_TEMP:?}" ]]
work="$(mktemp -d "$RUNNER_TEMP/paperclip.XXXXXXXX")"
trap 'rm -rf -- "$work"' EXIT
export HOME="$work" PAPERCLIP_HOME="$work/home" DO_NOT_TRACK=1
python3 scripts/portable_plugins.py --export "$work/skills" --plugin career --skill career-fit
cd "$work"
npm install --no-save --ignore-scripts --no-audit --no-fund --prefix "$work" @paperclipai/server@2026.1221.0

node --input-type=module <<'JS'
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { resolve } from "node:path";
import { readLocalSkillImportFromDirectory } from "./node_modules/@paperclipai/server/dist/services/company-skills.js";

const dir = resolve("skills/career-fit");
const imported = await readLocalSkillImportFromDirectory(
  "00000000-0000-4000-8000-000000000001", dir, { workspaceRoot: resolve("skills") }
);
assert.equal(imported.slug, "career-fit");
assert.equal(imported.sourceType, "local_path");
assert.equal(imported.markdown, await readFile(resolve(dir, "SKILL.md"), "utf8"));
const paths = imported.fileInventory.map(item => item.path);
for (const path of ["SKILL.md", "examples/case.md", "templates/worksheet.md", "references/portable-graph.json"]) {
  assert.ok(paths.includes(path), "Missing " + path);
}
assert.equal(paths.filter(path => path.endsWith("SKILL.md")).length, 1);
console.log("Paperclip imported one local skill with", paths.length, "files");
JS
