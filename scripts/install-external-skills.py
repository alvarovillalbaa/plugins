#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = SCRIPT_DIR.parent


def _default_asset(name: str, source_path: Path) -> Path:
    """Prefer assets shipped beside the project-local runtime helper."""

    runtime_asset = SCRIPT_DIR / name
    return runtime_asset if runtime_asset.exists() else source_path


DEFAULT_REGISTRY = _default_asset(
    "external-skills.yaml", ROOT / "references" / "external-skills.yaml"
)
DEFAULT_CHAIN_MAP = _default_asset(
    "skills-chaining-map.md", ROOT / "skills-chaining-map.md"
)
BACKTICK_REF_RE = re.compile(r"`([^`]+)`")
HEX_DIGEST_RE = re.compile(r"[0-9a-f]{64}")
COMPONENT_GRAPH_NAME = "component-graph.json"
SUPPORT_LOCK_NAME = ".plugin-support-lock.json"
RECEIPT_NAME = ".external-skill-receipt.json"
COMMIT = re.compile(r"[0-9a-f]{40}")
SKILL_NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


@dataclass(frozen=True)
class ExternalSkill:
    skill_id: str
    owner: str
    repo: str
    ref: str
    path: str
    install_name: str
    homepage: str
    domain: str
    provenance: str = "third-party"
    condition: str = ""

    def __post_init__(self) -> None:
        if not SKILL_NAME.fullmatch(self.skill_id) or not SKILL_NAME.fullmatch(self.install_name):
            raise ValueError(f"{self.skill_id}: invalid skill or install name")
        if self.path != "." and any(
            not re.fullmatch(r"[a-zA-Z0-9_.-]+", part) or part in {".", "..", ".git"}
            for part in self.path.split("/")
        ):
            raise ValueError(f"{self.skill_id}: unsafe source path")
        if (not re.fullmatch(r"https://[A-Za-z0-9.-]+(?:/[A-Za-z0-9_.-]+)+", self.repo)
                or any(part in {".", ".."} for part in self.repo.split("/"))):
            raise ValueError(f"{self.skill_id}: expected an HTTPS repository without credentials")

    def require_pin(self) -> None:
        if not COMMIT.fullmatch(self.ref):
            raise ValueError(f"{self.skill_id}: expected a full commit SHA for setup")


@dataclass(frozen=True)
class ProjectRuntimeState:
    agents_root: Path
    graph_path: Path
    support_lock_path: Path
    graph_text: str
    support_lock_text: str
    graph: dict[str, object]
    support_lock: dict[str, object]


