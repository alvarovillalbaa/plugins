#!/usr/bin/env python3
"""Regenerate the Skills Graph table from component-owned routing declarations."""
import argparse
from pathlib import Path

import skillctl


def render(root: Path) -> str:
    path = root / "skills-chaining-map.md"
    intro, marker, _ = path.read_text(encoding="utf-8").partition("## Chains\n")
    if not marker:
        raise ValueError(f"{path}: missing Chains section")

    def labels(items):
        return ", ".join(f"`{item}`" for item in items) or "—"

    rows = [intro + marker.rstrip()]
    for plugin in skillctl.department_dirs(root):
        rows.extend(["", "### " + skillctl.department_display_name(plugin), "",
                     "| Parent | Children | Chains To |", "| --- | --- | --- |"])
        for entry in sorted((plugin / "skills").glob("*/SKILL.md")):
            children = skillctl.skill_children_section(entry)
            routes = skillctl.direct_chain_rule_list(entry)
            if set(routes) & set(children) or len(set(routes)) != len(routes):
                raise ValueError(f"{entry}: duplicate route or child")
            rows.append(f"| `{entry.parent.name}` | {labels(children)} | {labels(routes)} |")
    return "\n".join(rows) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    path = root / "skills-chaining-map.md"
    expected = render(root)
    if args.check:
        if path.read_text(encoding="utf-8") != expected:
            raise SystemExit("Stale skill routes. Run python3 scripts/skill_routes.py")
    else:
        path.write_text(expected, encoding="utf-8")
