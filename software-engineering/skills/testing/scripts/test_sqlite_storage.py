"""SQLite lifecycle checks. Run as a separate process to limit SQLite's heap."""

import json
import os
import sqlite3
import unittest
from contextlib import closing, nullcontext
from pathlib import Path
from uuid import uuid4

from disposable_storage import Receipt, _owned_resource, disposable_storage, release


def bounded_connection(target=":memory:"):
    db = sqlite3.connect(target, uri=True, isolation_level=None, cached_statements=0)
    try:
        db.execute("PRAGMA temp_store=MEMORY")
        db.execute("PRAGMA page_size=4096")
        db.execute("PRAGMA cache_size=-128")
        limits = (
            db.execute("PRAGMA temp_store").fetchone(),
            db.execute("PRAGMA journal_mode=MEMORY").fetchone(),
            db.execute("PRAGMA page_size").fetchone(),
            db.execute("PRAGMA max_page_count=32").fetchone(),
        )
        if limits != ((2,), ("memory",), (4096,), (32,)):
            raise RuntimeError(f"SQLite fixture bounds unavailable: {limits}")
        return db
    except BaseException:
        db.close()
        raise


class SQLiteAdapter:
    """Single connection in an isolated process and, on CI, a private directory."""

    def __init__(self, root=None):
        self.key = uuid4().hex
        self.path = root / self.key / "fixture.sqlite" if root else None
        self.directory = self.identity = self.db = None

    def create_exclusive(self, run_id):
        target = ":memory:"
        if self.path:
            self.path.parent.mkdir(mode=0o700)
            self.directory = self.path.parent.lstat()
        try:
            if self.path:
                # Never open an existing database or use an application URL.
                with self.path.open("xb") as empty:
                    self.identity = os.fstat(empty.fileno())
                target = self.path.as_uri() + "?mode=rw"
            self.db = bounded_connection(target)
            self.db.execute("CREATE TABLE ownership (run_id TEXT PRIMARY KEY)")
            self.db.execute("INSERT INTO ownership VALUES (?)", (run_id,))
            return Receipt(run_id, self.key)
        except BaseException:
            self._close()
            raise

    def directory_remains(self):
        if self.path is None:
            return False
        try:
            self.path.parent.lstat()
        except FileNotFoundError:
            return False
        return True

    def lookup(self, resource_id):
        if resource_id != self.key:
            raise RuntimeError("Unknown resource")
        if self.db is None:
            if self.directory_remains():
                raise RuntimeError("Fixture directory remains")
            return None
        if self.path and not os.path.samestat(self.path.lstat(), self.identity):
            raise RuntimeError("Fixture file replaced")
        [(owner,)] = self.db.execute("SELECT run_id FROM ownership").fetchall()
        return Receipt(owner, self.key)

    def remove_if_owned_and_idle(self, receipt):
        if self.lookup(receipt.resource_id) != receipt or self.db.in_transaction:
            raise RuntimeError("Changed owner or active transaction")
        self._close()

    def _close(self):
        if self.db is not None:
            self.db.close()
            self.db = None
        if self.path:
            if not os.path.samestat(self.path.parent.lstat(), self.directory):
                raise RuntimeError("Fixture directory replaced")
            if self.identity and os.path.samestat(self.path.lstat(), self.identity):
                self.path.unlink()
            self.path.parent.rmdir()  # Never recursively remove unexpected entries.


