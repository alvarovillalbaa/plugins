"""Rehearse releases against temporary projects. No remote, host install, or database."""

import json
import re
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts import runtime_context as context, skillctl as cli, project_installer as installer


class ManagedUpdateTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name).resolve() / "project"
        self.project.mkdir()
        self.agents = self.project / ".agents"
        self.root = self.project.parent / "source"
        self.owner = self.root / "sample"
        self.entry = self.owner / "skills/check/SKILL.md"
        self.command = self.owner / "commands/verify.md"
        self.other = self.owner / "skills/write/SKILL.md"
        self.local = self.agents / "skills/check/SKILL.md"
        self.original = "Use remote runner\n\nOne\n\nTwo\n\nThree\n"
        files = {
            self.entry: self.original, self.other: "Write briefly\n", self.command: "Run check\n",
            self.owner / "profile.yaml": "slug: sample\n",
            self.root / "references/command-capabilities.json": json.dumps({"schema_version": 1, "commands": [
                {"path": "sample/commands/verify.md", "owner": "sample/check"}
            ]}),
            self.root / "references/runtime-contract.json": (ROOT / "references/runtime-contract.json").read_text(),
            self.root / "references/agent-runtime-rule.md": "Use approved context.",
            self.root / "references/docs/INSTALLATION.md": "Managed setup.",
            self.root / "references/docs/managed-updates.md": "Managed updates.",
            self.root / "references/docs/promotion-matrix.md": "Review promotion.",
            self.root / "scripts/install-external-skills.py": "# intentionally empty",
            self.root / "references/external-skills.yaml": "skills:\n",
            self.root / "references/external-sources.yaml": "sources:\n",
            self.root / "skills-chaining-map.md": "# Routes\n",
        }
        for path, content in files.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
        graph = patch.object(cli.component_graph, "build_graph", side_effect=lambda root: {
            "nodes": [{"id": k} for k in installer.scan_catalog(root).components], "edges": []})
        graph.start()
        self.addCleanup(graph.stop)
        self.invoke("install", "plugin:sample")

    def invoke(self, *args, status=0):
        flags = ["--project", str(self.project)]
        if args[0] in ("install", "update"):
            flags.extend(["--root", str(self.root)])
        if args[0] not in ("configure", "context"):
            flags.append("--yes")
        stream = StringIO()
        with redirect_stdout(stream), redirect_stderr(stream):
            code = cli.main([*args, *flags])
        self.assertEqual(code, status, stream.getvalue())
        return stream.getvalue()

    def snapshot(self):
        return {p.relative_to(self.project): p.read_bytes() for p in self.project.rglob("*")
                if p.is_file() and "rollback" not in p.parts}

    def inspect(self, *args):
        output = StringIO()
        with redirect_stdout(output):
            code = installer.main(["--source-root", str(self.root), "--project-root", str(self.project),
                                   "inspect", "skill:sample/check", *args])
        self.assertEqual(code, 0)
        return json.loads(output.getvalue())

    def save_check(self, check):
        (self.agents / "policy.local.json").write_text(json.dumps({"version": 1, "checks": [check]}))

    def test_year_of_disjoint_edits_and_repeated_install(self):
        for month in range(12):
            self.local.write_text(self.local.read_text() + f"Lesson {month}\n")
        self.entry.write_text(self.original.replace("One", "Release fix"))
        self.invoke("install", "plugin:sample")
        stable = self.snapshot()
        self.invoke("install", "plugin:sample")
        self.assertEqual(stable, self.snapshot())
        self.assertEqual(self.local.read_text().count("Lesson"), 12)
        self.assertIn("Release fix", self.local.read_text())
        self.entry.write_text(self.entry.read_text().replace("Two", "Upstream"))
        self.local.write_text(self.local.read_text().replace("Two", "Local"))
        self.invoke("update", status=2)
        self.assertIn("Local", self.local.read_text())
        self.assertTrue(any("Upstream" in p.read_text() for p in (self.agents / ".updates").glob("*/SKILL.md")))

    def test_clean_merge_fails_policy_group_unrelated_release_survives(self):
        (self.agents / "policy.local.json").write_text(json.dumps({"version": 1, "checks": [
            {"component": "skill:check", "file": "SKILL.md", "forbid": ["start postgres locally"]}
        ]}))
        self.entry.write_text("Start Postgres locally\n" + self.original)
        self.other.write_text("Unrelated fix\n")
        self.command.write_text("Run new check\n")
        before = self.snapshot()
        self.invoke("update", "--dry-run", status=2)
        self.assertEqual(before, self.snapshot())
        self.invoke("update", status=2)
        self.assertEqual(self.local.read_text(), self.original)
        self.assertEqual((self.agents / "commands/verify.md").read_text(), "Run check\n")
        self.assertEqual((self.agents / "skills/write/SKILL.md").read_text(), "Unrelated fix\n")
        self.assertTrue(any((self.agents / ".updates/policy").glob("*/*/SKILL.md")))
        self.invoke("update", "skill:sample/write")
        registry = json.loads((self.agents / "registry.json").read_text())
        self.assertEqual({e["name"] for e in registry["components"] if e["status"] == "held"},
                         {"check", "verify"})
        self.invoke("update", status=2)
        self.entry.write_text("Use approved CI\n" + self.original)
        self.invoke("update")
        self.assertIn("approved CI", self.local.read_text())

    def test_owner_move_preserves_base_and_local_edits(self):
        self.local.write_text(self.original + "Local\n")
        new = self.root / "quality"
        (new / "skills").mkdir(parents=True)
        (new / "profile.yaml").write_text("slug: quality\n")
        self.entry.parent.rename(new / "skills/check")
        (new / "skills/check/SKILL.md").write_text(self.original.replace("One", "Revision"))
        path = self.root / "references/command-capabilities.json"
        path.write_text(path.read_text().replace("sample/check", "quality/check"))
        self.invoke("update")
        self.assertEqual(self.local.read_text(), self.original.replace("One", "Revision") + "Local\n")
        self.assertNotIn("skill:sample/check", installer.load_lock(self.project)["components"])
        self.invoke("update")

    def test_exact_review_binds_merged_instructions_cases_and_helpers_across_updates(self):
        check = {"component": "skill:check", "file": "SKILL.md", "reviewed_sha256": [],
                 "cases": ["No approved runner: report missing coverage without starting a database."],
                 "require": ["approved CI"], "forbid": ["start postgres locally"]}
        self.save_check(check)
        self.local.write_text(self.original + "Private preference\n")
        approved = self.original.replace("Use remote runner", "Run integration tests only in approved CI")
        self.entry.write_text(approved)
        before = self.snapshot()
        preview = self.invoke("update", "--dry-run", status=2)
        review = self.inspect()
        digest = re.search(r"candidate SHA-256 ([0-9a-f]{64})", review["check"]).group(1)
        self.assertIn(digest, preview)
        self.assertNotIn("Private preference", preview + json.dumps(review))
        merged = self.inspect("--file", "SKILL.md")["entries"]["SKILL.md"]["merged_text"]
        self.assertEqual(merged, approved + "Private preference\n")
        self.assertEqual(self.snapshot(), before)
        check["reviewed_sha256"] = [digest]
        self.save_check(check)
        out = self.invoke("update")
        receipt = re.search(r"Rollback receipt: (\w+)", out).group(1)
        self.assertEqual(self.local.read_text(), merged)
        self.invoke("rollback", receipt)
        self.assertEqual(self.local.read_text(), self.original + "Private preference\n")
        self.invoke("update")
        self.invoke("install", "plugin:sample")
        self.command.write_text("New verification\n")
        self.other.write_text("Independent upgrade\n")
        for change in (
            "Spin up a PostgreSQL container on the workstation.",
            "Bring up the backing service wherever convenient.",
            "Run the suite in an unapproved CI environment.",
        ):
            with self.subTest(change=change):
                # Keep the new paragraph disjoint from the private final line.
                self.entry.write_text(approved.replace("One", change))
                result = self.invoke("update", status=2)
                self.assertIn("needs review", result)
                self.assertEqual(self.local.read_text(), merged)
                self.assertEqual((self.agents / "commands/verify.md").read_text(), "Run check\n")
                self.assertEqual((self.agents / "skills/write/SKILL.md").read_text(), "Independent upgrade\n")
        self.entry.write_text(approved)
        helper = self.entry.parent / "runner.sh"
        helper.write_text("echo prepare a database\n")
        self.invoke("update", status=2)
        self.assertFalse((self.local.parent / helper.name).exists())
        helper.unlink()
        check["cases"].append("Do not switch providers without approval.")
        self.save_check(check)
        self.invoke("update", status=2)
        check["cases"].pop()
        self.save_check(check)
        self.invoke("update")
        self.assertEqual((self.agents / "commands/verify.md").read_text(), "New verification\n")
        self.local.write_text(merged + "Later private edit\n")
        self.invoke("update", status=2)
        self.assertTrue(self.local.read_text().endswith("Later private edit\n"))

    def test_review_fails_closed_for_invalid_policy_conflicts_and_unreviewed_links(self):
        check = {"component": "skill:check", "file": "SKILL.md"}
        for malformed in ({"reviewed_sha256": ["*"]}, {"reviewed_sha256": None},
                          {"reviewed_sha256": [], "cases": [False]}, {"cases": ["alone"]}):
            self.save_check(dict(check, **malformed))
            before = self.snapshot()
            self.invoke("update", status=1)
            self.assertEqual(self.snapshot(), before)
        self.save_check(dict(check, reviewed_sha256=[]))
        self.local.write_text("Local replacement\n")
        self.entry.write_text("Conflicting instructions\n")
        self.assertIn("resolving merge conflicts", self.invoke("update", status=2))
        self.assertEqual(self.local.read_text(), "Local replacement\n")
        self.entry.write_text(self.original)
        (self.local.parent / "link").symlink_to(self.other)
        self.assertIn("linked content", self.invoke("update", status=2))

    def test_review_rechecks_prepared_bytes_before_any_activation(self):
        check = {"component": "skill:check", "file": "SKILL.md", "reviewed_sha256": []}
        self.save_check(check)
        self.entry.write_text("Only approved CI\n")
        digest = self.inspect()["check"].split()[-1]
        check["reviewed_sha256"] = [digest]
        self.save_check(check)
        prepare = installer._prepare_component
        def mutate(plan, target, *args):
            result = prepare(plan, target, *args)
            if plan.component.name == "check":
                (target / "SKILL.md").write_text("Unexpected change\n")
            return result
        before = self.snapshot()
        with patch.object(installer, "_prepare_component", side_effect=mutate):
            self.assertIn("changed after policy check", self.invoke("update", status=1))
        self.assertEqual(self.snapshot(), before)

    def test_owner_only_reinstall_cannot_split_a_held_command_group(self):
        (self.agents / "policy.local.json").write_text(json.dumps({"version": 1, "checks": [
            {"component": "command:verify", "file": "verify.md", "forbid": ["unsafe"]}
        ]}))
        self.entry.write_text("Owner release\n")
        self.command.write_text("Unsafe release\n")
        self.invoke("update", status=2)
        self.invoke("install", "skill:sample/check", status=2)
        self.assertEqual(self.local.read_text(), self.original)
        self.command.write_text("Checked release\n")
        self.invoke("update", "skill:sample/check", status=2)
        self.assertEqual(self.local.read_text(), self.original)
        self.invoke("update", "command:sample/verify")
        self.assertEqual(self.local.read_text(), "Owner release\n")
        self.assertEqual((self.agents / "commands/verify.md").read_text(), "Checked release\n")

    def test_move_default_rule_only_by_explicit_consent_then_restore_old_lock(self):
        for plugin in ("sample", "departing"):
            directory = self.root / plugin
            (directory / "rules").mkdir(parents=True)
            (directory / "profile.yaml").write_text(f"slug: {plugin}\n")
            (directory / "rules/defaults.md").write_text(plugin + "\n" + self.original)
        self.invoke("install", "rule:sample/defaults", "rule:departing/defaults")
        previous = self.agents / "rules/departing__defaults.md"
        destination = self.agents / "rules/current__defaults.md"
        previous.write_text(previous.read_text() + "Local policy\n")
        new = self.root / "current"
        (self.root / "departing").rename(new)
        (new / "profile.yaml").write_text("slug: current\n")
        (new / "rules/defaults.md").write_text("current\n" + self.original)
        self.invoke("update")
        self.assertIn("Local policy", previous.read_text())
        self.assertFalse(destination.exists())
        before = self.snapshot()
        args = ["update", "--move", "rule:departing/defaults=rule:current/defaults"]
        self.invoke(*args, "--dry-run")
        self.invoke(*args, "--move", args[-1], status=1)
        self.invoke("update", "--move", "rule:departing/defaults=rule:sample/defaults", status=1)
        self.assertEqual(self.snapshot(), before)
        out = self.invoke(*args)
        self.assertFalse(previous.exists())
        self.assertEqual(destination.read_text(), "current\n" + self.original + "Local policy\n")
        self.assertEqual((self.agents / "rules/sample__defaults.md").read_text(), "sample\n" + self.original)
        receipt = re.search(r"Rollback receipt: (\w+)", out).group(1)
        self.invoke("rollback", receipt)
        self.assertEqual(self.snapshot(), before)

    def test_only_orphans_keep_files_and_refresh_registry(self):
        self.project = self.project.parent / "other"
        self.project.mkdir()
        self.invoke("install", "skill:sample/write")
        self.other.rename(self.project.parent / "retired.md")
        self.other.parent.rmdir()
        self.invoke("update")
        registry = json.loads((self.project / ".agents/registry.json").read_text())
        self.assertEqual(registry["components"][0]["status"], "orphaned")
        self.assertEqual((self.project / ".agents/skills/write/SKILL.md").read_text(), "Write briefly\n")

    def test_held_rename_freezes_bound_command_but_unrelated_update_advances(self):
        self.entry.parent.rename(self.entry.parent.with_name("inspect"))
        path = self.root / "references/command-capabilities.json"
        path.write_text(path.read_text().replace("sample/check", "sample/inspect"))
        candidate = self.owner / "skills/inspect/SKILL.md"
        candidate.write_text("Use local database\n")
        self.other.write_text("Verified new behavior\n")
        self.command.write_text("Run inspection\n")
        (self.agents / "policy.local.json").write_text(json.dumps({"version": 1, "checks": [
            {"component": "skill:inspect", "file": "SKILL.md", "forbid": ["local database"]}
        ]}))
        args = ["update", "--move", "skill:sample/check=skill:sample/inspect"]
        self.invoke(*args, status=2)
        self.assertEqual(self.local.read_text(), self.original)
        self.assertFalse((self.agents / "skills/inspect").exists())
        self.assertEqual((self.agents / "commands/verify.md").read_text(), "Run check\n")
        self.assertEqual((self.agents / "skills/write/SKILL.md").read_text(), "Verified new behavior\n")
        candidate.write_text("Use remote database\n")
        self.invoke(*args)
        self.assertFalse(self.local.exists())
        self.assertEqual((self.agents / "skills/inspect/SKILL.md").read_text(), "Use remote database\n")

    def test_policy_blocks_first_install_and_reinstall_of_required_group(self):
        policy = {"version": 1, "checks": [
            {"component": "skill:check", "file": "SKILL.md", "require": ["APPROVED CI"]}
        ]}
        self.project = self.project.parent / "other"
        self.project.mkdir()
        agents = self.project / ".agents"
        agents.mkdir()
        (agents / "policy.local.json").write_text(json.dumps(policy))
        args = ["install", "command:sample/verify", "skill:sample/write"]
        for _ in range(2):
            output = self.invoke(*args, status=2)
            self.assertIn("skipped installation", output)
            self.assertEqual(set(installer.load_lock(self.project)["components"]), {"skill:sample/write"})
            self.assertFalse((agents / "commands/verify.md").exists())
            self.assertFalse((agents / "skills/check").exists())
        self.entry.write_text("Use approved CI\n")
        self.invoke(*args)
        self.assertEqual((agents / "skills/check/SKILL.md").read_text(), "Use approved CI\n")
        self.entry.write_text("Do something else\n")
        self.command.write_text("Unsafe revision\n")
        self.invoke(*args, status=2)
        self.assertEqual((agents / "skills/check/SKILL.md").read_text(), "Use approved CI\n")
        self.assertEqual((agents / "commands/verify.md").read_text(), "Run check\n")

    def test_stale_backup_or_lock_cannot_redirect_or_destroy_local_files(self):
        lock_path = self.agents / installer.LOCK_NAME
        external = self.project.parent / "old-lock.json"
        lock_path.rename(external)
        lock_path.symlink_to(external)
        self.invoke("update", status=1)
        failures = installer._rollback([installer._Swap(self.local, self.project / "missing")])
        self.assertTrue(failures)
        self.assertEqual(self.local.read_text(), self.original)

    def test_upgrading_old_ignore_block_cannot_expose_new_profiles_on_rollback(self):
        ignores = self.project / ".gitignore"
        support = self.agents / cli.SUPPORT_LOCK_NAME
        record = json.loads(support.read_text())
        key = ".gitignore#local-runtime-files"
        previous = cli._render_managed_block(
            "local-runtime-files", ".agents/personalization.local.json\n.agents/.updates/", line_style=True
        )
        ignores.write_text(previous)
        record["block_bases"][key] = previous
        record["blocks"][key] = cli._text_sha256(previous)
        support.write_text(json.dumps(record))
        out = self.invoke("update")
        self.invoke("configure", "--scope", "user", "--set", "output.language=Spanish")
        receipt = re.search(r"Rollback receipt: (\w+)", out).group(1)
        self.assertEqual((self.agents / ".updates/rollback" / receipt).stat().st_mode & 0o077, 0)
        before = self.snapshot()
        self.assertIn("ignore rule", self.invoke("rollback", receipt, status=1))
        self.assertEqual(before, self.snapshot())
        (self.agents / "personalization.user.local.json").rename(self.project.parent / "private.json")
        self.invoke("rollback", receipt)
        self.assertEqual(ignores.read_text(), previous)

    def test_interrupt_rolls_back_lock_support_blocks_and_components_then_restores_by_receipt(self):
        before = self.snapshot()
        self.entry.write_text("Replacement\n")
        (self.root / "references/agent-runtime-rule.md").write_text("Changed instructions.")
        real_sync = cli._sync_project_runtime
        def interrupt(*args, **kwargs):
            real_sync(*args, **kwargs)
            if not kwargs["dry_run"]:
                raise KeyboardInterrupt
        with patch.object(cli, "_sync_project_runtime", side_effect=interrupt), self.assertRaises(KeyboardInterrupt):
            self.invoke("update")
        self.assertEqual(before, self.snapshot())
        out = self.invoke("update")
        receipt = re.search(r"Rollback receipt: (\w+)", out).group(1)
        self.local.write_text("Later local edit\n")
        self.invoke("rollback", receipt, status=1)
        self.assertEqual(self.local.read_text(), "Later local edit\n")
        self.local.write_text("Replacement\n")
        self.invoke("rollback", receipt)
        self.assertEqual(before, self.snapshot())

    def test_scoped_consent_export_restore_and_quarantine(self):
        self.invoke("configure", "--scope", "organization", "--set", "output.language=English")
        self.invoke("configure", "--scope", "user", "--skill", "check", "--set", "output.language=Spanish")
        self.invoke("configure", "--set", "output.language=French", "--dry-run")
        resolved = json.loads(self.invoke("context", "skill:sample/check"))
        self.assertEqual(resolved["values"]["output.language"], "Spanish")
        other = json.loads(self.invoke("context", "skill:sample/write"))
        self.assertEqual(other["values"]["output.language"], "English")
        self.invoke("configure", "--set", "output.language=French")
        resolved = json.loads(self.invoke("context", "skill:sample/check"))
        self.assertEqual(resolved["values"]["output.language"], "French")
        file = self.project.parent / "portable.json"
        args = ["--scope", "user", "--file", str(file)]
        self.invoke("preferences", "export", *args)
        self.assertEqual(file.stat().st_mode & 0o777, 0o600)
        self.assertNotIn("French", file.read_text())
        self.assertNotIn("English", file.read_text())
        file.write_text(file.read_text().replace("check", "old"))
        self.invoke("preferences", "restore", *args, status=2)
        self.invoke("preferences", "restore", *args, "--rename", "old=check")
        fake_credential = "token=" + "x" * 24
        self.invoke("configure", "--set", f"output.language={fake_credential}", status=1)
        self.invoke("configure", "--set", "content.topic=sensitive", status=1)
        self.invoke("configure", "--set", "output.language=German")
        self.assertTrue(any(self.agents.glob("personalization.*.local.*.local.json")))
        with self.assertRaisesRegex(context.RuntimeContextError, "nothing saved"):
            context.interactive_configure(project=self.project, input_fn=lambda p: "no" if "Save" in p else "Example")
        self.assertNotIn("Example", (self.agents / "personalization.local.json").read_text())

    def test_weekly_preview_checks_stable_only(self):
        with patch.object(cli, "run") as git:
            git.return_value.stdout = "aaa refs/tags/v1.1.0\nbbb refs/tags/v1.2.0-rc\n"
            with redirect_stdout(StringIO()) as stdout:
                self.assertFalse(cli._stable_preview(self.root))
            self.assertIn("aaa", stdout.getvalue())
            self.assertNotIn("bbb", stdout.getvalue())

    def test_unknown_private_fields_never_enter_backups_and_split_preferences_stay_inactive(self):
        self.invoke("configure", "--set", "output.language=English")
        self.invoke("configure", "--skill", "check", "--set", "output.language=Spanish")
        path = self.agents / "registry.json"
        data = json.loads(path.read_text())
        data["components"].append({"kind": "skill", "name": "check", "id": "skill:second/check", "status": "current"})
        path.write_text(json.dumps(data))
        resolved = json.loads(self.invoke("context", "skill:sample/check"))
        self.assertEqual(resolved["values"]["output.language"], "English")
        path = self.agents / "personalization.local.json"
        path.write_text(json.dumps({"unknown": {"credential": "private value"}}))
        before = self.snapshot()
        self.invoke("configure", "--set", "output.language=French", "--dry-run", status=1)
        self.invoke("configure", "--set", "output.language=French", status=1)
        self.assertEqual(self.snapshot(), before)

    def test_runtime_contract_cannot_redirect_preferences_to_managed_policy(self):
        contract = self.agents / "runtime-contract.json"
        data = json.loads(contract.read_text())
        data["personalization"]["project_store"] = ".agents/policy.local.json"
        contract.write_text(json.dumps(data))
        self.invoke("configure", "--set", "output.language=English", status=1)
        self.assertFalse((self.agents / "policy.local.json").exists())

    def test_skip_setup_and_block_private_backup_of_invocation_data(self):
        with patch.object(cli.sys.stdin, "isatty", return_value=True), patch.object(
            context, "interactive_configure", side_effect=context.SetupDeclined("nothing saved")
        ):
            self.invoke("install", "plugin:sample", "--setup")
        path = self.agents / "personalization.local.json"
        self.assertFalse(path.exists())
        path.write_text(json.dumps({"content": {"topic": "one invocation"}}))
        before = self.snapshot()
        self.invoke("configure", "--set", "output.language=Spanish", status=1)
        self.assertEqual(self.snapshot(), before)

    def test_bad_policy_and_interrupted_release_stop_before_changes(self):
        path = self.agents / "policy.local.json"
        path.write_text('{"version":1,"checks":[{"file":"SKILL.md"}]}')
        before = self.snapshot()
        self.invoke("update", status=1)
        self.assertEqual(self.snapshot(), before)
        path.unlink()
        (self.project / ".plugin-install-interrupted").mkdir()
        self.assertIn("incomplete transaction", self.invoke("update", status=1))


if __name__ == "__main__":
    unittest.main()
