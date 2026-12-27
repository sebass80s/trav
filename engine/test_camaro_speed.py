import unittest
from copy import deepcopy
from camaro_speed import audit

def obs(h,r,d,t,**kw):
    return dict(horse_id=h,race_id=r,date=d,available_on=d,track="S",distance=2140,method="auto",condition="normal",
        condition_source="synthetic",identity_verified=True,source="synthetic",availability_source="synthetic",
        discipline="sulky",gallop=False,scratched=False,disqualified=False,km_seconds=t,**{}) | kw

def sample():
    rows=[]
    for i in range(25):
        rows.append(obs("peer-"+str(i),"ref-"+str(i//5),"2026-11-01",72+i/10))
    for h,t in (("fast",70),("mid",73),("slow",76)):
        for i in range(2):rows.append(obs(h,h+str(i),"2026-12-0"+str(i+1),t))
    return dict(kind="camaro-speed-v1",cutoff="2026-12-20",observations=rows,
        targets=[dict(race_id="future",date="2026-12-21",method="auto",entrants=[
            dict(horse_id=h,number=i+1,distance=2140,identity_verified=True,scratched=False)
            for i,h in enumerate(("fast","mid","slow"))])])

def entries(v):return v["fields"][0]["entrants"]

class SpeedTests(unittest.TestCase):
    def test_correct_order(self):
        v=audit(sample());self.assertEqual([x["experimental_speed"] for x in entries(v)],[100,50,0])
        self.assertEqual(v["coverage_pct"],100);self.assertFalse(v["production_enabled"])
    def test_unavailable_or_future_cannot_change(self):
        d=sample();before=entries(audit(d))
        d["observations"] += [obs("future-horse","new","2026-12-21",60),
            obs("late","late","2026-12-03",60,available_on="2026-12-20")]
        self.assertEqual(entries(audit(d)),before)
    def test_wrong_groups_and_unknown(self):
        d=sample()
        for r in d["observations"][:25]:r["condition"]="unknown"
        self.assertEqual(audit(d)["scored"],0)
        for k,v in [("track","E"),("distance",2160),("method","volt")]:
            d=sample()
            for r in d["observations"][:25]:r[k]=v
            self.assertEqual(audit(d)["scored"],0)
    def test_needs_distinct_reference_races(self):
        d=sample()
        for r in d["observations"]:r["race_id"]="same-"+r["date"]
        self.assertEqual(audit(d)["scored"],0)
    def test_incomplete_targets(self):
        d=sample();d["observations"].pop()
        v=audit(d);self.assertEqual(v["scored"],0);self.assertIsNone(entries(v)[2]["reference_speed"])
    def test_duplicate_rejected(self):
        d=sample();d["observations"].append(deepcopy(d["observations"][0]))
        with self.assertRaisesRegex(ValueError,"duplicate"):audit(d)
    def test_unverified_id_rejected(self):
        d=sample();d["observations"][0]["identity_verified"]=False
        with self.assertRaisesRegex(ValueError,"verified"):audit(d)
    def test_gallop_excluded(self):
        d=sample();d["observations"][-1]["gallop"]=True
        self.assertEqual(audit(d)["scored"],0)
    def test_own_race_and_horse_excluded(self):
        d=sample()
        for r in d["observations"][:9]:r["race_id"]="fast0";r["date"]="2026-12-01";r["available_on"]="2026-12-01"
        v=audit(d)
        self.assertLess(entries(v)[0]["matched_times"],2)
    def test_equal_time_ties(self):
        d=sample()
        for r in d["observations"]:r["km_seconds"]=73
        self.assertEqual([x["experimental_speed"] for x in entries(audit(d))],[50,50,50])
