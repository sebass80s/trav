import unittest
import numpy as np
from camaro_errors import ranks, prior_counts, breakdown, direction
from camaro_individual import features
from test_camaro_capacity import race


class Tests(unittest.TestCase):
    def test_tied_rank(self):
        r = ranks(np.array([.4,.4,.1,.1]))
        np.testing.assert_allclose(r[0], [.5,.5,0,0])
        np.testing.assert_allclose(r[-1], [0,.5,.5,0])
        np.testing.assert_allclose(r.sum(axis=0), [1,2,1,0])

    def test_history(self):
        rows = race(1,1)+race(2,1)+race(2,2,'ADE')
        c = prior_counts(rows[::-1])
        self.assertEqual(c['2026-01-01','X',1], [0,0,0])
        self.assertEqual(c['2026-01-02','X',1], [-1,1,1])

    def test_mixed(self):
        rows = race(1,1,method='volt')
        rows[0]['distance_m'] += 20
        rows[1]['place'] = 1
        g = features(rows)
        s = breakdown(g, [np.array([.3,.5,.2])], prior_counts(rows))
        self.assertEqual(s['back_share/only20']['actual'], .5)
        self.assertAlmostEqual(s['back_share/all']['score'], .3)
        self.assertEqual(s['race/front_pick']['actual'], .5)
        self.assertEqual(s['race/all']['winners_by_rank'], [.5,.5,0.,0.])

    def test_threshold(self):
        self.assertEqual(direction(.5,.5),'up')
        self.assertEqual(direction(-.5,.5),'down')
        self.assertEqual(direction(.49,.5),'flat')
