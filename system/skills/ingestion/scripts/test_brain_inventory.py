#!/usr/bin/env python3
"""Protect explicit workspace selection and the limit of local intake proof."""

import tempfile
import unittest
from pathlib import Path
from unittest import mock

import brain_inventory


class WorkspaceInventoryTests(unittest.TestCase):
    def test_nested_guidance_keeps_explicit_workspace_and_root_mode(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "AGENTS.md").write_text("This repo uses partial AFS mode.\n")
            child = root / "subsystem"
            child.mkdir()
            (child / "AGENTS.md").write_text("Use a native company standard here.\n")
            data = brain_inventory.build_inventory(root, include_memory=False)
            self.assertEqual(data["workspace_root"], str(root.resolve()))
            self.assertEqual(data["mode"], "partial-afs")
            self.assertEqual(len(data["instruction_files"]), 2)
            self.assertNotIn("brain_count", data)

    def test_intake_uses_the_selected_shell_and_excludes_other_status_records(self):
        for profile in ("docs", "root"):
            with self.subTest(profile=profile), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / ".afs-profile.json").write_text('{"version":1,"profile":"' + profile + '"}')
                (root / "docs" / "results").mkdir(parents=True)
                shell = root / "docs" if profile == "docs" else root
                intake = shell / "raw"
                intake.mkdir()
                record = "---\nstatus: blocked\nblocked_reason: unreadable\n---\n"
                (intake / "lead.md").write_text(record)
                (shell / "other.md").write_text(record)
                (intake / "link.md").symlink_to(shell / "other.md")
                data = brain_inventory.build_inventory(root, include_memory=False)
                self.assertEqual(data["local_intake"]["by_status"], {"blocked": 1})
                self.assertEqual(data["drive_intake"]["status"], "not_inspected")

    def test_local_empty_queue_does_not_claim_remote_empty(self):
        with tempfile.TemporaryDirectory() as directory:
            data = brain_inventory.build_inventory(Path(directory), include_memory=False)
            self.assertEqual(data["local_legacy_intake"]["total_files"], 0)
            self.assertEqual(data["drive_intake"]["status"], "not_inspected")
            self.assertEqual(data["mode"], "missing")

    def test_explicit_subdirectory_is_not_replaced_by_nested_guidance(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            child = root / "selected"
            child.mkdir()
            nested = child / "nested"
            nested.mkdir()
            (nested / "AGENTS.md").write_text("Strict AFS mode\n")
            data = brain_inventory.build_inventory(child, include_memory=False)
            self.assertEqual(data["workspace_root"], str(child.resolve()))
            self.assertEqual(data["mode"], "missing")

    def test_selected_subdirectory_inherits_parent_guidance_and_mode(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".git").mkdir()
            (root / "AGENTS.md").write_text("Partial AFS mode\n")
            child = root / "selected"
            child.mkdir()
            (child / "AGENTS.md").write_text("Scoped conventions without a new mode.\n")
            data = brain_inventory.build_inventory(child, include_memory=False)
            self.assertEqual(data["workspace_root"], str(child.resolve()))
            self.assertEqual(data["mode"], "partial-afs")
            self.assertEqual(data["instruction_files"], [str(root.resolve() / "AGENTS.md"), str(child.resolve() / "AGENTS.md")])

    def test_native_declaration_forms(self):
        for declaration in ["---\nmode: native\n---\n", "| mode | native |\n", "Native company standard\n"]:
            with self.subTest(declaration=declaration), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / "AGENTS.md").write_text(declaration)
                self.assertEqual(brain_inventory.infer_mode(root), "native")

    def test_guidance_does_not_cross_an_independent_repository_boundary(self):
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            (parent / "AGENTS.md").write_text("Native mode\n")
            child = parent / "separate-repository"
            child.mkdir()
            (child / ".git").write_text("gitdir: elsewhere\n")
            self.assertEqual(brain_inventory.instruction_files(child), [])
            self.assertEqual(brain_inventory.infer_mode(child), "missing")

    def test_symlinked_guidance_is_reported_without_reading_target(self):
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            external = parent / "outside.md"
            external.write_text("Native mode\n")
            root = parent / "workspace"
            root.mkdir()
            (root / ".git").mkdir()
            (root / "AGENTS.md").symlink_to(external)
            with mock.patch.object(brain_inventory, "read_prefix", wraps=brain_inventory.read_prefix) as read:
                self.assertEqual(brain_inventory.instruction_files(root), [])
                self.assertEqual(brain_inventory.infer_mode(root), "unresolved")
                data = brain_inventory.build_inventory(root, include_memory=False)
                read.assert_not_called()
            self.assertEqual(len(data["unresolved_guidance"]), 1)
            self.assertEqual(data["instruction_files"], [])

    def test_guidance_link_inside_repository_keeps_its_explicit_owner(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".git").mkdir()
            (root / "shared-guidance.md").write_text("mode: native\n")
            (root / "AGENTS.md").symlink_to("shared-guidance.md")
            data = brain_inventory.build_inventory(root, include_memory=False)
            self.assertEqual(data["mode"], "native")
            self.assertEqual(data["instruction_files"], [str(root.resolve() / "AGENTS.md")])
            self.assertEqual(data["unresolved_guidance"], [])


if __name__ == "__main__":
    unittest.main()
