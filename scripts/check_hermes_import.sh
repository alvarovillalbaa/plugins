#!/usr/bin/env bash
# Read a disposable skill library through the upstream Hermes discovery code.
set -euo pipefail
[[ "${CI:-}" == true && "${GITHUB_ACTIONS:-}" == true && -d "${RUNNER_TEMP:?}" ]]
work="$(mktemp -d "$RUNNER_TEMP/hermes.XXXXXXXX")"
trap 'rm -rf -- "$work"' EXIT
export HOME="$work" HERMES_HOME="$work/.hermes" DO_NOT_TRACK=1
mkdir -p "$HERMES_HOME" "$work/upstream"
python3 scripts/portable_plugins.py --export "$HERMES_HOME/skills" --plugin career --skill career-fit
revision=fe2b0d8c87866ebfaafd74b2e5325b6015909344
curl --fail --silent --show-error --retry 2 \
  "https://codeload.github.com/NousResearch/hermes-agent/tar.gz/$revision" |
  tar -xz --strip-components=1 -C "$work/upstream"
python3 -m pip install --only-binary=:all: --no-deps --disable-pip-version-check \
  --target "$work/deps" ruamel.yaml==0.18.16 ruamel.yaml.clib==0.2.15
cd "$work/upstream"
PYTHONPATH="$work/deps" python3 -B - <<'PY'
import json
import os
from pathlib import Path
from agent.skill_utils import iter_installed_skill_mds, parse_frontmatter, skill_matches_platform, yaml_load

root = Path(os.environ["HERMES_HOME"]) / "skills"
files = list(iter_installed_skill_mds(root))
assert files == [root / "career-fit" / "SKILL.md"], files
content = files[0].read_text()
fields, body = parse_frontmatter(content)
assert fields == yaml_load(content.split("---", 2)[1])
assert fields["name"] == "career-fit" and skill_matches_platform(fields)
assert "Evaluate a career move" in body
graph = json.loads((files[0].parent / "references/portable-graph.json").read_text())
assert graph["component"] == "skill:career/career-fit"
print("Hermes discovered a matching local skill and read its frontmatter and instructions")
PY
