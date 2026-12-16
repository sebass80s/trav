import unittest
from evaluate import audit,evaluate,metrics,load_snapshot
from tempfile import TemporaryDirectory
from pathlib import Path
import hashlib

class Tests(unittest.TestCase):
    def setUp(self):
        self.a={('r',1):(80,60),('r',2):(80,80),('r',3):(50,0)}
        self.b={('r',1):(70,60),('r',2):(90,50),('r',3):(50,80)}
        self.m={('r',1):20,('r',2):30,('r',3):50}
    def test_audit(self):
        self.assertEqual(audit({'a':self.a,'b':self.b})['common_60'],1)
    def test_ties(self):
        r=evaluate({'a':self.a,'b':self.b},self.m,{'r':1})
        self.assertEqual(r['all_active']['a']['sum_top1_credit'],.5)
        self.assertEqual(r['all_active']['a']['mean_winner_percentile'],.75)
        self.assertEqual(r['common_60']['a']['races_evaluable'],0)
    def test_scratch(self):
        r=evaluate({'a':self.a},self.m,{'r':1},{('r',2)})
        self.assertEqual(r['all_active']['a']['sum_top1_credit'],1)
    def test_field_mismatch(self):
        with self.assertRaises(ValueError):audit({'a':self.a,'b':{}})
    def test_invalid_outcome(self):
        with self.assertRaises(ValueError):evaluate({'a':self.a},self.m,{'r':4})
        with self.assertRaises(ValueError):evaluate({'a':self.a},self.m,{'r':1},{('r',1)})
    def test_checksum(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'data.csv';p.write_text('race,horse_number,partial_score,coverage_pct,missing_lower,missing_upper\nr,1,50,0,0,100\n')
            self.assertEqual(load_snapshot(p,hashlib.sha256(p.read_bytes()).hexdigest()),{('r',1):(50,0)})
            with self.assertRaises(ValueError):load_snapshot(p,'wrong')
if __name__=='__main__':unittest.main()
