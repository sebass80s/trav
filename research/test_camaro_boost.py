import unittest
import numpy as np
from camaro_boost import design, expand, normalize, fold


class BoostTests(unittest.TestCase):
    def test_dead_heat(self):
        x,y,w=expand(np.arange(3)[:,None],np.array([.5,0,.5]))
        np.testing.assert_allclose(np.bincount(x[:,0],weights=w),1)
        np.testing.assert_allclose(np.bincount(x[:,0],weights=y*w),[.5,0,.5])

    def test_no_outcome_features(self):
        g=dict(x=np.arange(198).reshape(3,66),y=np.eye(3)[0])
        x=design(g)
        g.update(y=np.eye(3)[1],status=[1,0,1],odds=[2,3,4])
        np.testing.assert_array_equal(x,design(g))
        np.testing.assert_allclose(x[:,:-1].mean(0),0)
        np.testing.assert_allclose(x[:,-1],np.log(3))

    def test_normalize(self):
        np.testing.assert_allclose(normalize([.1,.3]),[.25,.75])
        for bad in ([0,0],[1,np.nan],[-1,1],[1.2,.1]):
            with self.assertRaises(ValueError):
                normalize(bad)

    def test_time_overlap(self):
        train=[dict(month=m,date=f'2026-{m:02}-01') for m in range(1,7)]
        with self.assertRaises(ValueError):
            list(fold(train,train[-1:]))