def _clean_value(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        return value[1:-1]
    return value


def load_registry(path: Path = DEFAULT_REGISTRY) -> dict[str, ExternalSkill]:
    """Parse the constrained YAML shape used by references/external-skills.yaml."""
    if not path.exists():
        raise FileNotFoundError(f"registry not found: {path}")

    skills: dict[str, dict[str, str]] = {}
    current: str | None = None
    in_skills = False

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.rstrip()
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped == "skills:":
            in_skills = True
            continue
        if not in_skills:
            continue
        if line.startswith("  ") and not line.startswith("    ") and stripped.endswith(":"):
            current = stripped[:-1]
            if current in skills:
                raise ValueError(f"duplicate skill: {current}")
            skills[current] = {}
            continue
        if line.startswith("    ") and current and ":" in stripped:
            key, value = stripped.split(":", 1)
            if key in skills[current]:
                raise ValueError(f"{current}: duplicate field {key}")
            skills[current][key] = _clean_value(value)
            continue
        raise ValueError(f"unsupported registry line: {raw_line}")

    required = {"owner", "repo", "ref", "path", "install_name", "homepage", "domain"}
    parsed: dict[str, ExternalSkill] = {}
    source_registry = path.with_name("external-sources.yaml")
    citations = set()
    if source_registry.is_file():
        citations = set(re.findall(r"^  ([a-z0-9-]+):$", source_registry.read_text(encoding="utf-8"), re.M))
    install_names = set()
    for skill_id, data in skills.items():
        missing = sorted(required - set(data))
        if missing:
            raise ValueError(f"{skill_id}: missing required field(s): {', '.join(missing)}")
        if (skill_id in citations or data["install_name"] in citations
                or data.get("installable", "true") != "true"):
            raise ValueError(f"{skill_id}: conflicts with a reference-only source")
        if data["install_name"] in install_names:
            raise ValueError(f"{skill_id}: duplicate install name")
        install_names.add(data["install_name"])
        parsed[skill_id] = ExternalSkill(skill_id=skill_id, **{key: data[key] for key in required})
    return parsed


def chain_skill_ids(path: Path, chain_ids: list[str]) -> list[str]:
    """Return installable ids named by the External Chains table for internal skills."""
    if not chain_ids:
        return []
    if not path.exists():
        raise FileNotFoundError(f"chain map not found: {path}")

    wanted = set(chain_ids)
    found: set[str] = set()
    selected: list[str] = []
    in_external = False

    for raw in path.read_text(encoding="utf-8").splitlines():
        if raw.startswith("## External Chains"):
            in_external = True
            continue
        if raw.startswith("## ") and not raw.startswith("## External Chains"):
            if in_external:
                break
            continue
        if not in_external or not raw.startswith("| `"):
            continue

        cells = [cell.strip() for cell in raw.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        internal_names = BACKTICK_REF_RE.findall(cells[0])
        if not any(name in wanted for name in internal_names):
            continue
        found.update(name for name in internal_names if name in wanted)
        for token in BACKTICK_REF_RE.findall(cells[1]):
            if not token.startswith("external-source:"):
                selected.append(token.removeprefix("external-skill:"))

    missing = sorted(wanted - found)
    if missing:
        raise ValueError(f"unknown internal chain(s): {', '.join(missing)}")
    return list(dict.fromkeys(selected))


def selected_entries(
    registry: dict[str, ExternalSkill],
    all_skills: bool,
    skill_ids: list[str],
    chain_ids: list[str] | None = None,
    chain_map: Path = DEFAULT_CHAIN_MAP,
) -> list[ExternalSkill]:
    if all_skills:
        if skill_ids or chain_ids:
            raise ValueError("use --all without --skill or --chain")
        return [registry[key] for key in sorted(registry)]

    selected_ids = list(skill_ids)
    selected_ids.extend(
        skill_id
        for skill_id in chain_skill_ids(chain_map, chain_ids or [])
        if skill_id in registry
    )
    selected_ids = list(dict.fromkeys(selected_ids))
    if not selected_ids and not chain_ids:
        raise ValueError("select at least one skill with --skill, --chain, or use --all")

    unknown = [skill_id for skill_id in selected_ids if skill_id not in registry]
    if unknown:
        known = ", ".join(sorted(registry))
        raise ValueError(f"unknown external skill(s): {', '.join(unknown)}\nknown: {known}")
    return [registry[skill_id] for skill_id in selected_ids]


def target_root(agent: str, dest: str | None) -> Path:
    if dest:
        root = Path(dest).expanduser()
    elif agent == "codex":
        root = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")).expanduser() / "skills"
    elif agent in {"claude", "cursor"}:
        root = Path.home() / f".{agent}" / "skills"
    elif agent == "project":
        root = Path.cwd() / ".agents" / "skills"
    else:
        raise ValueError(f"unsupported agent: {agent}")
    if root.is_symlink() or root.parent.is_symlink():
        raise ValueError(f"refusing linked install root: {root}")
    return root.resolve()


def installed_skill(root: Path, name: str) -> bool:
    if not SKILL_NAME.fullmatch(name):
        raise ValueError(f"invalid install name: {name}")
    directory = root / name
    entry = directory / "SKILL.md"
    return not directory.is_symlink() and not entry.is_symlink() and entry.is_file()


def _sha256_text(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def _project_agents_root(skill_root: Path) -> Path:
    root = skill_root.expanduser().resolve()
    if root.name != "skills" or root.parent.name != ".agents":
        raise ValueError(
            "--agent project must target a project's .agents/skills directory "
            "so component-graph.json can be refreshed"
        )
    return root.parent


def _read_project_runtime_state(skill_root: Path) -> ProjectRuntimeState:
    agents_root = _project_agents_root(skill_root)
    graph_path = agents_root / COMPONENT_GRAPH_NAME
    support_lock_path = agents_root / SUPPORT_LOCK_NAME
    for label, path in (
        ("component graph", graph_path),
        ("managed support lock", support_lock_path),
    ):
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"project {label} is missing or unsafe: {path}")

    try:
        graph_text = graph_path.read_text(encoding="utf-8")
        graph = json.loads(graph_text)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"invalid project component graph {graph_path}: {exc}") from exc
    if (
        not isinstance(graph, dict)
        or graph.get("artifact_kind") != "component-relationship-graph"
        or graph.get("contract") != "references/component-graph.json"
        or not isinstance(graph.get("nodes"), list)
    ):
        raise ValueError(f"unsupported project component graph: {graph_path}")

    try:
        support_lock_text = support_lock_path.read_text(encoding="utf-8")
        support_lock = json.loads(support_lock_text)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(
            f"invalid managed support lock {support_lock_path}: {exc}"
        ) from exc
    files = support_lock.get("files") if isinstance(support_lock, dict) else None
    if (
        not isinstance(support_lock, dict)
        or support_lock.get("schema_version") != 1
        or not isinstance(files, dict)
    ):
        raise ValueError(f"unsupported managed support lock: {support_lock_path}")
    recorded_digest = files.get(COMPONENT_GRAPH_NAME)
    if not isinstance(recorded_digest, str) or not HEX_DIGEST_RE.fullmatch(
        recorded_digest
    ):
        raise ValueError(
            f"managed support lock has no valid {COMPONENT_GRAPH_NAME} digest: "
            f"{support_lock_path}"
        )
    if _sha256_text(graph_text) != recorded_digest:
        raise ValueError(
            f"refusing to overwrite locally modified managed support file: {graph_path}"
        )

    return ProjectRuntimeState(
        agents_root=agents_root,
        graph_path=graph_path,
        support_lock_path=support_lock_path,
        graph_text=graph_text,
        support_lock_text=support_lock_text,
        graph=graph,
        support_lock=support_lock,
    )


def _stage_text(path: Path, content: str) -> Path:
    descriptor, raw_temporary = tempfile.mkstemp(
        prefix=f".{path.name}.", dir=str(path.parent)
    )
    temporary = Path(raw_temporary)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        temporary.chmod(path.stat().st_mode & 0o777)
    except Exception:
        if temporary.exists():
            temporary.unlink()
        raise
    return temporary


def _replace_runtime_pair(
    state: ProjectRuntimeState, graph_text: str, support_lock_text: str
) -> None:
    graph_temporary = _stage_text(state.graph_path, graph_text)
    lock_temporary = _stage_text(state.support_lock_path, support_lock_text)
    graph_backup = _stage_text(state.graph_path, state.graph_text)
    lock_backup = _stage_text(state.support_lock_path, state.support_lock_text)
    graph_replaced = False
    lock_replaced = False
    try:
        os.replace(graph_temporary, state.graph_path)
        graph_replaced = True
        os.replace(lock_temporary, state.support_lock_path)
        lock_replaced = True
    except OSError:
        if lock_replaced:
            os.replace(lock_backup, state.support_lock_path)
        if graph_replaced:
            os.replace(graph_backup, state.graph_path)
        raise
    finally:
        for temporary in (
            graph_temporary,
            lock_temporary,
            graph_backup,
            lock_backup,
        ):
            if temporary and temporary.exists():
                temporary.unlink()


def refresh_project_runtime(skill_root: Path) -> bool:
    """Refresh external availability and the graph's managed-support digest."""

    state = _read_project_runtime_state(skill_root)
    skill_root = state.agents_root / "skills"
    nodes = state.graph["nodes"]
    assert isinstance(nodes, list)
    changed = False
    for raw_node in nodes:
        if not isinstance(raw_node, dict):
            raise ValueError(f"invalid node in project component graph: {state.graph_path}")
        node_id = raw_node.get("id")
        if not isinstance(node_id, str) or not node_id.startswith(("external-skill:", "external-source:")):
            continue
        install_name = raw_node.get("install_name")
        installable = node_id.startswith("external-skill:") and raw_node.get("installable", True) is True
        if not installable or not isinstance(install_name, str) or not install_name:
            # Reference-only external sources are graph relationships, not
            # install targets. They intentionally have no install_name and
            # must never become available from an unrelated local directory.
            installed = False
        else:
            installed = installed_skill(skill_root, install_name)
        if raw_node.get("installed") is not installed:
            raw_node["installed"] = installed
            changed = True

    if not changed:
        return False

    graph_text = json.dumps(
        state.graph, indent=2, sort_keys=False, ensure_ascii=False
    ) + "\n"
    files = state.support_lock["files"]
    assert isinstance(files, dict)
    files[COMPONENT_GRAPH_NAME] = _sha256_text(graph_text)
    support_lock_text = json.dumps(
        state.support_lock, indent=2, sort_keys=False, ensure_ascii=False
    ) + "\n"
    _replace_runtime_pair(state, graph_text, support_lock_text)
    return True


def cache_root() -> Path:
    configured = os.environ.get("PLUGIN_BUNDLE_EXTERNAL_SKILLS_CACHE")
    if configured:
        return Path(configured).expanduser().resolve()
    return (Path.home() / ".cache" / "plugin-bundle" / "external-skills").resolve()


def cache_dir_for(skill: ExternalSkill) -> Path:
    return cache_root() / f"{_sha256_text(skill.repo)}-{skill.ref}"


def run(cmd: list[str], *, cwd: Path | None = None) -> None:
    subprocess.run(cmd, cwd=str(cwd) if cwd else None, check=True)


def sync_repo(skill: ExternalSkill, *, dry_run: bool) -> Path:
    skill.require_pin()
    destination = cache_dir_for(skill)
    if dry_run:
        return destination

    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.is_symlink():
        raise ValueError(f"unsafe cache: {destination}")
    if not destination.exists():
        # A commit ID need not be the name of any advertised branch or tag.
        with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
            checkout = Path(temp) / "checkout"
            run(["git", "init", "--quiet", str(checkout)])
            run(["git", "fetch", "--quiet", "--no-tags", "--depth", "1",
                 skill.repo, skill.ref], cwd=checkout)
            run(["git", "checkout", "--quiet", "--detach", "FETCH_HEAD"], cwd=checkout)
            verify_checkout(checkout, skill)
            checkout.rename(destination)
    else:
        verify_checkout(destination, skill)
    return destination


def verify_checkout(directory: Path, skill: ExternalSkill) -> None:
    git_dir = directory / ".git"
    if git_dir.is_symlink() or not git_dir.is_dir():
        raise ValueError(f"invalid cache: {directory}")
    revision = subprocess.check_output(
        ["git", "rev-parse", "--verify", "HEAD^{commit}"], cwd=directory, text=True
    ).strip()
    if revision != skill.ref:
        raise ValueError(f"{skill.skill_id}: checkout does not match pinned revision")
    if subprocess.check_output(
        ["git", "status", "--porcelain", "--untracked-files=all", "--ignored"], cwd=directory
    ):
        raise ValueError(f"refusing modified external cache: {directory}")


def file_digests(directory: Path) -> dict[str, str]:
    files = {}
    for path in sorted(directory.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"linked external skill asset: {path}")
        if path.is_file() and path != directory / RECEIPT_NAME:
            files[path.relative_to(directory).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return files


def install_skill(skill: ExternalSkill, root: Path, *, dry_run: bool, force: bool) -> str:
    skill.require_pin()
    destination = root / skill.install_name
    if root.is_symlink() or destination.is_symlink():
        raise ValueError(f"unsafe install destination: {destination}")
    staged = destination.exists()
    if staged:
        if not force:
            return f"exists, skipped {skill.skill_id}: {destination} (use --force to stage for review)"
        incoming = root.parent / ".external-incoming"
        destination = incoming / f"{skill.install_name}-{skill.ref}"
        if incoming.is_symlink() or destination.is_symlink():
            raise ValueError(f"unsafe incoming destination: {destination}")
        if destination.exists():
            return f"incoming exists, preserved {skill.skill_id}: {destination}"

    if dry_run:
        action = "stage" if staged else "install"
        return f"would {action} {skill.skill_id}: {skill.repo}@{skill.ref}:{skill.path} -> {destination}"

    repo_dir = sync_repo(skill, dry_run=False)
    source = repo_dir / skill.path
    if source.resolve() != repo_dir.resolve() / skill.path or source.is_symlink():
        raise ValueError(f"{skill.skill_id}: unsafe source directory")
    if not (source / "SKILL.md").is_file() or (source / "SKILL.md").is_symlink():
        raise FileNotFoundError(f"{skill.skill_id}: missing or unsafe SKILL.md at {source}")
    if not (source / "SKILL.md").read_text(encoding="utf-8").strip():
        raise ValueError(f"{skill.skill_id}: empty SKILL.md")
    if (source / RECEIPT_NAME).exists() or (source / RECEIPT_NAME).is_symlink():
        raise ValueError("reserved external receipt name in source")
    if destination.resolve().is_relative_to(repo_dir.resolve()):
        raise ValueError("install target overlaps the source checkout")

    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        candidate = Path(temp) / "skill"
        shutil.copytree(source, candidate, symlinks=True,
                        ignore=shutil.ignore_patterns(".git", ".DS_Store", ".playwright-mcp", "__pycache__"))
        receipt = {
            "schema_version": 1, "skill_id": skill.skill_id, "repository": skill.repo,
            "resolved_revision": skill.ref, "source_path": skill.path,
            "install_name": skill.install_name, "files": file_digests(candidate),
        }
        (candidate / RECEIPT_NAME).write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
        if destination.exists() or destination.is_symlink():
            raise ValueError(f"destination appeared during installation: {destination}")
        candidate.rename(destination)
    action = "staged for review, existing install preserved" if staged else "installed"
    return f"{action} {skill.skill_id}@{skill.ref}: {destination}"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Install pinned external Agent Skills.")
    parser.add_argument("--registry", default=str(DEFAULT_REGISTRY), help="Path to external-skills.yaml")
    parser.add_argument("--all", action="store_true", help="Install every registry entry")
    parser.add_argument("--skill", action="append", default=[], help="External skill id to install")
    parser.add_argument("--chain", action="append", default=[], help="Internal skill id whose external chain should be installed")
    parser.add_argument("--chain-map", default=str(DEFAULT_CHAIN_MAP), help="Path to skills-chaining-map.md")
    parser.add_argument(
        "--agent",
        choices=["codex", "claude", "cursor", "project"],
        default="project",
        help="Destination agent layout (default: project-local .agents/skills)",
    )
    parser.add_argument("--dest", help="Override destination skill directory")
    parser.add_argument("--dry-run", action="store_true", help="Print planned actions without installing")
    parser.add_argument("--force", action="store_true", help="Stage refresh outside skills/ and preserve local edits")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        registry = load_registry(Path(args.registry).expanduser().resolve())
        skills = selected_entries(
            registry,
            args.all,
            args.skill,
            args.chain,
            Path(args.chain_map).expanduser().resolve(),
        )
        if not skills:
            print("No installable external skills selected. Reference-only sources are skipped.")
            return 0
        for skill in skills:
            skill.require_pin()
        root = target_root(args.agent, args.dest)
        project_install = args.agent == "project" and not args.dry_run
        if project_install:
            _read_project_runtime_state(root)
        runtime_changed = False
        for skill in skills:
            print(install_skill(skill, root, dry_run=args.dry_run, force=args.force))
            if project_install:
                runtime_changed = refresh_project_runtime(root) or runtime_changed
        if runtime_changed:
            print(
                "refreshed external install state: "
                f"{root.parent / COMPONENT_GRAPH_NAME}"
            )
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
