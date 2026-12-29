#!/usr/bin/env python3
"""Generate Agent Plugins 1.1.0 manifests and isolated, skills-first packages."""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
from pathlib import Path
from urllib.parse import quote, unquote

import generate_discovery_catalog as catalog
from validate_skills import parse_frontmatter, validate_skill

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = "https://agent-plugins.org/schemas/1.1.0/plugin.schema.json"
NAMESPACE = f"io.github.{catalog.REPOSITORY.partition('/')[0].lower()}.plugins"
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
LINK = re.compile(r"(?:\]\(\s*|^ {0,3}\[[^\]]+\]:\s*(?![\[\{]))<?([^\s)>]+)")
INLINE_PATH = re.compile(r"(?<!\[)`((?:\.\./)+[a-zA-Z0-9._/-]+)`")
PUBLIC = {"references", "scripts", "templates", "examples", "assets", "evals"}
GRAPH_FILE = "references/portable-graph.json"
PRIVATE = re.compile(
    r"(?im)^\s*-----BEGIN (?:\w+ )*PRIVATE KEY-----|\b(?:sk-(?:proj-)?|github_pat_|gh[pousr]_)[a-z0-9_-]{24,}"
    r"|\bAKIA[A-Z0-9]{16}\b|\b(?:api[_-]?key|secret|password|token)\s*[:=]\s*['\"]?[a-z0-9_+-]{24,}\b(?!\()"
)


def public(path: Path) -> bool:
    return all(not p.startswith(".") and p.lower() not in {
        "private", "generated", "node_modules", "__pycache__", "credentials.json", "secrets.json",
        "local", "secrets", "credentials", "id_rsa", "id_ed25519",
    } and ".local." not in p.lower() and not p.lower().endswith(".local") for p in path.parts) and path.suffix.lower() not in {
        ".key", ".pem", ".p12", ".pfx", ".pyc", ".env", ".db", ".sqlite", ".log",
    }


def safe_text(root: Path, source: Path) -> str:
    if source.resolve() != source or not source.is_relative_to(root) or not source.is_file() or source.stat().st_nlink > 1:
        raise ValueError(f"unsafe package input: {source}")
    text = source.read_text(encoding="utf-8")
    if PRIVATE.search(text):
        raise ValueError(f"review possible credential in {source}")
    return text


def manifest(directory: Path) -> tuple[dict, list[str]]:
    source = directory / "profile.yaml"
    profile = catalog.parse_top_level_yaml(safe_text(directory.parent, source), source)
    name = catalog.required_string(profile, "slug", source)
    skills = catalog.list_field(profile, "skills", source)
    actual = {p.parent.name for p in (directory / "skills").glob("*/SKILL.md")}
    if (name != directory.name or len(name) > 64 or not SLUG.fullmatch(name) or not skills or set(skills) != actual
            or len(skills) != len(set(skills)) or any(not SLUG.fullmatch(s) for s in skills)):
        raise ValueError(f"invalid profile name or skill inventory: {source}")
    return {
        "$schema": SCHEMA,
        "name": name,
        "displayName": name.replace("-", " ").title().replace("Ai ", "AI "),
        "version": catalog.required_string(profile, "version", source),
        "description": catalog.required_string(profile, "mission", source),
        "author": {"name": "Agent Company"},
        "repository": catalog.REPOSITORY_URL,
        "license": "MIT",
        "extensions": {NAMESPACE: {
            "component": f"plugin:{name}",
            "skillsGraph": catalog.raw_url("component-graph.json"),
            "activation": "host-selected",
        }},
    }, skills


