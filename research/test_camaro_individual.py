import unittest
import numpy as np

from camaro_individual import speed, features, monthly_risk, gait_features, PROFILE
from test_camaro_capacity import race


class IndividualTests(unittest.TestCase):
    def test_normalization_and_repeat(self):
        a, b = ('auto', 2140), ('volt', 2140)
        h = [(i, a, t, False, 'D', 'auto') for i, t in enumerate([77, 78, 76, 74, 73, 73.5])]
        h.extend([(6, a, 69, True, 'D', 'auto'), (7, a, 68, None, 'D', 'auto')])
        t, v = speed(h, 8, b, {(a, b): 2})
        self.assertEqual(t, 75.5)
        self.assertAlmostEqual(v[1], 2/6*6/9)
        self.assertEqual(v[2], 2.)
        self.assertIsNone(speed(h, 130, b, {(a, b): 2})[0])

    def test_unknown_and_change(self):
        h = [(1, None, None, None, 'A', 'volt')]
        c = gait_features(race(2, 1)[0], 'auto', h, 2140)
        self.assertEqual(c[:2], [.2, 0.])
        self.assertEqual(c[9:11], [1., 1.])

    def test_same_day_and_future(self):
        rows = race(1, 1)+race(2, 1)+race(3, 1)+race(3, 2, 'DEF')
        before = features(rows)
        changed = [dict(r, gallop=True, km_seconds=None, place=4-r['place'],
                        odds=1, streckprocent=75) if r['date'].endswith('03') else r for r in rows]
        after = features(changed+race(4, 1))
        for a, b in zip(before, after[:4], strict=True):
            for key in ('x', 'context'):
                np.testing.assert_array_equal(a[key], b[key])
        self.assertTrue((before[2]['x'][:, PROFILE[-1]] > 0).all())

    def test_monthly_risk(self):
        rows = race(1, 1)+race(2, 1)+race(3, 1)
        rows[0]['gallop'] = True
        rows[6]['gallop'] = None
        games = features(rows)
        with self.assertRaises(ValueError):
            monthly_risk(games, games[-1:])
        a = monthly_risk(games[:2], games[2:])
        self.assertTrue(np.isnan(a[0, 0]))
        self.assertTrue(np.isfinite(a[:, 1:]).all())
        rows[6]['gallop'] = True
        games = features(rows)
        b = monthly_risk(games[:2], games[2:])
        np.testing.assert_array_equal(a[:, 1:], b[:, 1:])
