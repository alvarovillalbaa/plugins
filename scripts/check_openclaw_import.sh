#!/usr/bin/env bash
# Use a private, disposable workspace. No gateway, marketplace upload or model.
set -euo pipefail
[[ "${CI:-}" == true && "${GITHUB_ACTIONS:-}" == true && -d "${RUNNER_TEMP:?}" ]]
work="$(mktemp -d "$RUNNER_TEMP/openclaw.XXXXXXXX")"
trap 'rm -rf -- "$work"' EXIT
export HOME="$work" OPENCLAW_STATE_DIR="$work/.openclaw" DO_NOT_TRACK=1
export OPENCLAW_NO_RESPAWN=1 OPENCLAW_DISABLE_BONJOUR=1
workspace="$OPENCLAW_STATE_DIR/workspace"
mkdir -p "$workspace"
python3 scripts/portable_plugins.py --export "$workspace/skills" --plugin career --skill career-fit
npm install --no-save --ignore-scripts --no-audit --no-fund --prefix "$work/client" openclaw@2026.12.23
cd "$workspace"
"$work/client/node_modules/.bin/openclaw" skills info career-fit --json > "$work/info.json"
python3 - "$work/info.json" <<'PY'
import sys,json
from pathlib import Path
record = json.loads(Path(sys.argv[1]).read_text())
assert record["name"] == "career-fit" and record["eligible"] is True, sorted(record)
entry = Path(record["filePath"])
assert entry.resolve() == Path("skills/career-fit/SKILL.md").resolve()
assert record["description"] in entry.read_text()
graph = json.loads((entry.parent / "references/portable-graph.json").read_text())
assert graph["component"] == "skill:career/career-fit"
print("OpenClaw discovered the eligible career-fit workspace skill and its matching graph")
PY