def graph_notes(graph: dict, plugin: str, skills: list[str]) -> dict[str, dict]:
    """Keep direct routes local without copying the entire catalog into every skill."""
    nodes = {node["id"]: node for node in graph["nodes"]}
    selected = {f"skill:{plugin}/{name}" for name in skills}
    if not selected <= nodes.keys():
        raise ValueError(f"missing skill in component graph: {sorted(selected - nodes.keys())}")
    routes = {key: [] for key in selected}
    for edge in graph["edges"]:
        if edge["from"] not in selected:
            continue
        target = nodes.get(edge["to"])
        if not target:
            raise ValueError(f"missing graph target: {edge['to']}")
        candidate = {k: edge[k] for k in ("to", "relation", "execution", "condition", "action",
                                         "required", "missing") if k in edge}
        candidate["bundled"] = edge["to"] in selected
        for key in ("provenance", "ref", "homepage", "authority"):
            if key in target:
                candidate[key] = target[key]
        routes[edge["from"]].append(candidate)
    return {nodes[key]["name"]: {
        "component": key,
        "semantics": graph["semantics"],
        "resolution": graph["resolution"],
        "usage": [
            "Apply the current request or reviewed workspace definition. Only the host authorizes work.",
            "Check each condition and actual availability. Bundled means present in the export only. "
            "Reading a link never authorizes a fetch, installation or execution.",
            "Follow relevant links once per component. Report cycles. Skip missing optional methods with "
            "a reason. Pause only the branches that need a missing requirement.",
            "Select owners, checks, gates and write scopes. Respect sequential dependencies. Serialize "
            "overlapping writes. Claim effects and reconcile unknown outcomes before retry.",
            "Keep work ID, source versions, decisions, evidence, effects, limits used, blockers and next "
            "owner in the approved private record. Keep paused jobs paused. Never store secrets.",
            "Resume only after checking authority and evidence. Reopen stale work and its dependents only. "
            "Preserve prior evidence. Join current selected outputs and verify the combined result.",
            "Carry spent limits across handoffs. Without limits allow one supervised pass with no spend. "
            "Require limits before retry or unattended execution.",
        ],
        "candidates": routes[key],
    } for key in selected}


def skill_text(text: str, source: Path) -> str:
    errors = validate_skill(source)
    if errors:
        raise ValueError(f"{source}: {errors[0]}")
    # Keep only Agent Skills fields. Native hook registrations stay in their adapter.
    header, body = text[4:].split("\n---\n", 1)
    header = re.sub(r"(?m)^(?:hooks|version):[^\n]*(?:\n[ \t]+[^\n]*)*\n?", "", header)
    note = ("Use one skill for a direct task and a bounded loop for serial refinement. "
            f"For dependencies, branches, approvals, joins or handoffs, consult the [Skills Graph]({GRAPH_FILE}). "
            "References grant no authority. Use the host's available capabilities. "
            "Managed project files apply only when present. Repository setup needs an approved checkout.")
    if "\nhooks:" in text.partition("\n---\n")[0]:
        note += " The native hook registration described below is absent from this portable edition."
    return f"---\n{header.rstrip()}\n---\n\n{note}\n\n{body.lstrip()}"


def rewrite_links(text: str, transform, inline=None) -> str:
    """Rewrite actual Markdown destinations, leaving code samples intact."""
    rendered = []
    fence = None
    for line in text.splitlines(keepends=True):
        marker = line.lstrip()[:3]
        if marker in {"```", "~~~"}:
            fence = None if fence == marker else fence or marker
        if not fence and inline and "../" in line:
            line = INLINE_PATH.sub(lambda m: "`" + inline(m[1]) + "`", line)
        if not fence and ("](" in line or "]:" in line):
            spans = [(m.start(), m.end()) for m in re.finditer(r"`[^`\n]*`", line)]

            def rewrite(match):
                raw = match[1]
                if ('"' in raw or any(a <= match.start(1) < b for a, b in spans)
                        or raw.startswith(("https://", "http://", "mailto:", "app://", "#"))):
                    return match[0]
                value, sep, fragment = raw.partition("#")
                path = unquote(value)
                if path.startswith("/") or "\\" in path or ":" in path:
                    raise ValueError(f"unsafe local link {value}")
                return match[0][:-len(raw)] + transform(path) + sep + fragment

            line = LINK.sub(rewrite, line)
        rendered.append(line)
    return "".join(rendered)


