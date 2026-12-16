import unittest
from pdf_atg_backtest import compare,match_label
from test_atg_result_adapter import sample

def fixture():
    g=sample()
    r=g["races"][0];r.update(sport="trot",distance=2140,startMethod="auto")
    r["track"]["countryCode"]="SE"
    for s in r["starts"]:
        s.setdefault("horse",{})["name"]="H"+str(s["number"])
    p=dict(races=[dict(number=4,date="2026-12-01",track="Test",discipline="sulky",
        distance=2140,method="auto",entrants=[dict(number=n,name="H"+str(n)+("*" if n==1 else "")) for n in (1,2,3)])])
    score=dict(rows=[dict(race_id="Test:2026-12-01:4",horse_number=n,partial_score=v,coverage_pct=50)
                    for n,v in [(1,80),(2,40),(3,99)]])
    return p,score,g

class Tests(unittest.TestCase):
    def test_scratch_does_not_change_scores(self):
        p,s,g=fixture()
        r=compare(p,s,g,[4],"2026-12-01","Test")
        self.assertEqual(r["actual_starts"],2)
        self.assertEqual(r["top1_credit"],1)
        self.assertFalse(r["eligible_for_calibration"])
    def test_names(self):
        p,s,g=fixture();p["races"][0]["entrants"][0]["name"]="Wrong"
        self.assertEqual(compare(p,s,g,[4],"2026-12-01","Test")["status"],"label_mismatch")
    def test_missing_score(self):
        p,s,g=fixture();s["rows"].pop()
        with self.assertRaises(ValueError):compare(p,s,g,[4],"2026-12-01","Test")

    def test_confirmed_country(self):
        for name in ("Test (US)","Test* (US)"):
            self.assertEqual(match_label(name,{"name":"Test","nationality":"US"}),"country_confirmed")
            self.assertEqual(match_label(name,{"name":"Test","nationality":"FR"}),"nationality_mismatch")
            self.assertEqual(match_label(name,{"name":"Test"}),"nationality_missing_or_unknown")
        self.assertEqual(match_label("Tést (US)",{"name":"Test","nationality":"US"}),"unmatched")
    def test_country_join(self):
        p,s,g=fixture()
        p["races"][0]["entrants"][0]["name"]="H1* (US)"
        g["races"][0]["starts"][0]["horse"]["nationality"]="US"
        self.assertEqual(compare(p,s,g,[4],"2026-12-01","Test")["label_counts"]["country_confirmed"],1)
        g["races"][0]["starts"][0]["horse"]["nationality"]="FR"
        self.assertEqual(compare(p,s,g,[4],"2026-12-01","Test")["status"],"label_mismatch")
