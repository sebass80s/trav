import unittest
from atg_result_adapter import normalize,market_audit
from test_atg_result_audit import fixture

def sample():
    g=fixture()
    g["id"]="V64_test"
    r=g["races"][0];r["id"]="race_test"
    r["starts"][0]["horse"]["statistics"]={"future":42}
    r["starts"][0]["result"]["startNumber"]=1
    r["starts"][2]["pools"]={"V64":{"betDistribution":1000}}
    r["starts"][0]["pools"]["V64"]["betDistribution"]=4000
    return g

class Tests(unittest.TestCase):
    def test_isolation(self):
        d=normalize(sample(),[4],"2026-12-01","Test")
        r=d["races"][0]
        self.assertEqual(r["actual_starters"],2)
        self.assertEqual(r["entries"][0]["horse_id"],"atg:1")
        self.assertNotIn("statistics",str(r["entries"]))
        self.assertEqual(r["market_audit"]["status"],"full_total_consistent")
        self.assertFalse(r["market_audit"]["eligible_for_aligned_market"])
        self.assertFalse(d["actual_slots_verified"])
    def test_market_deficit(self):
        g=sample();s=g["races"][0]["starts"];s[2]["pools"]={}
        self.assertEqual(market_audit(s,{3},"V64")["status"],"unexplained_or_missing")
    def test_active_total(self):
        s=fixture()["races"][0]["starts"]
        self.assertEqual(market_audit(s,{3},"V64")["status"],"active_total_consistent")
    def test_mismatch(self):
        g=sample();g["races"][0]["starts"][0]["result"]["startNumber"]=2
        with self.assertRaises(ValueError):normalize(g,[4],"2026-12-01","Test")
