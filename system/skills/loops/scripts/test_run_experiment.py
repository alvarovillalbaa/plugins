#!/usr/bin/env python3
"""Exercise the local evaluator with synthetic files and read-only Git calls."""

import contextlib
import io
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import run_experiment as runner


class ExperimentTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.folder = self.root / ".autoresearch/demo/trial"
        self.folder.mkdir(parents=True)
        self.results = self.folder / "results.tsv"
        self.target = self.root / "trial.txt"
        self.target.write_text("candidate")
        (self.folder / "config.cfg").write_text(
            "target = trial.txt\nevaluate_cmd = echo score=2\nmetric = score\nmetric_direction = lower\n"
        )
        runner.append_result(self.results, "prior", "1", "baseline", "control")

    def git(self, command, cwd):
        self.assertEqual(self.root, cwd)
        outputs = {
            ("git", "branch", "--show-current"): "autoresearch/demo/trial",
            ("git", "diff", "--name-only", "HEAD"): "trial.txt",
        }
        return subprocess.CompletedProcess(command, 0, stdout=outputs[tuple(command)])

    def trial(self):
        with patch.object(runner, "run", self.git), contextlib.redirect_stdout(io.StringIO()):
            return runner.run_single(self.root, "demo/trial", "one\tchange\nonly", timeout=5)

    def test_discard_is_a_decision_only_and_uses_baseline(self):
        self.assertEqual(self.trial(), 1)
        self.assertEqual(self.target.read_text(), "candidate")
        self.assertIn("2.0\tdiscard\tone change only", self.results.read_text())

    def test_timeout_and_bad_metrics_preserve_edits(self):
        with patch.object(runner, "evaluate", side_effect=subprocess.TimeoutExpired("trial", 1)):
            self.assertEqual(self.trial(), 2)
        for output in ("score=NaN", "score=1 score=2", "", "score=0.1unparsed"):
            with self.subTest(output=output), patch.object(runner, "evaluate", return_value=output):
                self.assertEqual(self.trial(), 2)
                self.assertEqual(self.target.read_text(), "candidate")
        self.assertEqual(self.results.read_text().count("\tcrash\t"), 5)

    def test_concurrent_change_stops_without_recording_a_score(self):
        def mutate(*args):
            self.target.write_text("another editor")
            return "score=0.1"

        with patch.object(runner, "evaluate", side_effect=mutate):
            with self.assertRaisesRegex(runner.ExperimentError, "changed during evaluation"):
                self.trial()
        self.assertEqual(self.target.read_text(), "another editor")
        self.assertEqual(len(self.results.read_text().splitlines()), 2)

    def test_invalid_budget_or_experiment_never_runs(self):
        for name, timeout in (("demo/trial", 0), ("../trial", 1), ("/demo/trial", 1)):
            with self.assertRaises(runner.ExperimentError):
                runner.run_single(self.root, name, "fixture", timeout)


if __name__ == "__main__":
    unittest.main()
