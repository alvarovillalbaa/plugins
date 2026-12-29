from __future__ import annotations

import importlib.util
import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from dataclasses import replace
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("check_external", ROOT / "scripts/check-external-skills.py")
assert SPEC and SPEC.loader
checker = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checker)
installer = checker.load_installer()


class ReadOnlyCheckerTests(unittest.TestCase):
    def setUp(self):
        self.skill = installer.ExternalSkill(
            "sample", "example", "https://github.com/example/sample.git",
            "a" * 40, "skills/demo", "sample", "https://example.org", "testing",
        )

    def test_offline_never_installs_even_with_auto_install_environment(self):
        with tempfile.TemporaryDirectory() as work, \
                mock.patch.dict(os.environ, {"PLUGIN_BUNDLE_AUTO_INSTALL_EXTERNAL_SKILLS": "1"}), \
                mock.patch.object(checker.urllib.request, "urlopen") as network, \
                mock.patch.object(checker, "load_installer", return_value=installer), \
                mock.patch.object(installer, "load_registry", return_value={"sample": self.skill}), \
                mock.patch.object(installer, "sync_repo") as sync:
            dest = Path(work) / "missing skills"
            out = io.StringIO()
            with redirect_stdout(out):
                result = checker.main(["--offline", "--skill", "sample", "--dest", str(dest)])
            self.assertEqual(result, 0)
            self.assertIn("sample: missing", out.getvalue())
            self.assertIn(f"'{dest}'", out.getvalue())
            self.assertFalse(list(Path(work).iterdir()))
            sync.assert_not_called()
            network.assert_not_called()

    def test_network_checks_exact_pin_without_cloning_or_installing(self):
        with mock.patch.object(checker.urllib.request, "urlopen") as request, \
                mock.patch.object(installer, "sync_repo") as sync:
            for path, suffix in (("skills/demo", "skills/demo/SKILL.md"), (".", "SKILL.md")):
                url = f"https://raw.githubusercontent.com/example/sample/{self.skill.ref}/{suffix}"
                response = request.return_value.__enter__.return_value
                response.geturl.return_value = url
                response.read.return_value = b"---\nname: sample\n---\n"
                ok, _ = checker.verify_network(installer, replace(self.skill, path=path))
                self.assertTrue(ok)
                request.assert_called_with(url, timeout=20)
            response.read.return_value = b""
            self.assertFalse(checker.verify_network(installer, replace(self.skill, path="."))[0])
            request.reset_mock()
            self.assertFalse(checker.verify_network(installer, replace(self.skill, ref="main"))[0])
            request.assert_not_called()
            sync.assert_not_called()

    def test_root_skill_skips_git_and_receipt_detects_local_edits_and_revision_change(self):
        with tempfile.TemporaryDirectory() as work:
            skill = replace(self.skill, path=".")
            root = Path(work) / "skills"
            repo = Path(work) / "source"
            (repo / ".git").mkdir(parents=True)
            (repo / ".git/config").write_text("private")
            (repo / "SKILL.md").write_text("# Test")
            with mock.patch.object(installer, "sync_repo", return_value=repo):
                installer.install_skill(skill, root, dry_run=False, force=False)
            directory = root / skill.install_name
            self.assertFalse((directory / ".git").exists())
            proof = checker.installation_proof(installer, directory, skill)
            self.assertEqual(proof, "receipt revision " + skill.ref)
            (directory / "local.md").write_text("a new personal preference")
            updated = replace(skill, ref="b" * 40)
            proof = checker.installation_proof(installer, directory, updated)
            self.assertIn("registry revision differs", proof)
            self.assertIn("local content differs", proof)


if __name__ == "__main__":
    unittest.main()
