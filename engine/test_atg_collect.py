import unittest
from atg_collect import candidate,candidates,inventory,collect,select_swedish_trot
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
        self.assertEqual(out[0]["actual"],2)
    def test_review_required(self):
        with self.assertRaises(ValueError):collect(None,[{"date":"2026-12-01","pool":"V64"}])

    def test_explicit_game(self):
        day="2026-11-28"
        ids=["V85_"+day+"_1_5","V85_"+day+"_2_5"]
        c={"games":[dict(id=i,status="results") for i in ids]}
        self.assertEqual(candidates(c,"V85",day),ids)
        self.assertEqual(candidate(c,"V85",day,ids[1]),ids[1])
        with self.assertRaises(ValueError):candidate(c,"V85",day,"unknown")
        self.assertEqual(candidates({},"V85",day),[])

    def test_invalid_scratches(self):
        g=sample();g["races"][0]["result"]["scratchings"]=[999]
        with self.assertRaises(ValueError):inventory(g,"2026-12-01")

    def test_source_classification(self):
        import copy
        g=sample()
        r=g["races"][0]
        r["track"]["countryCode"]="SE"
        r["sport"]="trot"
        r["startMethod"]="auto"
        other=copy.deepcopy(r)
        other["number"]=5
        other["sport"]="monté"
        g["races"].append(other)
        self.assertEqual(select_swedish_trot(g,"2026-12-01","Test"),[4])
        r["terms"]=["Monté"]
        with self.assertRaises(ValueError):select_swedish_trot(g,"2026-12-01","Test")
        r["terms"]=[]
        r["track"]["countryCode"]="NO"
        with self.assertRaises(ValueError):select_swedish_trot(g,"2026-12-01","Test")

    def test_unknown_discipline(self):
        g=sample();r=g["races"][0];r["track"]["countryCode"]="SE"
        r["sport"]="unknown";r["startMethod"]="auto"
        with self.assertRaises(ValueError):select_swedish_trot(g,"2026-12-01","Test")
