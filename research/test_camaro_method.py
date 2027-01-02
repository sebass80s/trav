import unittest
import numpy as np
from camaro_method import combine,join


class MethodTests(unittest.TestCase):
    def setUp(self):
        self.p=dict(base=np.array([.6,.4]),cat=np.array([.3,.7]))
        self.s=dict(base=np.array([.55,.45]),cat=np.array([.2,.8]))

    def test_routing(self):
        for method,k in [('auto','base'),('volt','cat')]:
            a=combine(method,self.p,self.s)
            np.testing.assert_array_equal(a['switch'],self.p[k])
            np.testing.assert_array_equal(a['local_switch'],self.s[k])

    def test_missing(self):
        a=combine(None,self.p)
        for k in ('switch','local_base','local_cat','local_switch'):
            np.testing.assert_array_equal(a[k],self.p['base'])
        with self.assertRaises(ValueError):
            combine('volt',self.p)

    def test_alignment(self):
        g=dict(date='2026-07-01',track='T',race=1,method='auto',y=np.array([1.,0.]))
        common={7:[(g,self.p)]}
        key=('2026-07-01','T',1)
        with self.assertRaises(ValueError):
            join(common,{key:('volt',g['y'],self.s)})
        with self.assertRaises(AssertionError):
            join(common,{key:('auto',1-g['y'],self.s)})
