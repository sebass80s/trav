"""Paired lock integration with the original frozen research models."""
from datetime import datetime
import unittest
from pathlib import Path

import camaro_shadow as original
import camaro_capacity_shadow as extra
from test_camaro_capacity import race


def at(hour):
    return datetime.fromisoformat(f"2027-01-02T{hour:02d}:00:00+01:00")


class LockTests(unittest.TestCase):
    def setUp(self):
        self.past = race(1, 1)
        self.results = [dict(r, date="2027-01-02") for r in race(2, 1)]
        fields = ("number", "horse_name_raw", "driver", "trainer", "spot", "distance_m", "scratched")
        entrants = [{k: r[k] for k in fields} for r in self.results]
        self.card = dict(date="2027-01-02", track="X", captured_at=at(10).isoformat(),
                         first_start_at=at(13).isoformat(),
                         races=[dict(race=1, method="auto", entrants=entrants[::-1])])
        def model(name):
            return original.load(Path(__file__).with_name(name))
        self.primary = original.lock(self.past, self.card,
                                     model("camaro_shadow_baseline_frozen.json"),
                                     model("camaro_longitudinal_frozen.json"), now=at(11))
        self.doc = extra.lock(self.past, self.card, self.primary, clock=lambda: at(12))

    def test_paired_selection(self):
        report = extra.compare(self.primary, self.doc, self.results, now=at(14))
        self.assertEqual(report["matched"], 1)
        self.assertIn("logloss", report["converted"])
        excluded = extra.compare(self.primary, self.doc, self.results[:-1], now=at(14))
        self.assertEqual(excluded["matched"], 0)
        self.assertIsNone(excluded["converted"])
        self.assertIsNone(excluded["all_extended"])

    def test_changed_history_card_and_tamper(self):
        with self.assertRaises(ValueError):
            extra.lock([], self.card, self.primary, clock=lambda: at(12))
        with self.assertRaises(ValueError):
            extra.lock(self.past, dict(self.card, track="Y"), self.primary, clock=lambda: at(12))
        self.doc["races"][0]["rank"][0]["score"] = .9
        with self.assertRaises(ValueError):
            extra.compare(self.primary, self.doc, self.results, now=at(14))

    def test_time_guards(self):
        for hours in [(10,), (13,), (12, 13)]:
            times = iter(map(at, hours))
            with self.assertRaises(ValueError):
                extra.lock(self.past, self.card, self.primary, clock=lambda: next(times))
        with self.assertRaises(ValueError):
            extra.compare(self.primary, self.doc, self.results, now=at(12))


if __name__ == "__main__":
    unittest.main()
