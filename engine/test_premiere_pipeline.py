"""Synthetic PDF integration, no actual current game or price."""
import copy
import tempfile
import unittest
from datetime import date,datetime
from pathlib import Path
from test_historical_pipeline import make_card
from premiere_pipeline import prepare,sha

class Tests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        raw=make_card(date(2024,3,2),"Test",range(1,9))
        (self.root/"test.pdf").write_bytes(raw)
        self.now=datetime.fromisoformat("2024-03-02T13:05:00+01:00")
        self.doc=dict(kind="single_track_premiere_manifest",pool="V85",date="2024-03-02",track="Test",
            as_of="2024-03-01",captured_at="2024-03-02T13:00:00+01:00",first_start_at="2024-03-02T14:00:00+01:00",
            budget_sek="100.00",row_price_sek="0.50",field_source="synthetic",price_source="synthetic",
            active_field_confirmed=True,market_source="synthetic",program=dict(file="test.pdf",sha256=sha(raw),
            retrieved_at="2024-03-01T10:00:00+01:00",source="synthetic",permission_reference="self-created"),
            legs=[dict(leg=i,race=i,distance=2140,method="auto",entries=[
                dict(number=n,name=f"H{n}",scratched=(n==3),market_bp=5000 if n<3 else 0)
                for n in range(1,4)]) for i in range(1,9)])
    def run_prepare(self):
        return prepare(self.doc,self.root,self.now)
    def test_roundtrip(self):
        # The generated card has only one historic row per horse; duplicate
        # observations are not invented. Mock only scoring, preserving actual PDF parsing,
        # ingestion, field matching and system search.
        from unittest.mock import patch
        from engine import calculate
        def score(d):
            r=calculate(d)
            for x in r["rows"]:
                x.update(partial_score=80-x["horse_number"],coverage_pct=25)
            return r
        with patch("premiere_pipeline.calculate",side_effect=score):
            result=self.run_prepare()
        self.assertEqual(len(result["score_snapshot"]["rows"]),24)
        self.assertEqual(len(result["market_comparison"]),8)
        self.assertTrue(all(3 not in x["numbers"] for x in result["system"]["selection"]))
        self.assertLessEqual(result["system"]["cost_ore"],10000)
        self.assertFalse(result["market_blended"])
    def test_bad_field(self):
        self.doc["legs"][0]["entries"][0]["name"]="Other"
        with self.assertRaisesRegex(ValueError,"field label mismatch"):self.run_prepare()
    def test_bad_hash(self):
        self.doc["program"]["sha256"]="0"*64
        with self.assertRaisesRegex(ValueError,"checksum"):self.run_prepare()
    def test_late(self):
        self.now=datetime.fromisoformat("2024-03-02T14:00:00+01:00")
        with self.assertRaisesRegex(ValueError,"time order"):self.run_prepare()
    def test_market_invalid(self):
        self.doc["legs"][0]["entries"][0]["market_bp"]=100
        with self.assertRaisesRegex(ValueError,"market shares"):self.run_prepare()