def package(directory: Path, output: Path, skills: list[str], *, graph: dict, single=False, marketplace=None) -> None:
    """Copy only approved source surfaces. Follow shared reference files, never other plugins."""
    root = directory.parent
    notes = graph_notes(graph, directory.name, skills)
    source_base = directory / "skills" / skills[0] if single else directory
    resource_base = Path("references/portable-resources" if single else "skills/_support")
    pending = {root / "LICENSE": Path("LICENSE")}
    if not single:
        entry = Path(f".{marketplace}-plugin/plugin.json" if marketplace else "plugin.json")
        pending[directory / entry] = entry
    for skill in skills:
        base = directory / "skills" / skill
        if base.resolve() != base or not (base / "SKILL.md").is_file():
            raise ValueError(f"missing or unsafe skill: {base}")
        graph_path = output / base.relative_to(source_base) / GRAPH_FILE
        graph_path.parent.mkdir(exist_ok=True, parents=True)
        with graph_path.open("x", encoding="utf-8") as file:
            file.write(json.dumps(notes[skill], ensure_ascii=False, indent=2) + "\n")
        for path in base.rglob("*"):
            rel = path.relative_to(base)
            if not public(rel):
                continue
            if path.is_symlink():
                raise ValueError(f"symlink in skill: {path}")
            if path.is_file() and (rel.parts[0] in PUBLIC or rel.name in {
                "SKILL.md", "README.md", "personalization.schema.json", "personalize.example.yml",
            }):
                pending[path] = path.relative_to(source_base)
    copied = set()
    while pending:
        source, relative = pending.popitem()
        if source in copied:
            continue
        copied.add(source)
        text = safe_text(root, source)
        if source.suffix == ".json" and source.parent == root / "references":
            data = json.loads(text)
            schema = data.get("$schema", "") if isinstance(data, dict) else ""
            if schema and not schema.startswith("https://"):
                if not re.fullmatch(r"\.\./schemas/[a-z0-9-]+\.schema\.json", schema):
                    raise ValueError(f"unsupported schema path: {source}")
                ref = Path("schemas") / Path(schema).name
                pending[root / ref] = resource_base / ref

        def link(raw: str) -> str:
            target = Path(os.path.abspath(source.parent / raw))
            if not target.is_relative_to(root) or target.resolve() != target:
                raise ValueError(f"link outside source or symlink: {source} -> {raw}")
            rel = target.relative_to(root)
            if not public(rel):
                raise ValueError(f"private link: {source} -> {raw}")
            if not target.exists():
                raise ValueError(f"missing link: {source} -> {raw}")
            if target.is_relative_to(source_base if single else directory / "skills"):
                destination = target.relative_to(source_base)
            elif (target.is_file() and (rel.parts[0] == "references" or rel == Path("skills-chaining-map.md")
                  or (len(rel.parts) >= 5 and rel.parts[1] == "skills" and rel.parts[3] in PUBLIC))):
                destination = resource_base / rel
                pending[target] = destination
            else:
                return catalog.github_url(rel.as_posix(), directory=target.is_dir())
            return quote(Path(os.path.relpath(destination, relative.parent)).as_posix(), safe="/")

        if source.suffix == ".md":
            def inline(raw):
                # Supporting docs can include conceptual paths in code spans.
                # Resolve real resources and require entry points to resolve.
                candidate = Path(os.path.abspath(source.parent / raw))
                if source.name == "SKILL.md" or (candidate.is_relative_to(root) and candidate.exists()):
                    return link(raw)
                return raw

            text = rewrite_links(text, link, inline)
            if source.name == "SKILL.md":
                text = skill_text(text, source)
        destination = output / relative
        destination.parent.mkdir(exist_ok=True, parents=True)
        with destination.open("x", encoding="utf-8") as file:
            file.write(text)
        if source.stat().st_mode & 0o111:
            destination.chmod(0o755)
    verify(output, skills, single=single)


def verify(output: Path, skills: list[str], *, single=False) -> None:
    # Discover only immediate children, without consulting the graph extension.
    entries = output.rglob("SKILL.md") if single else (output / "skills").glob("*/SKILL.md")
    found = sorted(p.parent.name for p in entries)
    if found != sorted(skills):
        raise ValueError(f"portable skill inventory mismatch: {output}")
    for path in output.rglob("*"):
        if path.is_symlink() or not path.resolve().is_relative_to(output):
            raise ValueError(f"unconfined package member: {path}")
        if path.name == "SKILL.md":
            allowed = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
            if validate_skill(path) or set(parse_frontmatter(path)) - allowed:
                raise ValueError(f"invalid portable skill: {path}")
        if path.suffix != ".md":
            continue

        def check(raw):
            target = (path.parent / raw).resolve()
            if not target.is_relative_to(output) or not target.exists():
                raise ValueError(f"unavailable package link: {path} -> {raw}")
            return raw

        rewrite_links(path.read_text(encoding="utf-8"), check, check if path.name == "SKILL.md" else None)


