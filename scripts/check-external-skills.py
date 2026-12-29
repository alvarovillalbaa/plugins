#!/usr/bin/env python3
from __future__ import annotations

import argparse
import importlib.util
import json
import shlex
import sys
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INSTALLER = ROOT / "scripts" / "install-external-skills.py"
DEFAULT_REGISTRY = ROOT / "references" / "external-skills.yaml"
DEFAULT_CHAIN_MAP = ROOT / "skills-chaining-map.md"


def load_installer():
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("external_skill_installer", INSTALLER)
    if not spec or not spec.loader:
        raise RuntimeError(f"cannot load installer module: {INSTALLER}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Check external Agent Skill availability.")
    parser.add_argument("--registry", default=str(DEFAULT_REGISTRY), help="Path to external-skills.yaml")
    parser.add_argument("--all", action="store_true", help="Check every registry entry")
    parser.add_argument("--skill", action="append", default=[], help="External skill id to check")
    parser.add_argument("--chain", action="append", default=[], help="Internal skill id whose external chain should be checked")
    parser.add_argument("--chain-map", default=str(DEFAULT_CHAIN_MAP), help="Path to skills-chaining-map.md")
    parser.add_argument(
        "--agent",
        choices=["codex", "claude", "cursor", "project"],
        default="codex",
        help="Destination agent layout",
    )
    parser.add_argument("--dest", help="Override destination skill directory")
    parser.add_argument("--offline", action="store_true", help="Only check local install state")
    parser.add_argument("--network", action="store_true", help="Also verify upstream refs and skill paths")
    return parser


def verify_network(installer, skill) -> tuple[bool, str]:
    """Read the entry at the pinned revision without checkout, install or cache writes."""
    try:
        skill.require_pin()
        if not skill.repo.startswith("https://github.com/"):
            return False, "network checks require a GitHub repository"
        repository = skill.repo.removeprefix("https://github.com/").removesuffix(".git")
        entry = (Path(skill.path) / "SKILL.md").as_posix()
        url = f"https://raw.githubusercontent.com/{repository}/{skill.ref}/{entry}"
        with urllib.request.urlopen(url, timeout=20) as response:
            if response.geturl() != url:
                return False, "unexpected redirect from pinned source"
            body = response.read(1024 * 1024 + 1)
            if len(body) > 1024 * 1024 or not body.decode("utf-8").strip():
                return False, "empty or oversized SKILL.md"
        return True, f"upstream entry readable at {skill.ref}"
    except (OSError, ValueError) as exc:
        return False, f"upstream failed: {exc}"


def installation_proof(installer, directory: Path, skill) -> str:
    receipt = directory / installer.RECEIPT_NAME
    if receipt.is_symlink() or not receipt.is_file():
        return "revision unverified (no safe receipt)"
    try:
        data = json.loads(receipt.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or data.get("schema_version") != 1:
            return "invalid receipt"
        if (data.get("repository"), data.get("skill_id"), data.get("install_name"),
            data.get("source_path")) != (skill.repo, skill.skill_id, skill.install_name, skill.path):
            return "receipt source differs from registry"
        revision = data.get("resolved_revision")
        if not isinstance(revision, str) or not installer.COMMIT.fullmatch(revision):
            return "invalid receipt"
        changes = []
        if revision != skill.ref:
            changes.append("registry revision differs")
        if data.get("files") != installer.file_digests(directory):
            changes.append("local content differs from receipt")
        return ", ".join([f"receipt revision {revision}", *changes])
    except (OSError, ValueError):
        return "invalid receipt or unsafe local files"


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.offline and args.network:
        parser.error("use either --offline or --network, not both")

    try:
        return check(args, load_installer())
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


def check(args, installer) -> int:
    registry = installer.load_registry(Path(args.registry).expanduser().resolve())
    check_all = args.all or (not args.skill and not args.chain)
    skills = installer.selected_entries(
        registry,
        check_all,
        args.skill,
        args.chain,
        Path(args.chain_map).expanduser().resolve(),
    )
    if not skills:
        print("No installable external skills selected. Reference-only sources are skipped.")
        return 0
    root = installer.target_root(args.agent, args.dest)

    missing: list[str] = []
    failures = 0

    for skill in skills:
        installed = root / skill.install_name / "SKILL.md"
        local_ok = installer.installed_skill(root, skill.install_name)
        status = "installed" if local_ok else "missing"
        details = [status]
        if local_ok:
            details.append(installation_proof(installer, installed.parent, skill))
        else:
            missing.append(skill.skill_id)
        if args.network:
            ok, message = verify_network(installer, skill)
            details.append(message)
            if not ok:
                failures += 1
        print(f"{skill.skill_id}: {', '.join(details)}")

    if missing:
        print()
        print("Install missing skills with:")
        for skill_id in missing:
            command = ["python3", str(INSTALLER), "--skill", skill_id, "--agent", args.agent]
            if args.registry != str(DEFAULT_REGISTRY):
                command.extend(["--registry", args.registry])
            if args.dest:
                command.extend(["--dest", args.dest])
            print(f"  {shlex.join(command)}")

    if failures:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
