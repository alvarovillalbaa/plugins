#!/usr/bin/env python3
"""Isolated package assembly and negative cases without network or host installs."""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import portable_plugins as portable


class PortablePackages(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        override = patch.object(portable, "ROOT", self.root)
        override.start()
        self.addCleanup(override.stop)
        self.plugin = self.root / "sample"
        self.skill = self.plugin / "skills" / "example"
        self.skill.mkdir(parents=True)
        (self.root / "LICENSE").write_text("Fixture")
        (self.plugin / "profile.yaml").write_text(
            "slug: sample\nversion: 1.0.0\nmission: Demonstrate isolated discovery.\nskills:\n  - example\n"
        )
        self.source = self.skill / "SKILL.md"
        self.source.write_text("---\nname: example\ndescription: Check a fixture.\nhooks:\n  Stop: []\n---\n\n# Example\n")
        self.graph = self.root / "component-graph.json"
        self.graph.write_text(json.dumps({
            "semantics": {"activation": "host-selects-relevant-available-candidates"},
            "resolution": {"strategy": "breadth-first", "cycle_policy": "visit-once-report-edges"},
            "nodes": [{"id": "skill:sample/example", "name": "example"},
                      {"id": "skill:sample/other", "name": "other"}],
            "edges": [{"from": "skill:sample/example", "to": "skill:sample/other",
                       "action": "consider", "condition": "review", "required": True,
                       "missing": "pause-selected-branch", "origins": ["not-in-this-export"]}],
        }))
        self.output = self.root / "release"
        portable.main(["--write"])

    def test_isolated_discovery_ignores_extension_and_native_hook(self):
        shared = self.root / "references"
        shared.mkdir()
        (shared / "note.md").write_text("[Next](next.md)")
        (shared / "next.md").write_text("[Back](note.md) and `../second/skills/another/references/inline.md`")
        other = self.root / "second/skills/another/references"
        other.mkdir(parents=True)
        (other / "evidence.md").write_text("Proof")
        (other / "inline.md").write_text("Shared asset")
        (other.parent / "SKILL.md").write_text("External discovery only")
        self.source.write_text(self.source.read_text() +
            "`../../../references/note.md`\n"
            "[Note](../../../references/note.md)\n"
            "[Proof](../../../second/skills/another/references/evidence.md)\n"
            "[Owner](../../../second/skills/another/SKILL.md)\n")
        portable.main(["--export", str(self.output), "--plugin", "sample"])
        package = self.output / "sample"
        data = json.loads((package / "plugin.json").read_text())
        self.assertEqual(data["$schema"], portable.SCHEMA)
        self.assertIn(portable.NAMESPACE, data.pop("extensions"))
        (package / "plugin.json").write_text(json.dumps(data))
        portable.verify(package, ["example"])
        text = (package / "skills/example/SKILL.md").read_text()
        self.assertNotIn("hooks:", text)
        self.assertIn("../_support/references/note.md", text)
        self.assertNotIn("../../../references/note.md", text)
        self.assertIn("https://github.com/", text)
        self.assertTrue((package / "skills/_support/second/skills/another/references/evidence.md").is_file())
        self.assertTrue((package / "skills/_support/second/skills/another/references/inline.md").is_file())
        self.assertFalse((package / "mcp.json").exists())

    def test_private_artifacts_are_excluded(self):
        for name in ("personalize.local.yml", ".env", "references/notes.local.json",
                     "references/private/person.md", "scripts/.overlays/context.md", "scripts/secret.key"):
            path = self.skill / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("Personal note")
        portable.main(["--export", str(self.output)])
        self.assertEqual({p.name for p in self.output.rglob("*") if p.is_file()},
                         {"plugin.json", "LICENSE", "SKILL.md", "portable-graph.json"})

    def test_graph_carries_direct_candidates_without_promising_installation(self):
        portable.main(["--export", str(self.output), "--plugin", "sample", "--skill", "example"])
        root = self.output / "example"
        self.assertIn(portable.GRAPH_FILE, (root / "SKILL.md").read_text())
        graph = json.loads((root / portable.GRAPH_FILE).read_text())
        self.assertEqual(graph["component"], "skill:sample/example")
        self.assertEqual(graph["resolution"]["strategy"], "breadth-first")
        candidate, = graph["candidates"]
        self.assertEqual(candidate["condition"], "review")
        self.assertTrue(candidate["required"])
        self.assertFalse(candidate["bundled"])
        self.assertEqual(candidate["missing"], "pause-selected-branch")
        self.assertNotIn("origins", candidate)

    def test_unresolved_graph_target_blocks_export(self):
        graph = json.loads(self.graph.read_text())
        graph["nodes"].pop()
        self.graph.write_text(json.dumps(graph))
        with self.assertRaisesRegex(ValueError, "missing graph target"):
            portable.main(["--export", str(self.output)])
        self.assertFalse(self.output.exists())

    def test_shared_contract_has_local_schema(self):
        (self.root / "references").mkdir()
        (self.root / "schemas").mkdir()
        (self.root / "references/policy.json").write_text('{"$schema":"../schemas/policy.schema.json"}')
        (self.root / "schemas/policy.schema.json").write_text("{}")
        self.source.write_text(self.source.read_text() + "[Contract](../../../references/policy.json)")
        portable.main(["--export", str(self.output)])
        self.assertTrue((self.output / "sample/skills/_support/schemas/policy.schema.json").is_file())

    def test_native_indexes_only_link_discoverable_local_roots(self):
        for host in ("codex", "claude", "cursor"):
            with self.subTest(host=host):
                adapter = self.plugin / f".{host}-plugin" / "plugin.json"
                adapter.parent.mkdir()
                adapter.write_text(json.dumps({
                    "name": "sample", "version": "1.0.0", "interface": {"displayName": "Sample"},
                }))
                out = self.root / host
                portable.main(["--export", str(out), "--marketplace", host, "--plugin", "sample"])
                index = out / (".agents/plugins" if host == "codex" else f".{host}-plugin") / "marketplace.json"
                entry, = json.loads(index.read_text())["plugins"]
                if host == "codex":
                    self.assertEqual(entry["source"]["source"], "local")
                    self.assertEqual(entry["policy"]["installation"], "AVAILABLE")
                    self.assertEqual(entry["category"], "Sample")
                    target = entry["source"]["path"]
                else:
                    target = entry["source"]
                self.assertEqual(target, "sample" if host == "cursor" else "./sample")
                self.assertEqual((out / target).resolve(), out / "sample")
                self.assertTrue((out / target / f".{host}-plugin/plugin.json").is_file())
                self.assertFalse((out / target / "plugin.json").exists())
                self.assertTrue((out / target / "skills/example" / portable.GRAPH_FILE).is_file())
                self.assertFalse((self.root / ".agents").exists())

    def test_native_manifest_cannot_add_escaping_component_paths(self):
        path = self.plugin / ".cursor-plugin/plugin.json"
        path.parent.mkdir()
        path.write_text('{"name":"sample","version":"1.0.0","skills":"../../bad"}')
        with self.assertRaisesRegex(ValueError, "component or path"):
            portable.main(["--export", str(self.output), "--marketplace", "cursor"])
        self.assertFalse(self.output.exists())

    def test_standalone_skill_carries_support_without_installing_its_sibling(self):
        other = self.plugin / "skills/other"
        other.mkdir()
        (other / "SKILL.md").write_text("---\nname: other\ndescription: Inspect evidence.\n---\n")
        (other / "references").mkdir()
        (other / "references/guide.md").write_text("Evidence guide")
        self.source.write_text(self.source.read_text() +
            "[Read](../other/references/guide.md) and [consult](../other/SKILL.md)\n")
        profile = self.plugin / "profile.yaml"
        profile.write_text(profile.read_text() + "  - other\n")
        portable.main(["--write"])
        portable.main(["--export", str(self.output), "--plugin", "sample", "--skill", "example"])
        skill = self.output / "example"
        self.assertEqual(list(self.output.rglob("SKILL.md")), [skill / "SKILL.md"])
        self.assertTrue((skill / "LICENSE").is_file())
        self.assertTrue((skill / "references/portable-resources/sample/skills/other/references/guide.md").is_file())
        self.assertIn("https://github.com/", (skill / "SKILL.md").read_text())
        self.assertFalse((skill / "plugin.json").exists())

    def test_schema_or_profile_drift_fails_check(self):
        (self.plugin / "plugin.json").write_text('{"name":"sample"}')
        with self.assertRaisesRegex(ValueError, "stale manifest"):
            portable.main(["--check"])

    def test_undeclared_skill_is_rejected(self):
        undeclared = self.plugin / "skills" / "hidden"
        undeclared.mkdir()
        (undeclared / "SKILL.md").write_text("unexpected")
        with self.assertRaisesRegex(ValueError, "inventory"):
            portable.main(["--check"])

    def test_manifests_do_not_change_through_linked_files(self):
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "existing"
            target.write_text("unchanged")
            directory = self.root / "other"
            directory.mkdir()
            (directory / "plugin.json").symlink_to(target)
            (directory / "skills" / "check").mkdir(parents=True)
            (directory / "skills/check/SKILL.md").write_text("skill")
            (directory / "profile.yaml").write_text(
                "slug: other\nmission: Test symlink.\nversion: 1.0.0\nskills:\n  - check\n"
            )
            with self.assertRaisesRegex(ValueError, "unsafe generated manifest"):
                portable.main(["--write"])
            self.assertEqual(target.read_text(), "unchanged")

    def test_bad_inputs_never_publish_partial_output(self):
        original = self.source.read_text()
        for suffix in ("[absent](notes.md)", "[escape](../../../../outside.md)",
                       "[escape](  ../../../../outside.md)", "[escape]: ../../../../outside.md",
                       "[escape](%2e%2e/%2e%2e/%2e%2e/%2e%2e/outside.md)",
                       "[owner](../../../.private)", "token=" + "X" * 36):
            with self.subTest(suffix=suffix), self.assertRaises(ValueError):
                self.source.write_text(original + suffix)
                portable.main(["--export", str(self.output)])
            self.assertFalse(self.output.exists())

    def test_native_fields_do_not_leak_into_skill_metadata(self):
        self.source.write_text(self.source.read_text().replace("hooks:", "other-host-command: run\nhooks:"))
        with self.assertRaisesRegex(ValueError, "invalid portable skill"):
            portable.main(["--export", str(self.output)])
        self.assertFalse(self.output.exists())

    def test_symlink_and_existing_destination_are_rejected(self):
        (self.skill / "references").symlink_to(self.root, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "symlink"):
            portable.main(["--check"])
        self.output.mkdir()
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            portable.main(["--export", str(self.output)])

    def test_actual_catalog_profiles_export_independently(self):
        with patch.object(portable, "ROOT", Path(__file__).resolve().parents[2]):
            self.assertIsNone(portable.main(["--check"]))

    def test_real_conditional_edges_and_bundled_status(self):
        root = Path(__file__).resolve().parents[2]
        graph = json.loads((root / "component-graph.json").read_text())
        notes = portable.graph_notes(graph, "software-engineering", ["code-documentation", "frontend"])
        afs = next(edge for edge in notes["code-documentation"]["candidates"]
                   if edge["to"] == "external-skill:use-afs")
        self.assertTrue(afs["required"])
        self.assertEqual(afs["condition"], "afs-work")
        self.assertFalse(afs["bundled"])
        ui = next(edge for edge in notes["frontend"]["candidates"]
                  if edge["to"] == "external-skill:deslop-ui")
        self.assertFalse(ui["required"])
        self.assertEqual(ui["missing"], "skip-and-report")
        notes = portable.graph_notes(graph, "system", ["agentic-graphs", "agentic-loops"])
        bundled = [edge["to"] for edge in notes["agentic-graphs"]["candidates"] if edge["bundled"]]
        self.assertEqual(bundled, ["skill:system/agentic-loops"])


if __name__ == "__main__":
    unittest.main()
