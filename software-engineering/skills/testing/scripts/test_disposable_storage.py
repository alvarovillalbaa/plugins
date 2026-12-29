"""Synthetic T3 storage and readiness tests. No real database or network."""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from disposable_storage import Receipt, disposable_storage, release


class FixtureAdapter:
    def __init__(self):
        self.volumes = {"old": Receipt("another-run", "old")}
        self.removed = []

    def create_exclusive(self, run_id):
        receipt = Receipt(run_id, "temporary")
        self.volumes[receipt.resource_id] = receipt
        return receipt

    def lookup(self, resource_id):
        return self.volumes.get(resource_id)

    def remove_if_owned_and_idle(self, receipt):
        if self.lookup(receipt.resource_id) != receipt:
            raise RuntimeError("changed owner")
        self.removed.append(receipt.resource_id)
        del self.volumes[receipt.resource_id]


class StorageTests(unittest.TestCase):
    def setUp(self):
        self.adapter = FixtureAdapter()
        self.report = {}
        self.budget = dict(peak_bytes=25, reserve_bytes=30, cap_bytes=25)
        usage = patch("disposable_storage.disk_usage", return_value=SimpleNamespace(free=55))
        self.measure = usage.start()
        self.addCleanup(usage.stop)

    def fixture(self):
        return disposable_storage(self.adapter, ".", report=self.report, **self.budget)

    def check_released(self):
        self.assertEqual(self.adapter.volumes, {"old": Receipt("another-run", "old")})
        self.assertEqual(self.adapter.removed, ["temporary"])
        self.assertEqual(self.report["cleanup"], "verified absent")
        self.assertEqual(self.report["free_before"], 55)
        self.assertIn("free_after", self.report)

    def test_success_and_measurement(self):
        with self.fixture() as receipt:
            self.assertEqual(self.adapter.lookup(receipt.resource_id), receipt)
            self.measure.return_value = SimpleNamespace(free=54)
        self.check_released()
        self.assertEqual(self.report["free_after"], 54)

    def test_failure_and_cancellation(self):
        for error in (ValueError, KeyboardInterrupt, TimeoutError):
            with self.subTest(error=error):
                self.adapter = FixtureAdapter()
                with self.assertRaises(error), self.fixture():
                    raise error()
                self.check_released()

    def test_preflight_holds_before_creation(self):
        for value in (None, float("nan"), -1, 0, 26):
            self.budget["peak_bytes"] = value
            with self.assertRaises((ValueError, RuntimeError)), self.fixture():
                self.fail("unexpected provisioning")
        self.budget.update(cap_bytes=100, peak_bytes=25)
        self.measure.return_value = SimpleNamespace(free=40)
        with self.assertRaises(RuntimeError), self.fixture():
            self.fail("reserve would be lost")
        self.assertEqual(list(self.adapter.volumes), ["old"])

    def test_crash_recovery_does_not_replay_or_trust_display_names(self):
        receipt = self.adapter.create_exclusive("recorded-run")
        with self.assertRaises(RuntimeError):
            release(self.adapter, Receipt("recorded-run", "old"))
        release(self.adapter, receipt)
        release(self.adapter, receipt)
        self.assertEqual(self.adapter.removed, ["temporary"])
        self.assertEqual(list(self.adapter.volumes), ["old"])

    def test_replaced_storage_is_left_untouched(self):
        with self.assertRaisesRegex(RuntimeError, "Ownership mismatch"), self.fixture():
            self.adapter.volumes["temporary"] = Receipt("other-owner", "temporary")
        self.assertFalse(self.adapter.removed)
        self.assertEqual(self.report["cleanup"], "unverified")
        self.assertIn("free_after", self.report)

    def test_failed_cleanup_is_visible(self):
        self.adapter.remove_if_owned_and_idle = lambda receipt: None
        with self.assertRaisesRegex(RuntimeError, "Storage remains"), self.fixture():
            pass
        self.assertEqual(self.report["cleanup"], "unverified")
        self.assertEqual(self.report["resource_id"], "temporary")


class ProbeTests(unittest.TestCase):
    def test_probe_never_uses_generic_url_or_passes_secrets(self):
        script = Path(__file__).with_name("check_test_db.sh")
        with tempfile.TemporaryDirectory() as work:
            client = Path(work) / "pg_isready"
            args = Path(work) / "args"
            client.write_text('#!/bin/sh\nprintf "%s\\n" "$@" > "' + str(args) + '"\n')
            client.chmod(0o700)
            env = {"PATH": work + os.pathsep + os.environ["PATH"],
                   "DATABASE_URL": "postgres://example.org/shared"}
            for url in ("", "other://example.org/db", "postgres://example.org/app?host=other"):
                env["TEST_DATABASE_URL"] = url
                result = subprocess.run(["bash", script], env=env, capture_output=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(args.exists())
            env["TEST_DATABASE_URL"] = "postgres://tester:synthetic@example.org:5555/app_test"
            result = subprocess.run(["bash", script], env=env, capture_output=True, check=True)
            self.assertEqual(args.read_text().splitlines(), ["-h", "example.org", "-p", "5555", "-t", "3"])
            self.assertNotIn(b"synthetic", result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
