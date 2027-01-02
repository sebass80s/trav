import unittest
import numpy as np
from camaro_blend2y import blends,pick,contrast


class BlendTests(unittest.TestCase):
    def test_weight_direction(self):
        a=blends(dict(base=np.array([.8,.2]),cat=np.array([.4,.6])))
        np.testing.assert_allclose(a['cat25'],[.7,.3])
        np.testing.assert_allclose(a['cat75'],[.5,.5])
        for p in a.values():
            self.assertAlmostEqual(p.sum(),1)

    def test_priority_and_limit(self):
        def field(p,agree):
            return dict(base=np.array([p,1-p]),cat=np.array([.7,.3] if agree else [.3,.7]))
        fields=[field(.7,False),field(.67,True),field(.669,True)]
        self.assertEqual(pick(fields,'agreement'),[(1,0),(0,0)])
        self.assertEqual(pick(fields,'base'),[(0,0),(1,0)])

    def test_overlap_only(self):
        a=np.array([[[[10,3,3],[20,7,7]],[[4,4,2],[0,0,0]]]])
        np.testing.assert_allclose(contrast(a),[[.05,0]])

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            blends(dict(base=np.array([.5,.6]),cat=np.array([.5,.5])))
