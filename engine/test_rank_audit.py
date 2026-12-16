import unittest
from engine import WEIGHTS,combine
from rank_audit import variants,aggregate

class Tests(unittest.TestCase):
    def test_variants(self):
        f={k:None for k in WEIGHTS};f["form"]=90;f["opposition"]=20
        s={"rows":[dict(race_id="r",horse_number=1,features=f,**combine(f))]}
        v=variants(s);k=("r",1)
        self.assertEqual(v["only_form"][k],90)
        self.assertEqual(v["only_speed"][k],50)
        self.assertEqual(v["without_form"][k],44)
        self.assertEqual(v["without_speed"][k],v["baseline"][k])
        self.assertEqual(v["uniform"][k],50)
    def test_inconsistent(self):
        f={k:None for k in WEIGHTS}
        with self.assertRaises(ValueError):variants({"rows":[dict(race_id="r",horse_number=1,features=f,partial_score=30)]})
    def test_aggregate(self):
        r=[dict(races=2,rank_diagnostics={"x":dict(mean_winner_percentile=.75,top1_credit=1)}),
           dict(races=1,rank_diagnostics={"x":dict(mean_winner_percentile=0,top1_credit=0)})]
        self.assertEqual(aggregate(r)["x"],dict(mean_winner_percentile=.5,top1_credit=1))
