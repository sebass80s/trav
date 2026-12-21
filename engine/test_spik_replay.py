"""Synthetic V64 tests; no live data, odds or wagers."""
import copy
import itertools
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from premiere import construct
from spik_replay import compare, leg_options


def fixture(row_limit=2):
    return dict(kind="experimental_rank_input", pool="V64", budget_sek=str(row_limit),
                row_price_sek="1.00", participants=2, captured_at="2024-01-01T10:00:00+01:00",
                first_start_at="2024-01-02T10:00:00+01:00", active_field_confirmed=True,
                field_source="synthetic", price_source="synthetic", model_version="synthetic",
                score_source="synthetic", legs=[
                    dict(leg=i, race_id=str(i), entries=[
                        dict(number=1, score=80, coverage=100),
                        dict(number=2, score=40 if i == 1 else 20, coverage=100),
                    ]) for i in range(1, 7)])


class Tests(unittest.TestCase):
    def test_prefers_covering_strong_runnerup_without_guard(self):
        doc = fixture()
        doc["legs"][0]["entries"][1]["score"] = 79
        score_only = compare(doc, min_gap=0, min_coverage=0)
        baseline = construct(doc)
        self.assertEqual(score_only["baseline"], baseline)
        self.assertEqual(score_only["experiment"]["selection"][0]["numbers"], [1, 2])
        self.assertEqual(score_only["experiment"]["selection"][1]["numbers"], [1])
        self.assertGreater(score_only["diagnostics"][0]["doubling_utility_multiplier"],
                           score_only["diagnostics"][1]["doubling_utility_multiplier"])

    def test_guard_does_not_increase_budget(self):
        doc = fixture()
        doc["legs"][0]["entries"][1]["score"] = 79
        doc["legs"][1]["entries"][0]["coverage"] = 50
        report = compare(doc)
        self.assertEqual(report["diagnostics"][0]["single_blockers"], ["lead_too_small"])
        self.assertEqual(report["diagnostics"][1]["single_blockers"], ["coverage_too_low"])
        self.assertEqual(report["minimum_guarded_rows"], 4)
        self.assertEqual(report["status"], "no_system_within_budget_under_rule")
        self.assertIsNone(report["experiment"])

    def test_tied_top_never_single(self):
        doc = fixture()
        doc["legs"][0]["entries"][1]["score"] = 80
        result = compare(doc, min_gap=0, min_coverage=0)
        self.assertEqual(result["diagnostics"][0]["single_blockers"], ["tied_top"])
        self.assertEqual(result["experiment"]["selection"][0]["numbers"], [1, 2])

    def test_no_market_dependency_or_input_mutation(self):
        doc = fixture()
        saved = copy.deepcopy(doc)
        expected = compare(doc)
        self.assertEqual(doc, saved)
        for leg in doc["legs"]:
            for e in leg["entries"]:
                e.update(odds=500 if e["number"] == 1 else 1.1, market_share=0)
        self.assertEqual(compare(doc), expected)
        self.assertIsNone(expected["win_probability"])

    def test_search_matches_exhaustive_and_preserves_cost(self):
        doc = fixture(row_limit=12)
        for i, leg in enumerate(doc["legs"], 1):
            leg["entries"].extend([dict(number=3, score=10 + i, coverage=100),
                                   dict(number=4, score=2 * i, coverage=100)])
            leg["entries"][1]["score"] = 70 - i * 5
        report = compare(doc)
        options = [leg_options(leg, 8, 2, 60, 12)[1] for leg in doc["legs"]]
        expected = max(sum(u for n, u in take) for take in itertools.product(*options)
                       if math.prod(n for n, u in take) <= 12)
        actual = report["experiment"]
        selected = [len(entry["numbers"]) for entry in actual["selection"]]
        self.assertAlmostEqual(sum(dict(o)[n] for n, o in zip(selected, options)), expected)
        self.assertEqual(actual["rows"], math.prod(selected))
        self.assertEqual(actual["rows"] * 100, sum(actual["contributions_ore"]))
        self.assertLessEqual(actual["cost_ore"], 1200)

    def test_cli_and_invalid_setting(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "fixture.json"
            src.write_text(json.dumps(fixture()), encoding="utf-8")
            cmd = [sys.executable, str(Path(__file__).with_name("spik_replay.py")), str(src)]
            self.assertEqual(json.loads(subprocess.check_output(cmd))["status"], "research_only")
            bad = subprocess.run(cmd + ["--min-single-gap", "nan"], capture_output=True)
            self.assertEqual(bad.returncode, 2)
