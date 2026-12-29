import unittest
from itertools import product
from math import prod
import numpy as np
from camaro_singles import choose, plans, v75, v85, evaluate, allocation


class Tests(unittest.TestCase):
    def test_dynamic(self):
        for x,n in [(.39,0),(.40,3)]:
            p = [np.array([x,.35,.65-x]) for _ in range(7)]
            self.assertEqual(len(choose(p,list(range(7)),'dynamic')[0]),n)
            self.assertEqual('dynamic' in plans(v75,p)[2],n>0)

    def test_allocations(self):
        p = [np.array([.56,.31,.13])]*8
        w = allocation(p,[3],5,200)
        self.assertEqual(w[3],1)
        self.assertEqual(w[5],2)
        def utility(w):
            return prod(sum(a[:k]) for a,k in zip(p,w))
        best = max(utility(w) for w in product(*[[1] if i==3 else [2] if i==5 else [2,3]
                                                 for i in range(8)]) if prod(w)<=200)
        self.assertAlmostEqual(utility(w),best)

    def test_fixed_and_dead_heat(self):
        p = [np.array([.56,.31,.13])]*8
        a = evaluate(v85,p,[np.array([1.,0.,0.]),np.array([0.,.5,.5])]+[np.array([1.,0.,0.])]*6)
        self.assertEqual(a['two']['100']['hits'],7)
        self.assertEqual(a['lock']['100']['hits'],8)
        self.assertEqual(a['three']['100']['singles'],3)
        for rule in a.values():
            for b,s in rule.items():
                self.assertLessEqual(s['rows']*50,100*int(b))
