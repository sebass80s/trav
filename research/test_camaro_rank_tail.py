import unittest
import numpy as np
from camaro_rank_tail import tags, contrast, report, LABELS


class RankTailTests(unittest.TestCase):
    def setUp(self):
        self.g=dict(date='2026-07-01',method='auto',x=np.zeros((11,66)),
                    support=np.zeros((11,3)),context=np.zeros((11,35)),
                    status=np.zeros(11),y=np.eye(11)[4])
        self.p=np.arange(11,0,-1)/66

    def test_tied_boundary(self):
        self.p[3:5]=self.p[3:5].mean()
        r=report([(self.g,self.p)])
        np.testing.assert_allclose(np.array(r['bands'])[:,0],[0,.5,.5,0])
        np.testing.assert_allclose(np.sum(r['bands'],axis=0),[1,1])
        np.testing.assert_allclose(np.sum(r['people'],axis=0),np.sum(r['ranks'],axis=0))

    def test_no_outcome_features(self):
        self.g['x'][:,47]=np.arange(11)
        a=tags(self.g,self.p)
        self.g.update(y=np.eye(11)[2],status=np.ones(11))
        np.testing.assert_array_equal(tags(self.g,self.p),a)
        self.assertEqual(list(np.flatnonzero(a[:,LABELS.index('driver_top3')])),[8,9,10])

    def test_same_rank_only(self):
        v=np.array([[[[[100,10,5],[20,3,2]]],[[[100,1,1],[0,0,0]]]]])
        raw,net=contrast(v)
        np.testing.assert_allclose(raw,.05)
        np.testing.assert_allclose(net,0,atol=1e-12)
