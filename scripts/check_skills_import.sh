#!/usr/bin/env bash
# Cursor's official validator and Vercel Skills' isolated project copies.
set -euo pipefail
[[ "${CI:-}" == true && "${GITHUB_ACTIONS:-}" == true && -d "${RUNNER_TEMP:?}" ]]
work="$(mktemp -d "$RUNNER_TEMP/skill-import.XXXXXXXX")"
trap 'rm -rf -- "$work"' EXIT
export HOME="$work" DISABLE_TELEMETRY=1 DO_NOT_TRACK=1

python3 scripts/portable_plugins.py --export "$work/cursor" --marketplace cursor
revision=46216072ac5750f782f95bb325b4d12b7c3ae9c9
curl --fail --silent --show-error --retry 2 \
  "https://raw.githubusercontent.com/cursor/plugin-template/$revision/scripts/validate-template.mjs" \
  -o "$work/check.mjs"
(
  cd "$work"
  echo '826f55f546ce59500a6e3d7d32a15d90f3373cecc3b41486e75ae28b60647a4a  check.mjs' | sha256sum --check
  cd cursor
  node ../check.mjs
)

python3 scripts/portable_plugins.py --export "$work/standalone" --plugin system --skill agentic-graphs
npm install --prefix "$work/client" --no-save --ignore-scripts --no-audit --no-fund skills@1.13.1

for agent in codex claude-code cursor hermes-agent openclaw; do
  project="$work/project-$agent"
  mkdir "$project"
  (
    cd "$project"
    "$work/client/node_modules/.bin/skills" add "$work/standalone" \
      --skill agentic-graphs --agent "$agent" --copy --yes
    mapfile -t installed < <(find . -type f -path '*/agentic-graphs/SKILL.md')
    test "${#installed[@]}" -eq 1
    cd "$(dirname "${installed[0]}")"
    for file in SKILL.md references/portable-graph.json scripts/validate_checkpoint.py examples/release-checkpoint.json; do
      cmp "$file" "$work/standalone/agentic-graphs/$file"
    done
    python3 scripts/validate_checkpoint.py examples/release-checkpoint.json > "$work/result.json"
    python3 -c 'import json,sys; assert json.load(open(sys.argv[1]))["status"]=="complete"' "$work/result.json"
    echo "Verified $agent project copy and replay"
  )
done
