import copy
import math
import unittest
from premiere import construct

def fixture():
    return dict(kind="experimental_rank_input",pool="V85",budget_sek="100.00",row_price_sek="0.50",
        captured_at="2026-12-19T13:00:00+01:00",first_start_at="2026-12-19T14:00:00+01:00",
        field_source="synthetic",price_source="synthetic",score_source="synthetic",model_version="test",
        active_field_confirmed=True,legs=[dict(leg=i,race_id=str(i),entries=[
            dict(number=n,score=100-10*n,coverage=50) for n in range(1,5)]) for i in range(1,9)])

class Tests(unittest.TestCase):
    def test_budget(self):
        r=construct(fixture())
        self.assertEqual(r["rows"],math.prod(len(x["numbers"]) for x in r["selection"]))
        self.assertEqual(r["cost_ore"],50*r["rows"])
        self.assertLessEqual(r["cost_ore"],10000)
        self.assertIsNone(r["win_probability"])
        self.assertFalse(r["validated_for_play"])
    def test_invalid_budget(self):
        d=fixture();d["budget_sek"]="100.01"
        with self.assertRaises(ValueError):construct(d)
    def test_late_capture(self):
        d=fixture();d["captured_at"]=d["first_start_at"]
        with self.assertRaises(ValueError):construct(d)
    def test_missing_field_confirmation(self):
        d=fixture();d["active_field_confirmed"]=False
        with self.assertRaises(ValueError):construct(d)
    def test_no_features(self):
        d=fixture()
        for e in d["legs"][0]["entries"]:e["coverage"]=0
        with self.assertRaises(ValueError):construct(d)
    def test_ties(self):
        d=fixture();d["budget_sek"]="0.50"
        for e in d["legs"][0]["entries"]:e["score"]=50
        r=construct(d)
        self.assertEqual(r["rows"],1)
        self.assertEqual(r["selection"][0]["numbers"],[1])
        self.assertTrue(r["selection"][0]["boundary_tie"])
    def test_duplicate_leg(self):
        d=fixture();d["legs"][1]["race_id"]=d["legs"][0]["race_id"]
        with self.assertRaises(ValueError):construct(d)
