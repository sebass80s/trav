"""Regression through the offline backtest command and private SQLite importer."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from engine import WEIGHTS, combine
import test_historical_pipeline as historical_fixture
from weight_backtest import weighted, weights_from


class WeightTests(unittest.TestCase):
    def test_baseline_and_missing_weight(self):
        for features in ({}, {"form": 80, "start": None, "distance": 0}):
            expected = combine(features)
            score, cov = weighted(features, WEIGHTS)
            self.assertAlmostEqual(score, expected["partial_score"])
            self.assertEqual(cov, expected["coverage_pct"])
        a = dict(WEIGHTS, start=0, driver=20)
        self.assertEqual(weighted({"form": 80}, a), weighted({"form": 80}, WEIGHTS))

    def test_invalid_config(self):
        for alternative in (dict(WEIGHTS, odds=1), dict(WEIGHTS, form=26),
                            dict(WEIGHTS, form=35, driver=0, speed=True)):
            with self.assertRaises(ValueError):
                weights_from(json.dumps(dict(split_date="2024-01-01",
                                             variants={"test": alternative})).encode())

    def test_import_and_cli(self):
        fixture = historical_fixture.Tests()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        fixture.add_event(2)
        fixture.sign(fixture.events[1], "2024-03-02T12:00:00Z")
        self.assertEqual(fixture.execute()["matched_result_races"], 2)
        config = fixture.root / "weights.json"
        config.write_text(json.dumps(dict(split_date="2024-03-03",
            variants={"shift": dict(WEIGHTS, start=0, driver=20)})))
        cmd = [sys.executable, str(Path(__file__).with_name("weight_backtest.py")),
               str(fixture.db), "--config", str(config)]
        original = fixture.db.read_bytes()
        report = json.loads(subprocess.check_output(cmd))
        self.assertEqual((report["races"], report["entrants"]), (1, 2))
        self.assertEqual(report["timing_status"], {"unverified": 1})
        self.assertEqual(report["variants"]["shift"]["races_rank_changed"], 0)
        self.assertEqual(report["variants"]["baseline"]["unavailable_weight"], 100)
        control = json.loads(subprocess.check_output(cmd + ["--holdout-candidate", "shift"]))
        self.assertEqual(control["races"], 1)
        self.assertEqual(control["status"], "insufficient_history")
        self.assertNotIn("variants", control)
        self.assertEqual(fixture.db.read_bytes(), original)
