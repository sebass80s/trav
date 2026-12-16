import unittest
from atg_result_audit import audit

def fixture():
    def starter(n,p):
        return dict(number=n,horse=dict(id=n,trainer=dict(id=10)),driver=dict(id=20+n),
                    result=dict(place=p),pools=dict(V64=dict(betDistribution=5000)))
    return dict(status="results",type="V64",races=[dict(number=4,date="2026-12-01",
        track=dict(name="Test"),status="results",result=dict(scratchings=[3]),
        starts=[starter(1,1),starter(2,0),dict(number=3)])])

class Tests(unittest.TestCase):
    def test_match(self):
        r=audit(fixture(),{4:(3,[3],1)},"2026-12-01","Test")
        self.assertTrue(r["match"])
        self.assertEqual(r["races"][0]["trainer_ids"],2)
        self.assertEqual(r["races"][0]["market_raw_sum"],10000)
        self.assertFalse(r["market_timestamp_verified"])
    def test_mismatch(self):
        self.assertFalse(audit(fixture(),{4:(3,[3],2)},"2026-12-01","Test")["match"])
    def test_reject_unknown(self):
        d=fixture();d["races"][0]["result"]["scratchings"]=[4]
        with self.assertRaises(ValueError):audit(d,{4:(3,[3],1)},"2026-12-01","Test")
