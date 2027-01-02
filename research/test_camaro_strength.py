import unittest
from camaro_strength import field_features, opposition, summary


class StrengthTests(unittest.TestCase):
    def setUp(self):
        self.field=[dict(horse_name_raw=str(i),race_method_inferred='auto',
                         distance_m=2140,km_seconds=72+i,gallop=False) for i in range(4)]
        self.h={(str(i),('auto',2140)):[(5,70+i,71,None)] for i in range(4)}

    def compute(self):
        return field_features(self.field,10,self.h,set())

    def test_self_excluded(self):
        self.assertEqual(opposition([20,72,73,74],0),73)
        self.assertIsNone(opposition([20,72,None,74],0))
        xx,p=self.compute()
        self.assertEqual(p[0][1],(10,72,72,71))
        self.assertEqual(xx[0][7],1)

    def test_no_same_day_or_result(self):
        before,p=self.compute()
        for k,r in p:
            self.h[k].append(r)
        self.field[1].update(km_seconds=87,gallop=True,place=4,odds=2)
        after,p=self.compute()
        self.assertEqual(before,after)
        self.assertIsNone(p[0][1][-1])

    def test_support(self):
        self.field[1]['race_method_inferred']='volt'
        self.assertIsNone(self.compute()[1][0][1][2])
        self.assertEqual(summary([],10,74),[0.]*12)
        h=[(1,70,72,None),(2,72,73,71),(3,74,74,75)]
        v=summary(h,4,72)
        self.assertEqual(v[0],v[3])
        self.assertEqual(v[7:11],[-1,3/7,9,1])

    def test_expiry_and_block(self):
        for day,blocked in [(371,set()),(10,{'1'})]:
            xx,p=field_features(self.field,day,self.h,blocked)
            self.assertIsNone(p[0][1][2])
            self.assertEqual(xx[1],[0.]*12)
