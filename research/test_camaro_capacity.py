"""Synthetic tests. No private inputs required."""
import unittest
import numpy as np

from camaro_capacity import BASE, Bridges, band, capacity, prep_capacity
from camaro_capacity_replay import eligible, measure, reference
from camaro_longitudinal_research import prep_extended


def race(day, rid, names="ABC", method="auto"):
    return [dict(date=f"2026-01-{day:02d}", race=rid, number=i, track="X",
                 horse_name_raw=name, spot=i, distance_m=2140, driver="D", trainer=None,
                 scratched=False, place=i, gallop=False, km_seconds=73.+i,
                 race_method_inferred=method) for i, name in enumerate(names, 1)]


class CapacityTests(unittest.TestCase):
    def test_feature_parity(self):
        rows = race(1, 1) + race(2, 1)
        original, _ = prep_extended(rows)
        games, _ = prep_capacity(rows[::-1])
        for a, b in zip(original, games, strict=True):
            np.testing.assert_array_equal(a["x"], b["x"][:, :BASE])
        self.assertEqual(len(reference()), BASE)

    def test_same_day_future_and_market_invariance(self):
        rows = race(1, 1) + race(2, 1) + race(2, 2, "DEF")
        before, _ = prep_capacity(rows)
        changed = [dict(r, odds=i, streckprocent=100-i) for i, r in enumerate(rows)]
        for r in changed[3:]:
            r.update(place=4-r["place"], km_seconds=93., gallop=True)
        after, _ = prep_capacity(changed + race(3, 1) + race(3, 2, "AGH"))
        for a, b in zip(before, after[:3], strict=True):
            np.testing.assert_array_equal(a["x"], b["x"])
        self.assertFalse(np.array_equal(before[1]["y"], after[1]["y"]))

    def test_bridge_support_direction_and_repeated_votes(self):
        b = Bridges()
        a, v = band("auto", 1640), band("volt", 2140)
        for i in range(19):
            b.add(i, a, 70.+i)
            b.add(i, v, 72.+i)
        for _ in range(30):
            b.add(1, a, 70.)
        self.assertEqual(b.offsets(), {})
        b.add(19, a, 72.)
        b.add(19, v, 74.)
        self.assertEqual(b.offsets(), {(a, v): 2., (v, a): -2.})
        f, counts = capacity([(1, a, 72., None, 0.)], 2, v, b.offsets())
        self.assertEqual(counts, [0, 1, 0])
        self.assertEqual(f[3], 74.)
        b.remove(1)
        self.assertFalse(b.offsets())

    def test_exclusions(self):
        rows = race(1, 1)
        rows[0]["gallop"] = True
        rows[1]["km_seconds"] = None
        games, n = prep_capacity(rows + race(2, 1) + race(2, 2, "CDE"))
        self.assertEqual(n, 1)
        self.assertFalse(games[1]["support"].any())
        self.assertIsNone(band(None, 1640))
        self.assertIsNone(band("auto", 1880))
        a = band("auto", 1640)
        _, counts = capacity([(d, a, 73., 0., 0.) for d in (1, 2, 122, 123)], 122, a, {})
        self.assertEqual(counts, [1, 1, 1])

    def test_ties_and_dead_heat(self):
        result = measure(np.array([.4, .4, .2]), np.array([.5, 0., .5]))
        np.testing.assert_allclose([result[i] for i in (0, 1, 4, 5)],
                                   [.25, 1., 2.25, .375+1/6])

    def test_two_month_gate(self):
        def scores(x):
            return {"extended": dict(top1=.3, top3=.6, logloss=2.),
                    "test": dict(top1=x, top3=.6, logloss=1.99)}
        up, down = dict(metrics=scores(.35)), dict(metrics=scores(.29))
        self.assertEqual(eligible(scores(.31), [up, down, down]), [])
        self.assertEqual(eligible(scores(.31), [up, up, down]), ["test"])


if __name__ == "__main__":
    unittest.main()
