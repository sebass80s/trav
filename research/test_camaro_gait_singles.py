import unittest
from camaro_gait_singles import choose, report


class SinglesTests(unittest.TestCase):
    def setUp(self):
        self.x=[(.44,.4,.30),(.43,.2,.17),(.40,.1,.15),(.399,.01,.25)]

    def test_locked_first_and_boundary(self):
        self.assertEqual(choose(self.x),(0,2))
        self.assertEqual(choose(self.x,.01),(0,1))
        self.assertEqual(choose(self.x,.05),(0,3))
        self.assertEqual(choose(self.x,.03,'margin'),(0,1))

    def test_stable_ties(self):
        self.assertEqual(choose([self.x[0]]*7),(0,1))
        self.assertEqual(choose([(.49,.1,.3),(.4,.1,.2),(.42,.1,.2)]),(0,2))

    def test_no_outcome_selection(self):
        card=[(s,(int(i==2),float('nan')),None) for i,s in enumerate(self.x)]
        result=report([('2026-07-01',card)])['rules']['risk3']
        self.assertEqual(result['gain'],1)
        self.assertEqual(result['both'],0)
        self.assertEqual(result['known'],0)
