from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import harness_audit


FAILURE_RECORD = (
    "A retry dropped the original source path after a failed copy. Preserve the "
    "source until destination bytes are verified, and record the destination "
    "checksum before retiring the original. The focused retry check passes.\n"
)


class MemoryQualityTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory(prefix="codex-afs-peer-harness-")
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "repo"
        self.root.mkdir()

    def write(self, relative: str, text: str = FAILURE_RECORD) -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def score(self) -> harness_audit.Dimension:
        return harness_audit.score_memory_quality(self.root, [])

    def test_missing_failure_records_award_no_points(self) -> None:
        self.assertEqual(self.score().score, 0)

    def test_populated_root_gaps_awards_two_points(self) -> None:
        self.write("GAPS.md")

        result = self.score()

        self.assertEqual(result.score, 2)
        self.assertEqual(result.evidence, ["Populated failure-tracking files: GAPS.md"])

    def test_populated_dated_fix_awards_two_points(self) -> None:
        self.write("docs/fixes/2026/11-18/retry-source-preservation.md")
        self.write("docs/fixes/index.md", "# Fixes\n\nTODO\n")

        result = self.score()

        self.assertEqual(result.score, 2)
        self.assertEqual(
            result.evidence,
            ["Populated failure-tracking files: docs/fixes/2026/11-18/retry-source-preservation.md"],
        )

    def test_retired_files_need_migration_even_when_populated(self) -> None:
        for name in ("REGRESSIONS.md", "FRICTION.md"):
            for content in ("# TODO", FAILURE_RECORD):
                with self.subTest(name=name, content=content):
                    path = self.write(name, content)
                    result = self.score()
                    self.assertEqual(result.score, 0)
                    self.assertIn(f"{name} is retired.", result.gaps)
                    path.unlink()

    def test_brief_friction_and_standalone_profile(self) -> None:
        self.write("knowledge/INDEX.md", "# Topics")
        self.write("logs/2026/12-29/changes.md", "Friction: approval timed out.\n")
        self.write("docs/fixes/2026/12-29/outside.md")
        self.assertEqual(self.score().evidence, ["Populated failure-tracking files: logs/2026/12-29/changes.md"])

    def test_research_requires_a_living_unit(self) -> None:
        headings = ["Questions and order", "Hypotheses", "Reasoning", "Method", "Evidence and status"]
        body = "## Questions and order\n1. What happens when a copy fails?\n"
        body += "\n".join(f"## {heading}\n{FAILURE_RECORD}" for heading in headings[1:])
        self.write("docs/research/2026/README.md", body)
        self.write("docs/research/links/README.md", body.split("## Method")[0])
        self.assertEqual(self.score().score, 0)
        for example in ("~~~html\n<!--\n~~~", "```html\n<!--\n```", "The token `<!--` opens a comment.", "<!--\n~~~html\n-->"):
            with self.subTest(example=example):
                content = body.replace("## Method", example + "\n\n   ## Method ##  ")
                self.write("docs/research/links/README.md", content)
                self.assertEqual(self.score().evidence, ["Research unit definitions: docs/research/links/README.md"])

    def test_examples_and_unordered_questions_are_not_research(self) -> None:
        body = "## Questions and order\n1. Which route loses links?\n"
        body += "\n".join(f"## {name}\n{FAILURE_RECORD}" for name in ("Hypotheses", "Reasoning", "Method", "Evidence and status"))
        for content in ("<!--\n" + body + "\n-->", body.replace("## ", "    ## "), "~~~~md\n" + body + "\n~~~~", body.replace("1. ", "- "),
                        body.replace(FAILURE_RECORD, "### More details\n", 1)):
            with self.subTest(content=content[:40]):
                self.write("docs/research/links/README.md", content)
                self.assertEqual(self.score().score, 0)

    def test_lessons_need_a_domain_and_real_calendar_date(self) -> None:
        self.write("docs/lessons/README.md")
        self.write("docs/lessons/2026/12-29/missing-domain.md")
        self.write("docs/lessons/api/2025/02-29/invalid.md")
        self.write("docs/fixes/2026/13-01/invalid.md")
        self.write("docs/logs/2026/02-30/changes.md", "Friction in the fixture.")
        self.assertEqual(self.score().score, 0)
        self.write("docs/lessons/api/2024/02-29/bundle/retry.md")
        self.assertEqual(self.score().score, 2)

    def test_explicit_shell_overrides_heuristics(self) -> None:
        self.write(".afs-profile.json", '{"version": 1, "profile": "root"}')
        self.write("fixes/2026/12-29/repair.md")
        self.write("docs/fixes/2026/12-29/other.md")
        self.assertEqual(self.score().evidence, ["Populated failure-tracking files: fixes/2026/12-29/repair.md"])

    def test_placeholder_only_modern_docs_award_no_points(self) -> None:
        self.write("GAPS.md", "# Known gaps\n\nTODO\n")
        self.write("docs/fixes/index.md", "")
        self.write("docs/fixes/2026/11-18/blank.md", " \n\t\n")
        self.write("docs/fixes/2026/11-18/headings.md", "# Placeholder heading\n" * 20)
        self.write("docs/fixes/2026/11-18/todo.md", "# Follow-up\n\nTODO\n")

        result = self.score()

        self.assertEqual(result.score, 0)
        self.assertEqual(result.evidence, [])
        self.assertIn("GAPS.md exists but appears empty.", result.gaps)

    def test_modern_records_share_one_award_and_exclude_retired_files(self) -> None:
        for name in (
            "REGRESSIONS.md",
            "FRICTION.md",
            "GAPS.md",
            "docs/fixes/2026/11-18/first.md",
            "docs/fixes/2026/11-18/second.md",
        ):
            self.write(name)

        result = self.score()

        self.assertEqual(result.score, 2)
        self.assertEqual(len(result.evidence), 1)
        self.assertIn("GAPS.md", result.evidence[0])
        self.assertNotIn("FRICTION.md", result.evidence[0])
        self.assertNotIn("REGRESSIONS.md", result.evidence[0])
        self.assertIn("docs/fixes/2026/11-18/second.md", result.evidence[0])

    def test_pruned_fix_files_and_markdown_named_directories_do_not_count(self) -> None:
        self.write("docs/fixes/.venv/generated.md")
        (self.root / "docs/fixes/directory.md").mkdir()

        self.assertEqual(self.score().score, 0)

    def test_failure_file_symlinks_cannot_credit_another_owner(self) -> None:
        outside = Path(self.tmp.name) / "other-owner.md"
        outside.write_text(FAILURE_RECORD, encoding="utf-8")
        for name in ("REGRESSIONS.md", "FRICTION.md", "GAPS.md", "docs/fixes/external.md"):
            with self.subTest(name=name):
                path = self.root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.symlink_to(outside)
                try:
                    self.assertEqual(self.score().score, 0)
                finally:
                    path.unlink()

    def test_fix_directory_symlinks_cannot_credit_another_owner(self) -> None:
        outside = Path(self.tmp.name) / "other-owner"
        outside.mkdir()
        (outside / "fix.md").write_text(FAILURE_RECORD, encoding="utf-8")
        (self.root / "docs").mkdir()
        (self.root / "docs/fixes").symlink_to(outside, target_is_directory=True)

        self.assertEqual(self.score().score, 0)

    def test_symlink_to_an_in_repo_fix_keeps_the_single_award(self) -> None:
        fix = self.write("docs/fixes/2026/11-18/retry.md")
        (self.root / "GAPS.md").symlink_to(fix)

        result = self.score()

        self.assertEqual(result.score, 2)
        self.assertIn("GAPS.md", result.evidence[0])


if __name__ == "__main__":
    unittest.main()
