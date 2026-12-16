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

    def test_v85_pool(self):
        g=sample();g["type"]="V85"
        for s in g["races"][0]["starts"]:
            s["pools"]["V85"]=s["pools"].pop("V64")
        d=normalize(g,[4],"2026-12-01","Test")
        self.assertEqual(d["pool_type"],"V85")
        self.assertEqual(d["races"][0]["market_audit"]["status"],"full_total_consistent")

    def test_multitrack(self):
        import copy
        g=sample();g["type"]="V86"
        other=copy.deepcopy(g["races"][0]);other["track"]["name"]="Other"
        g["races"].append(other)
        self.assertEqual(len(normalize(g,[4],"2026-12-01","Test")["races"]),1)
        g["races"].append(copy.deepcopy(g["races"][0]))
        with self.assertRaises(ValueError):normalize(g,[4],"2026-12-01","Test")
