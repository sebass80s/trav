import unittest
from itertools import product
from math import prod
import numpy as np
from camaro_v75 import construct, grade, rank, simulate, PRICE


class Tests(unittest.TestCase):
    def test_exact_vs_enumeration(self):
        p = [np.array([.5,.3,.2])]*7
        fixed = [1,3]
        widths = construct(p,fixed,100)
        self.assertEqual([i for i,k in enumerate(widths) if k==1],fixed)
        def utility(w):
            return prod(sum(a[:k]) for a,k in zip(p,w))
        best = max(utility(w) for w in product(*[[1] if i in fixed else [2,3] for i in range(7)])
                   if prod(w)*PRICE<=10000)
        self.assertAlmostEqual(utility(widths),best)
        with self.assertRaises(ValueError):
            construct(p,fixed,19)

    def test_prize_rows(self):
        w = [1,1,2,2,2,2,2]
        self.assertEqual(grade(w,[1]*7,[0,1],100)['prize_rows'],[10,5,1])
        self.assertEqual(grade(w,[2]+[1]*6,[0,1],100)['prize_rows'],[5,1,0])
        self.assertEqual(grade(w,[2]+[1]*6,[0,1],100)['cause'],'single')
        self.assertEqual(grade(w,[3]*7,[0,1],100)['cause'],'rank_limit')

    def test_no_outcome_effect_on_cost(self):
        p = [np.array([.6,.3,.1])]*7
        a,b = [simulate(p,[np.eye(3)[i]]*7) for i in (0,2)]
        for kind in a['systems']:
            for key, x in a['systems'][kind].items():
                self.assertEqual(x['rows'],b['systems'][kind][key]['rows'])
                self.assertLessEqual(x['cost_ore'],int(key)*100)
        with self.assertRaises(ValueError):
            rank([np.array([.5,.5])]*7)
