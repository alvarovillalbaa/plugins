"""Git endpoint checks for renamed components and reviewed examples."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import skillctl


class SourceReview(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        self.git("init", "-q")
        self.git("config", "user.name", "Reviewer")
        self.git("config", "user.email", "review@example.test")
        self.git("config", "commit.gpgsign", "false")
        self.git("remote", "add", "origin", "https://github.com/" + skillctl.CANONICAL_REPO + ".git")
        shutil.copyfile(ROOT / "codemeta.json", self.root / "codemeta.json")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, text=True, stderr=subprocess.PIPE).strip()

    def save(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "test revision")
        return self.git("rev-parse", "HEAD")

    def audit(self, base, head, *files):
        args = SimpleNamespace(root=str(self.root), base=base, head=head, file=files, fail_on_private=True)
        with patch.object(skillctl, "ROOT", self.root), redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            return skillctl.diff_classify(args)

    def plugin(self, name):
        plugin = self.root / name
        skill = plugin / "skills/demo"
        skill.mkdir(parents=True)
        (plugin / "profile.yaml").write_text(f"slug: {name}\nskills:\n  - demo\n")
        for host in (".claude-plugin", ".cursor-plugin"):
            (plugin / host).mkdir()
            (plugin / host / "plugin.json").write_text(json.dumps({"name": name}))
        (skill / "SKILL.md").write_text("A synthetic instruction\n")
        (skill / ".skillmeta.yml").write_text(
            f"name: demo\norigin:\n  repo: {skillctl.CANONICAL_REPO}\n  path: {name}/skills/demo\n"
            "upstream_contribution:\n  allowed_paths:\n    - .skillmeta.yml\n    - SKILL.md\n"
            "    - references/**\n  forbidden_paths:\n    - references/private/**\n"
        )
        return skill

    def test_owner_transfer_with_deleted_cursor_manifest_checks_historical_identity(self):
        self.plugin("before")
        base = self.save()
        self.git("rm", "-rq", "before")
        self.plugin("after")
        head = self.save()
        self.assertEqual(self.audit(base, head), 0)
        self.git("remote", "set-url", "origin", "https://github.com/example/unrelated")
        self.assertEqual(self.audit(base, head), 1)

    def test_removed_forbidden_and_unowned_inputs_stay_blocked(self):
        old = self.plugin("before")
        private = old / "references/private"
        private.mkdir(parents=True)
        (private / "entry.md").write_text("local notes")
        base = self.save()
        self.git("rm", "-rq", "before")
        self.plugin("after")
        head = self.save()
        self.assertEqual(self.audit(base, head), 1)
        (self.root / "after/skills/demo/.skillmeta.yml").unlink()
        unowned = self.save()
        self.assertEqual(self.audit(head, unowned), 1)

    def test_moved_skill_cannot_hide_a_removed_signal(self):
        old = self.plugin("before")
        (old / "SKILL.md").write_text("password" + "=" + "x" * 25)
        base = self.save()
        self.git("rm", "-rq", "before")
        self.plugin("after")
        self.assertEqual(self.audit(base, self.save()), 1)

    def test_review_is_bound_to_exact_file_path_bytes_and_pinned_ledger(self):
        example = "scripts/tests/test_skillctl_project_runtime.py"
        ledger = "references/reviewed-example-blobs.json"
        for name in (example, ledger):
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, self.root / name)
        file = self.root / example
        self.assertTrue(skillctl.has_private_signal(file))
        base = self.save()
        self.assertEqual(self.audit(base, base, example), 0)
        self.assertFalse(skillctl._reviewed_example(self.root, "scripts/another.py", file.read_bytes()))
        file.write_text(file.read_text() + "\n# An edit requires review\n")
        self.assertEqual(self.audit(base, self.save()), 1)
        shutil.copyfile(ROOT / example, file)
        (self.root / ledger).write_text("{}\n")
        self.assertEqual(self.audit(base, base, example), 1)

    def test_missing_revision_unknown_path_and_symlink_are_not_accepted(self):
        skill = self.plugin("before")
        base = self.save()
        self.assertEqual(self.audit(base, "missing"), 1)
        self.assertEqual(self.audit(base, base, "missing.md"), 1)
        guide = skill / "SKILL.md"
        guide.unlink()
        guide.symlink_to(self.root / "codemeta.json")
        self.assertEqual(self.audit(base, self.save()), 1)


if __name__ == "__main__":
    unittest.main()
