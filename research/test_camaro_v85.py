import unittest
from itertools import product
from math import prod
import numpy as np
from camaro_v85 import simulate, construct, rank, PRICE, features, opponents
from test_camaro_capacity import race


class Tests(unittest.TestCase):
    def test_dead_heat(self):
        p = [np.array([.6,.3,.1])]*8
        y = [np.array([1.,0.,0.])]*6 + [np.array([.5,0.,.5])]*2
        a = simulate(p, y)
        self.assertEqual(a['top1'],8)
        self.assertEqual(a['systems']['mass']['100']['hits'],8)
        self.assertEqual(a['min_rows'],1)

    def test_budget(self):
        p = [np.array([.55,.3,.15])]*8
        s = construct(p,[0,3],100)
        self.assertEqual([i for i,k in enumerate(s) if k==1],[0,3])
        def objective(w):
            return prod(sum(a[:k]) for a,k in zip(p,w))
        best = max(objective(w) for w in product(*[[1] if i in (0,3) else [2,3] for i in range(8)])
                   if prod(w)*PRICE<=10000)
        self.assertAlmostEqual(objective(s),best)
        with self.assertRaises(ValueError):
            rank(p[:7])

    def test_no_outcome_leak(self):
        rows = race(1,1)+race(2,1)+race(2,2,'DEF')
        before = features(rows)
        opponents(before,rows)
        changed = [dict(r,place=4-r['place'],odds=1,streckprocent=75)
                   if r['date'].endswith('02') else r for r in rows] + race(3,1)
        after = features(changed)
        opponents(after,changed)
        for a,b in zip(before,after[:3],strict=True):
            np.testing.assert_array_equal(a['x'], b['x'])
        self.assertTrue((before[1]['x'][:,-1]>0).all())