def marketplace_index(staging: Path, host: str, manifests: list[dict]) -> None:
    """Only reference native roots assembled beneath this new, local export."""
    entries = []
    for data in manifests:
        slug = data["name"]
        native = staging / slug / f".{host}-plugin" / "plugin.json"
        adapter = json.loads(safe_text(staging, native))
        if any(adapter.get(key) != data[key] for key in ("name", "version")):
            raise ValueError(f"{host} identity mismatch for {slug}")
        allowed = {"name", "description", "version", "author", "license", "keywords",
                   "homepage", "repository", "displayName", "interface", "skills"}
        interface = adapter.get("interface", {})
        presentation = {"displayName", "developerName", "category", "brandColor", "shortDescription",
                        "longDescription", "websiteURL", "defaultPrompt", "capabilities"}
        if (set(adapter) - allowed or adapter.get("skills", "./skills/") != "./skills/"
                or not isinstance(interface, dict) or set(interface) - presentation):
            raise ValueError(f"review native component or path declarations in {native}")
        if host == "codex":
            category = interface.get("category", data["displayName"])
            if not isinstance(category, str) or not category.strip():
                raise ValueError(f"missing Codex category for {slug}")
            entries.append({
                "name": slug,
                "source": {"source": "local", "path": f"./{slug}"},
                "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                "category": category,
            })
        else:
            entries.append({"name": slug, "source": slug if host == "cursor" else f"./{slug}",
                            "description": data["description"]})
    index = {"name": "local-workflows", "plugins": entries}
    if host == "codex":
        index["interface"] = {"displayName": "Agent Company Local"}
        destination = staging / ".agents/plugins/marketplace.json"
    else:
        index["owner"] = {"name": "Agent Company"}
        index["metadata"] = {"description": "Review and install discipline-specific skills locally."}
        destination = staging / f".{host}-plugin/marketplace.json"
    destination.parent.mkdir(parents=True)
    destination.write_text(json.dumps(index, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true", help="regenerate root plugin.json files")
    mode.add_argument("--check", action="store_true", help="check drift and isolated package layouts")
    mode.add_argument("--export", type=Path, help="export into a new directory")
    parser.add_argument("--plugin", help="select one plugin slug")
    variant = parser.add_mutually_exclusive_group()
    variant.add_argument("--marketplace", choices=("codex", "claude", "cursor"),
                         help="build a native skills marketplace in the isolated export")
    variant.add_argument("--skill", help="export a standalone skill from --plugin with its own references")
    parser.add_argument("--schema", type=Path, help="local official manifest schema, needs jsonschema")
    args = parser.parse_args(argv)
    if args.write and (args.skill or args.marketplace):
        parser.error("native or single-skill variants require --check or --export")
    if args.skill and not args.plugin:
        parser.error("specify --plugin for the selected --skill")
    profiles = sorted(f.parent for f in ROOT.glob("*/profile.yaml")
                      if not args.plugin or f.parent.name == args.plugin)
    if not profiles:
        parser.error("no matching profiles")
    validator = None
    if args.schema:
        from jsonschema import Draft202012Validator
        schema = json.loads(args.schema.read_text(encoding="utf-8"))
        if schema.get("$id") != SCHEMA:
            parser.error("wrong Agent Plugins schema version")
        validator = Draft202012Validator(schema)
    if args.export:
        if args.export.exists() or args.export.is_symlink():
            parser.error("export directory must be new")
        if any(args.export.resolve().is_relative_to(p) for p in profiles):
            parser.error("export outside the source plugin")
    total = 0
    parent = args.export.resolve().parent if args.export else None
    graph = None if args.write else json.loads(safe_text(ROOT, ROOT / "component-graph.json"))
    with tempfile.TemporaryDirectory(dir=parent) as tmp:
        staging = Path(tmp).resolve() / "packages"
        manifests = []
        for directory in profiles:
            data, skills = manifest(directory)
            path = directory / "plugin.json"
            if path.is_symlink() or (path.exists() and path.stat().st_nlink != 1):
                raise ValueError(f"unsafe generated manifest: {path}")
            expected = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
            if validator:
                validator.validate(data)
            if args.write:
                path.write_text(expected, encoding="utf-8")
            elif not path.is_file() or path.read_text(encoding="utf-8") != expected:
                raise ValueError(f"stale manifest: {path}")
            else:
                if args.skill:
                    if args.skill not in skills:
                        parser.error("unknown skill for this plugin")
                    skills = [args.skill]
                package(directory, staging / (args.skill or directory.name), skills, graph=graph,
                        single=bool(args.skill), marketplace=args.marketplace)
                manifests.append(data)
            total += len(skills)
        if args.marketplace:
            marketplace_index(staging, args.marketplace, manifests)
        if args.export:
            staging.rename(args.export)
    label = args.marketplace or ("standalone" if args.skill else "portable")
    print(f"{'Generated' if args.write else 'Checked'} {label}: {len(profiles)} plugin(s), {total} skill(s)")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, ImportError, KeyError) as error:
        sys.exit(f"error: {error}")
