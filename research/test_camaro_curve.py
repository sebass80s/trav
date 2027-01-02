import unittest
from camaro_curve import curve, weak


class CurveTests(unittest.TestCase):
    def setUp(self):
        self.h=[(day,'auto',78-day/60,day/60,False) for day in (0,30,60,90)]

    def test_slope_and_hidden(self):
        a=curve(self.h,100)
        self.assertAlmostEqual(a[1]/a[0],.5)
        self.assertAlmostEqual(a[3]/a[0],.5)
        self.assertEqual(a[6],1.)
        self.assertEqual(curve(self.h+[(95,'auto',None,None,True)],100)[6],0.)

    def test_time_boundaries(self):
        self.assertEqual(curve(self.h,90),[0.]*8)
        self.assertEqual(curve(self.h,181),[0.]*8)
        self.assertEqual(curve(self.h+[(100,'auto',80,0,True)],100),curve(self.h,100))

    def test_methods_and_reversed(self):
        h=[(d,i%2+1,t,r,w) for i,(d,k,t,r,w) in enumerate(self.h)]
        self.assertEqual(curve(h,100),[0.]*8)
        a=curve([(d,k,150-t,None,w) for d,k,t,r,w in self.h],100)
        self.assertLess(a[1],0)
        self.assertEqual(a[2],0)
        self.assertEqual(a[6],0)

    def test_short_gaps(self):
        self.assertEqual(curve([(i,'auto',75,0,False) for i in range(6)],7),[0.]*8)

    def test_control(self):
        self.assertTrue(weak(self.h,100))
        self.assertFalse(weak(self.h[:2],100))
        self.assertFalse(weak(self.h+[(95,None,None,None,True)],100))
