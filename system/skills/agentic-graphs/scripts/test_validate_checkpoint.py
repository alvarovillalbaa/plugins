#!/usr/bin/env python3
"""Offline evidence replay, interruption and revision regressions."""

import copy
import unittest
from pathlib import Path

from validate_checkpoint import load, replay


EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "release-checkpoint.json"


class CheckpointTests(unittest.TestCase):
    def setUp(self):
        self.data = load(EXAMPLE)
        self.events = self.data["events"]

    def append(self, kind, **fields):
        self.events.append(dict(kind=kind, seconds=self.events[-1]["seconds"] + 1, cost=0, **fields))

    def test_ui_rejection_resume_and_one_join(self):
        previous = copy.deepcopy(self.data)
        previous["events"] = previous["events"][:6]
        interrupted = replay(previous)
        self.assertEqual(interrupted["versions"], {"contract": 2, "api": 5})
        self.assertEqual(interrupted["graph"]["nodes"][2]["status"], "failed")
        result = replay(self.data, previous)
        self.assertEqual(result["spent"]["runs"], 5)
        self.assertEqual(result["graph"]["status"], "complete")
        self.assertEqual(result["versions"], {"contract": 2, "api": 5, "ui": 8, "integrate": 10})
        self.events.append(self.events[-1])
        with self.assertRaisesRegex(ValueError, "exactly once"):
            replay(self.data)

    def test_previous_selection_history_and_caps_cannot_change(self):
        for field in ("limits", "events", "work_id", "plan", "excluded"):
            with self.subTest(field=field):
                modified = copy.deepcopy(self.data)
                if field == "events":
                    modified[field][5]["evidence"] = "rewritten"
                else:
                    modified[field] = {}
                with self.assertRaisesRegex(ValueError, "unchanged"):
                    replay(modified, self.data)

    def test_reopen_only_affected_nodes_and_require_current_evidence(self):
        self.append("invalidate", node="ui", evidence="review-found-layout-drift")
        result = replay(self.data)
        self.assertEqual(result["versions"], {"contract": 2, "api": 5})
        self.assertEqual(result["graph"]["global_verification"], [])
        self.assertEqual(result["remaining"]["runs"], 5)
        self.append("start", node="ui", effect="ui-v3", inputs={"contract": 2})
        self.append("accept", node="ui", results=[True], handoff=self.events[7]["handoff"])
        self.append("start", node="integrate", effect="combined-v2", inputs={"api": 5, "ui": 8})
        with self.assertRaisesRegex(ValueError, "stale join"):
            replay(self.data)
        self.events[-1]["inputs"]["ui"] = 14
        self.assertEqual(replay(self.data)["remaining"]["runs"], 3)

    def test_unrelated_or_missing_input_cannot_replace_a_join(self):
        for inputs in ({"api": 5}, {"api": 5, "ui": 8, "mobile": 0}, {"api": 5, "ui": True}):
            with self.subTest(inputs=inputs):
                self.events[8]["inputs"] = inputs
                with self.assertRaises(ValueError):
                    replay(self.data)

    def test_time_spend_node_and_retry_limits_survive_resume(self):
        for field, value in (("cost", 1), ("seconds", 101), ("runs", 6)):
            with self.subTest(field=field):
                changed = copy.deepcopy(self.data)
                if field == "cost":
                    changed["events"][4]["cost"] = value
                elif field == "seconds":
                    changed["limits"]["seconds"] = value
                else:
                    changed["carried"]["runs"] = value
                with self.assertRaises(ValueError):
                    replay(changed)
        self.data["plan"]["nodes"][2]["max_retries"] = 0
        with self.assertRaisesRegex(ValueError, "max_retries"):
            replay(self.data)

    def test_unknown_effect_requires_readback_and_same_key_when_absent(self):
        del self.events[5:]
        self.append("unknown", node="ui", evidence="timeout")
        self.assertEqual(replay(self.data)["unknown"], ["ui"])
        self.append("reject", node="ui", evidence="assumed-failure")
        with self.assertRaisesRegex(ValueError, "reconcile unknown"):
            replay(self.data)
        self.events.pop()
        self.append("readback", node="ui", evidence="owner-record", outcome="absent")
        self.append("start", node="ui", inputs={"contract": 2}, effect="new-key")
        with self.assertRaisesRegex(ValueError, "retain its effect"):
            replay(self.data)
        self.events[-1]["effect"] = "ui-v1"
        self.assertEqual(replay(self.data)["spent"]["runs"], 4)

    def test_applied_effect_is_verified_without_replay(self):
        del self.events[5:]
        self.append("unknown", node="ui", evidence="timeout")
        self.append("readback", node="ui", evidence="owner-receipt", outcome="applied")
        self.append("accept", node="ui", handoff=load(EXAMPLE)["events"][7]["handoff"], results=[True])
        self.assertEqual(replay(self.data)["spent"]["runs"], 3)
        self.append("invalidate", node="ui", evidence="changed-review")
        self.append("start", node="ui", inputs={"contract": 2}, effect="ui-v1")
        with self.assertRaisesRegex(ValueError, "duplicate intended effect"):
            replay(self.data)

    def test_pending_workers_and_overlapping_writes(self):
        del self.events[4:]
        self.append("invalidate", node="contract", evidence="contract-changed")
        with self.assertRaisesRegex(ValueError, "reconcile affected"):
            replay(self.data)
        self.data["plan"]["nodes"][2]["writes"] = ["Services/API/client"]
        with self.assertRaisesRegex(ValueError, "overlapping write scopes"):
            replay(self.data)

    def test_host_evidence_and_acceptance_are_mandatory(self):
        self.events[4]["results"] = [False]
        with self.assertRaisesRegex(ValueError, "criterion to pass"):
            replay(self.data)
        self.events[4]["results"] = [True]
        self.events[4]["handoff"]["verification_evidence"] = ["not-in-plan"]
        with self.assertRaisesRegex(ValueError, "not declared"):
            replay(self.data)

    def test_incomplete_or_wrong_typed_records_fail_cleanly(self):
        for field in self.data:
            with self.subTest(field=field):
                changed = dict(self.data)
                changed[field] = None
                with self.assertRaises(ValueError):
                    replay(changed)

    def test_declared_but_unverified_artifact_cannot_certify_a_join(self):
        self.events[-1]["verification"] = ["ui-diff"]
        with self.assertRaisesRegex(ValueError, "current verification evidence"):
            replay(self.data)


if __name__ == "__main__":
    unittest.main()
