import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

from historical_sources import digest
from import_day import ingest_day
from program_discovery import build, from_title, query, CATALOG
from program_index import CDN, Index, read_index
from program_targets import targets
from test_historical_pipeline import make_card


class Tests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.index = self.root / "index.csv"
        self.hit = dict(title="Test lördag den 2 mars 2024.", url=CDN + "8.pdf#page=5")
        self.raw = make_card(date(2024, 3, 2), "Test", [4])

    def test_title_and_query(self):
        row = from_title(**self.hit)
        self.assertEqual(row["date"], "2024-03-02")
        self.assertEqual(row["url"], CDN + "8.pdf")
        self.assertIn("Åby torsdag den 29 februari 2024", query("2024-02-29", "Åby"))
        with self.assertRaises(ValueError):
            from_title("Test måndag den 2 mars 2024", self.hit["url"])

    def test_duplicate_and_invalid_hits(self):
        other = dict(self.hit, url=CDN+"8.pdf#page=2")
        wrong = dict(self.hit, url="https://invalid.example/8.pdf")
        report = build([self.hit, wrong, other], self.index)
        self.assertEqual(report, dict(days=1, duplicates=1, rejected_positions=[2]))
        self.assertEqual(read_index(self.index).lookup("2024-03-02", "Test")["file_id"], "8")

    def test_ambiguous_day(self):
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            build([self.hit, dict(self.hit, url=CDN+"9.pdf")], self.index)
        self.assertFalse(self.index.exists())

    def ingest(self):
        return ingest_day("2024-03-02", "Test", self.root / "day", "self-made",
                          index=self.index, download=True, races=[4])

    def test_fetch_once_and_resume(self):
        build([self.hit], self.index)
        with patch("import_day.fetch", return_value=self.raw) as fetch:
            self.assertEqual(self.ingest()["program_races"], 1)
            self.index.write_text("updated catalog")
            self.assertEqual(self.ingest()["resumed_events"], 1)
            fetch.assert_called_once_with(CDN+"8.pdf")

    def test_unmatched_pdf_not_cached(self):
        build([self.hit], self.index)
        with patch("import_day.fetch", return_value=make_card(date(2024, 3, 2), "Other", [4])):
            with self.assertRaisesRegex(ValueError, "wrong PDF"):
                self.ingest()
        self.assertFalse((self.root / "day/8.pdf").exists())

    def test_denial_no_retry(self):
        import urllib.error
        build([self.hit], self.index)
        with patch("import_day.urllib.request.build_opener") as opener:
            request = opener.return_value.open
            request.side_effect = urllib.error.HTTPError(CDN+"8.pdf", 403, "Denied", {}, None)
            with self.assertRaises(urllib.error.HTTPError):
                self.ingest()
            self.assertEqual(request.call_count, 1)
        self.assertFalse((self.root / "day/8.pdf").exists())

    def test_bad_hash(self):
        self.index.write_text("date,track,url,sha256\n2024-03-02,Test," + CDN+"8.pdf,"+"a"*64+"\n")
        with patch("import_day.fetch", return_value=self.raw):
            with self.assertRaisesRegex(ValueError, "index hash mismatch"):
                self.ingest()

    def test_unknown_day_no_request(self):
        build([dict(self.hit, title="Test söndag den 3 mars 2024")], self.index)
        with patch("import_day.fetch") as fetch, self.assertRaisesRegex(ValueError, "absent"):
            self.ingest()
        fetch.assert_not_called()

    def test_prior_days_deduplicated(self):
        index = Index([dict(track="Eskilstuna", date="2024-03-01", url=CDN+"7.pdf")])
        history = [dict(date=d, race_id=f"{code}:{d}:4", discipline="sulky")
                   for d, code in [("2024-03-01", "E"), ("2023-01-01", "E"),
                                   ("2024-03-02", "E"), ("2024-03-01", "Unknown")]]
        race = dict(id="r", date="2024-03-02", entrants=[dict(number=1, history=history)])
        card = dict(link=dict(file_id="8"), source=dict(sha256=digest(self.raw)),
                    model_input=dict(races=[race]))
        rows, summary = targets([card, card], index)
        self.assertEqual(summary["referenced_races"], 1)
        self.assertEqual(summary["form_lines"], 1)
        self.assertEqual(rows[0]["candidate_id"], "7")

    def test_real_catalog(self):
        index = read_index(CATALOG)
        self.assertEqual(index.lookup("2026-10-17", "Jägersro")["file_id"], "616727")
        self.assertEqual(index.lookup("2026-12-01", "Eskilstuna")["file_id"], "616824")
