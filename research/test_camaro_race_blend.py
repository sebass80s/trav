import unittest
import numpy as np
from scipy.optimize import check_grad
from camaro_race_blend import tags,learn,objective,predictions,TERMS


class GateTests(unittest.TestCase):
    def test_thresholds(self):
        self.assertEqual(tags('volt',1900,9,False,.25),
                         ('volt','mid','medium','no_handicap','middle','level_volt'))
        self.assertEqual(tags('volt',2400,12,True,.40),
                         ('volt','long','large','handicap','clear','other'))
        with self.assertRaises(ValueError):
            tags('auto',1640,8,True,.2)

    def test_time_guard(self):
        with self.assertRaises(ValueError):
            learn([(('2026-01-01','T',1),)],1)

    def test_gradient(self):
        args=(np.array([[1.,0.],[1.,1.]]),np.array([.5,.4]),np.array([.1,.7]),np.array([1.,.5]))
        self.assertLess(check_grad(lambda b:objective(b,*args)[0],lambda b:objective(b,*args)[1],
                                   np.array([-.2,.4])),1e-6)

    def test_neutral(self):
        a,b=np.array([.8,.2]),np.array([.2,.8])
        w,p=predictions(('auto',),a,b,np.zeros(len(TERMS)),.3)
        self.assertEqual(w,.5)
        np.testing.assert_allclose(p['adaptive'],p['half'])
        for v in p.values():
            self.assertAlmostEqual(v.sum(),1)
