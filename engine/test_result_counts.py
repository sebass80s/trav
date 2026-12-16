import unittest
from datetime import date,timedelta
from result_counts import build,attach,SCOPE
from test_engine import fixture
from engine import calculate

CUTOFF="2027-01-03"
def data():
    d=date.fromisoformat(CUTOFF)
    races=[]
    for i in range(60):
        day=(d-timedelta(days=(i%25)+1)).isoformat()
        races.append(dict(id=str(i),date=day,discipline="sulky",method="auto",
                          distance=2140,staircase=False,declared_actual_starters=4,
                          entries=[dict(number=j,actual_spot=j,handicap=0,
                                        horse_id="horse"+str(j),driver_id="driver"+str(j),
                                        trainer_id="trainer"+str(j),winner=j==i%4+1)
                                   for j in range(1,5)]))
    return dict(scope=SCOPE,complete=True,source="synthetic",races=races,
                through=(d-timedelta(days=1)).isoformat(),
                covered_dates=[(d-timedelta(days=i)).isoformat() for i in range(1,366)],
                **{"from":(d-timedelta(days=365)).isoformat()})

class Tests(unittest.TestCase):
    def test_denominators(self):
        r=build(data(),CUTOFF)
        for key in r["rows"]:
            self.assertEqual(len(r["rows"][key]),4)
            self.assertEqual(sum(x["starts"] for x in r["rows"][key]),240)
            self.assertEqual(sum(x["wins"] for x in r["rows"][key]),60)
        self.assertFalse(r["source_completeness_independently_verified"])

    def test_window(self):
        d=data();d["races"][0]["date"]="2026-03-01"
        r=build(d,CUTOFF)
        self.assertEqual(sum(x["starts"] for x in r["rows"]["stable"]),236)
        self.assertEqual(sum(x["starts"] for x in r["rows"]["driver"]),240)

    def test_incomplete(self):
        for change in ({"complete":False},{"covered_dates":[]},{"through":CUTOFF}):
            d=data();d.update(change)
            with self.assertRaises(ValueError):build(d,CUTOFF)
        d=data();d["races"][0]["entries"].pop()
        with self.assertRaisesRegex(ValueError,"incomplete field"):build(d,CUTOFF)

    def test_bad_races(self):
        for change in ({"date":CUTOFF},{"discipline":"monte"},{"id":"1"}):
            d=data();d["races"][0].update(change)
            with self.assertRaises(ValueError):build(d,CUTOFF)
        d=data();d["races"][0]["entries"][1]["winner"]=True
        with self.assertRaisesRegex(ValueError,"winner"):build(d,CUTOFF)

    def test_exact_join_and_engine(self):
        d=fixture(CUTOFF,"auto")
        for i,h in enumerate(d["races"][0]["entrants"],1):
            h.update(driver_id="driver"+str(i),trainer_id="trainer"+str(i),
                     slot_basis="verified_actual_or_projected")
        r=build(data(),CUTOFF)
        a=attach(d,r)
        self.assertEqual(a["races"][0]["entrants"][0]["driver"]["starts"],60)
        self.assertEqual(calculate(a)["mean_coverage_pct"],100)
        d["races"][0]["entrants"][0]["slot_basis"]="declared"
        d["races"][0]["entrants"][0]["driver_id"]="unknown"
        a=attach(d,r)
        h=a["races"][0]["entrants"][0]
        self.assertNotIn("start_reference",h)
        self.assertNotIn("driver",h)
        self.assertEqual(calculate(a)["rows"][0]["coverage_pct"],80)

    def test_cutoff_mismatch(self):
        d=fixture("2027-01-04","auto")
        with self.assertRaises(ValueError):attach(d,build(data(),CUTOFF))

if __name__=="__main__":unittest.main()
