import unittest
from atg_collect import candidate,inventory,collect
from test_atg_result_adapter import sample

class Tests(unittest.TestCase):
    def test_candidate(self):
        item={"id":"V85_2026-11-14_1_5","status":"results"}
        self.assertEqual(candidate({"games":[item,item]},"V85","2026-11-14"),item["id"])
        with self.assertRaises(ValueError):candidate({"games":[item,dict(item,id="V85_2026-11-14_2_5")]},"V85","2026-11-14")
    def test_inventory(self):
        g=sample();r=g["races"][0];r["terms"]=["Monté"];r["sport"]="test"
        out=inventory(g,"2026-12-01")
        self.assertTrue(out[0]["monté_text"])
        self.assertEqual(out[0]["starts"],3)
    def test_review_required(self):
        with self.assertRaises(ValueError):collect(None,[{"date":"2026-12-01","pool":"V64"}])
