import unittest
from camaro_speed_import import build_day
from camaro_speed import normalize_observations, day

def fixture():
    p=dict(races=[dict(number=5,track="Solvalla",date="2026-11-01",discipline="sulky",method="auto",
        entrants=[dict(number=i,name=h,distance=2140,spot=i) for i,h in [(1,"Horse A"),(2,"Horse B")]])])
    r=dict(track="Solvalla",date="2026-11-01",races=[dict(number=5,actual_starters=2,entries=[
        dict(number=i,horse_label=h,scratched=False,distance=2140,actual_spot=i,place=i,gallop=False,km_seconds=72+i)
        for i,h in [(1,"Horse A"),(2,"Horse B")]])])
    s=dict(races=[5],date="2026-11-01",track="Solvalla",available_on="2026-11-02",availability_source="fixture",
        identity_source="fixture",conditions={"5":{"code":"normal","source":"fixture"}},
        identities={"5:1":{"id":"a","label":"Horse A","verified":True},"5:2":{"id":"b","label":"Horse B","verified":True}},
        program={"sha256":"p"},results={"sha256":"r"})
    return p,r,s

class Tests(unittest.TestCase):
    def test_build(self):
        rows=build_day(*fixture());self.assertEqual(len(rows),2)
        self.assertEqual(len(normalize_observations(rows,day("2026-12-01"))[0]),2)
    def test_missing_condition_is_not_normal(self):
        p,r,s=fixture();s["conditions"]={}
        rows=build_day(p,r,s);self.assertEqual(len(normalize_observations(rows,day("2026-12-01"))[0]),0)
    def test_missing_identity(self):
        p,r,s=fixture();del s["identities"]["5:1"]
        with self.assertRaisesRegex(ValueError,"identity"):build_day(p,r,s)
    def test_mismatch(self):
        p,r,s=fixture();r["races"][0]["entries"][0]["horse_label"]="Wrong"
        with self.assertRaisesRegex(ValueError,"field mismatch"):build_day(p,r,s)
    def test_label_mismatch(self):
        p,r,s=fixture();s["identities"]["5:1"]["label"]="Wrong"
        with self.assertRaisesRegex(ValueError,"identity label"):build_day(p,r,s)