class SQLiteTests(unittest.TestCase):
    def exercise(self, root=None, reserve=None):
        # A separate, pre-existing connection must stay alive and unchanged.
        with closing(bounded_connection()) as other:
            other.execute("CREATE TABLE unrelated (id INTEGER)")
            other.execute("INSERT INTO unrelated VALUES (42)")
            cases = (
                ("success", nullcontext()),
                ("sql-error", self.assertRaises(sqlite3.IntegrityError)),
                ("cancel", self.assertRaisesRegex(sqlite3.OperationalError, "interrupted")),
                ("interrupt", self.assertRaises(KeyboardInterrupt)),
            )
            for case, outcome in cases:
                with self.subTest(case=case):
                    self.run_case(root, reserve, case, outcome)
                    self.assertEqual(other.execute("SELECT id FROM unrelated").fetchall(), [(42,)])

    def run_case(self, root, reserve, case, outcome):
        adapter = SQLiteAdapter(root)
        report = {"case": case, "fixture_id": adapter.key}
        fixture = _owned_resource(adapter, report) if root is None else disposable_storage(
            adapter, root, peak_bytes=1 << 20, reserve_bytes=reserve, cap_bytes=1 << 20,
            report=report,
        )
        try:
            with outcome, fixture as receipt:
                db = adapter.db
                # Check both active work and a real change of owner, then undo the probe.
                db.execute("BEGIN")
                try:
                    with self.assertRaisesRegex(RuntimeError, "active transaction"):
                        release(adapter, receipt)
                    db.execute("UPDATE ownership SET run_id='another-run'")
                    with self.assertRaisesRegex(RuntimeError, "Ownership mismatch"):
                        release(adapter, receipt)
                finally:
                    db.execute("ROLLBACK")
                self.assertEqual(adapter.lookup(receipt.resource_id), receipt)
                db.execute("CREATE TABLE sample (id INTEGER PRIMARY KEY)")
                db.execute("INSERT INTO sample VALUES (1)")
                self.assertEqual(db.execute("SELECT id FROM sample").fetchall(), [(1,)])
                if adapter.path:
                    report["database_bytes"] = adapter.path.stat().st_size
                    self.assertGreater(report["database_bytes"], 0)
                    self.assertLessEqual(report["database_bytes"], 32 * 4096)
                else:
                    self.assertEqual(db.execute("PRAGMA database_list").fetchall(), [(0, "main", "")])
                if case == "sql-error":
                    db.execute("INSERT INTO sample VALUES (1)")
                if case == "cancel":
                    db.set_progress_handler(lambda: 1, 1)
                    try:
                        db.execute("SELECT * FROM sample").fetchall()
                    finally:
                        db.set_progress_handler(None, 0)
                if case == "interrupt":
                    raise KeyboardInterrupt
            with self.assertRaises(sqlite3.ProgrammingError):
                db.execute("SELECT 1")
            self.assertEqual(report["cleanup"], "verified absent")
            release(adapter, receipt)  # A repeated release must be harmless.
        finally:
            if adapter.path:
                report["fixture_dir_remaining"] = adapter.directory_remains()
                if not report["fixture_dir_remaining"]:
                    report["leftover_bytes"] = 0
                print(json.dumps(report, sort_keys=True), flush=True)
        if adapter.path:
            self.assertFalse(report["fixture_dir_remaining"])
            self.assertIn("free_before", report)
            self.assertIn("free_after", report)

    def test_in_memory(self):
        self.exercise()

    @unittest.skipUnless(os.environ.get("PLUGINS_SQLITE_EPHEMERAL") == "1",
                         "requires explicit disposable CI authorization")
    def test_ephemeral_runner_disk(self):
        self.assertEqual(os.environ.get("CI"), "true")
        root = Path(os.environ["RUNNER_TEMP"])
        self.assertTrue(root.is_absolute() and root.is_dir() and not root.is_symlink())
        self.exercise(root, int(os.environ["PLUGINS_SQLITE_RESERVE_BYTES"]))


if __name__ == "__main__":
    # This limit affects every SQLite connection in this isolated test process.
    with closing(sqlite3.connect(":memory:")) as control:
        limit = control.execute("PRAGMA hard_heap_limit=8388608").fetchone()
        if not limit or not 0 < limit[0] <= 8388608:
            raise RuntimeError("SQLite must support an 8 MiB hard heap limit")
        unittest.main()
