#!/usr/bin/env python3
"""Compare host skill references with a candidate catalog without rewriting prompts."""
import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

TOKEN = re.compile(r"\$([a-z][a-z0-9-]*):([a-z][a-z0-9-]*)(?![\w-])")


def audit(catalog, definitions, baseline=None):
    """Report each changed reference once. Never infer a rename or copy a prompt."""
    owners = defaultdict(set)
    known_packages = set()
    for plugin in catalog["plugins"]:
        known_packages.add(plugin["id"])
        for skill in plugin["skills"]:
            owners[skill["name"]].add(plugin["id"])
    if baseline:
        known_packages.update(plugin["id"] for plugin in baseline["plugins"])
    changes = []
    statuses = Counter()
    for key, status, prompt in definitions:
        statuses[status] += 1
        counts = Counter(TOKEN.findall(prompt))
        findings = []
        for (package, skill), count in sorted(counts.items()):
            if package in owners[skill]:
                continue
            targets = sorted(owners[skill])
            suggestion = f"${targets[0]}:{skill}" if package in known_packages and len(targets) == 1 else None
            findings.append({"reference": f"${package}:{skill}", "occurrences": count,
                             "proposal": suggestion, "decision": "verify-discovery" if suggestion else "review-owner"})
        if findings:
            changes.append({"id": key, "status": status, "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(),
                            "changes": findings})
    return {"statuses": dict(statuses), "affected": len(changes), "proposals": changes}


def read_definitions(root):
    import tomllib
    for path in sorted(root.glob("*/automation.toml")):
        if path.is_symlink() or path.parent.is_symlink() or not path.is_file():
            raise ValueError(f"unsafe definition: {path.name}")
        record = tomllib.loads(path.read_text(encoding="utf-8"))
        yield record["id"], record["status"], record["prompt"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("definitions", type=Path, help="directory with one automation.toml per subdirectory")
    parser.add_argument("--baseline", type=Path, help="earlier catalog to establish prior ownership")
    parser.add_argument("--details", action="store_true", help="include private IDs and proposed replacements")
    args = parser.parse_args()
    catalog = Path(__file__).resolve().parents[1] / "catalog.json"
    baseline = json.loads(args.baseline.read_text()) if args.baseline else None
    result = audit(json.loads(catalog.read_text()), read_definitions(args.definitions), baseline)
    if not result["statuses"]:
        parser.error("no local definitions found")
    if not args.details:
        result.pop("proposals")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
