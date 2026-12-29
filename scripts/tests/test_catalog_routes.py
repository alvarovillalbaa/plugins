"""Catalog-wide structural routing checks. No model or remote execution."""
import json
import re
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import audit_skill_bindings
import component_graph as graphs
import skill_routes


class CatalogRoutes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = graphs.build_graph(ROOT)
        cls.nodes = {node["id"]: node for node in cls.graph["nodes"]}
        cls.edges = {(edge["from"], edge["to"]): edge for edge in cls.graph["edges"]}

    def test_owner_routes_are_current_and_each_skill_can_be_used_alone(self):
        self.assertEqual(skill_routes.render(ROOT), (ROOT / "skills-chaining-map.md").read_text())
        for node in self.nodes.values():
            if node["kind"] == "skill":
                owner = f'rule:{node["plugin"]}/defaults'
                self.assertIn((owner, node["id"]), self.edges)
                direct = graphs.resolve_graph(self.graph, node["id"], selection=[])
                self.assertEqual(direct["candidate_count"], 1)
                self.assertEqual(direct["considered_edges"], [])

    def test_workflow_filters_include_all_current_plugin_roots(self):
        owners = {node["name"] for node in self.nodes.values() if node["kind"] == "plugin"}
        for workflow, suffix in (("skill-pr-check.yml", "/**"), ("publish_skills.yml", "/skills/**")):
            config = (ROOT / ".github/workflows" / workflow).read_text()
            paths = set(re.findall(r'^      - "([^"]+)"$', config, re.M))
            self.assertTrue(paths)
            self.assertEqual({name + suffix for name in owners} - paths, set())
            self.assertIn("scripts/skill_routes.py --check", config)
            self.assertIn("scripts/portable_plugins.py --check", config)

    def test_select_only_connected_candidates_for_ambiguous_tasks(self):
        for root, selected in {
            "skill:productivity/research": ["skill:sales/prospect"],
            "skill:finance/finance": ["skill:investing/investment-thesis"],
            "skill:software-engineering/agentic-development": [
                "skill:system/multi-agent", "skill:system/agentic-graphs"],
            "skill:design/design": ["skill:design/scene-rendering"],
            "skill:productivity/review": ["skill:design/critique"],
        }.items():
            result = graphs.resolve_graph(self.graph, root, selection=selected)
            self.assertEqual(result["candidate_count"], len(selected) + 1)
            self.assertEqual({c for level in result["levels"] for c in level["candidates"]}, {root, *selected})
        with self.assertRaisesRegex(graphs.GraphError, "no selected path"):
            graphs.resolve_graph(self.graph, "skill:sales/prospect", selection=["skill:travel/itinerary"])

    def test_setup_reading_and_use_are_distinct_offline(self):
        for name, node in self.nodes.items():
            if node["kind"] == "external-skill":
                self.assertRegex(node["ref"], r"^[0-9a-f]{40}$")
            if node["kind"] == "external-source":
                self.assertFalse(node["installable"])
                self.assertEqual(node["action"], "read-only")
                self.assertTrue(all(e["relation"] == "references" for e in self.graph["edges"] if e["to"] == name))
        dependency = self.edges["skill:software-engineering/code-documentation", "external-skill:use-afs"]
        self.assertEqual(dependency["condition"], "afs-work")
        self.assertTrue(dependency["required"])
        self.assertEqual(dependency["missing"], "pause-selected-branch")
        self.assertEqual(self.nodes["external-skill:vafs-use"]["provenance"], "owner-maintained")
        ui = "external-skill:deslop-ui"
        node = self.nodes[ui]
        with patch.dict(node, installed=False), patch("subprocess.run", side_effect=AssertionError):
            for root in ("skill:design/polish", "skill:software-engineering/frontend"):
                check = graphs.resolve_graph(self.graph, root, selection=[ui], available_only=True)
                self.assertEqual(check["candidate_count"], 1)
                self.assertEqual(check["blocked_edges"][0]["missing"], "skip-and-report")

    def test_broken_reading_source_fails_at_build_time(self):
        contract, data = graphs.load_contract(ROOT)
        builder = graphs.GraphBuilder(ROOT, contract, data)
        with patch.object(graphs, "_registry_entries", return_value={"bad": {"homepage": "http://"}}):
            with self.assertRaisesRegex(graphs.GraphError, "invalid HTTPS"):
                builder.scan_external()

    def test_all_skill_setup_commands_resolve_and_are_declared(self):
        for node in self.nodes.values():
            if node["kind"] != "skill":
                continue
            body = (ROOT / node["path"] / "SKILL.md").read_text()
            for skill in re.findall(r"install-external-skills\.py --skill ([a-z0-9-]+)", body):
                self.assertIn((node["id"], "external-skill:" + skill), self.edges)

    def test_stewardship_diff_omits_prompts_and_declines_unknown_owners(self):
        catalog = {"plugins": [{"id": "delivery", "skills": [{"name": "review"}]}]}
        source = [("one", "PAUSED", "private text $old:review $old:review $outside:review $delivery:review")]
        report = audit_skill_bindings.audit(catalog, source, {"plugins": [{"id": "old"}]})
        self.assertNotIn("private text", json.dumps(report))
        self.assertEqual(report["statuses"], {"PAUSED": 1})
        first, second = report["proposals"][0]["changes"]
        self.assertEqual(first["proposal"], "$delivery:review")
        self.assertEqual(first["occurrences"], 2)
        self.assertIsNone(second["proposal"])


if __name__ == "__main__":
    unittest.main()
