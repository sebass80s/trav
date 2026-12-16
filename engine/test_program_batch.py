import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from program_batch import audit


class BatchTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        data = b"%PDF-synthetic test"
        (self.root / "example.pdf").write_bytes(data)
        self.digest = hashlib.sha256(data).hexdigest()
        self.event = dict(id="synthetic", file="example.pdf", sha256=self.digest,
                          source="synthetic fixture", permission_reference="self-created",
                          date="2026-12-19", as_of="2026-12-18",
                          track="Testbana", races=[5])
        self.manifest = self.root / "manifest.json"

    def write(self, *events):
        self.manifest.write_text(json.dumps({"events": events}), encoding="utf-8")

    def test_batch_and_cleanup(self):
        self.write(self.event)
        parsed = dict(pdf_sha256=self.digest, races=[
            dict(track="Testbana", date="2026-12-19", number=5)])
        report = dict(status="audit_only_partial_history", snapshot_written=False,
                      active_entrants=2, history_rows=6, mean_coverage_pct=25)
        with patch("program_batch.parse", return_value=parsed) as parser, \
             patch("program_batch.export", return_value={"races": 1}), \
             patch("program_batch.run", return_value=report):
            result = audit(self.manifest)
            checked = parser.call_args.args[0]
            self.assertFalse(checked.exists())
        self.assertEqual(result["races"], 1)
        self.assertEqual(result["entrants"], 2)
        self.assertEqual(result["mean_coverage_pct"], 25)
        self.assertFalse(result["validated_prediction"])
        self.assertFalse(result["permission_independently_verified"])

    def test_bad_metadata(self):
        for changes in ({"sha256": "wrong"}, {"as_of": "2026-12-19"},
                        {"permission_reference": ""}, {"races": [5, 5]}):
            self.write(dict(self.event, **changes))
            with patch("program_batch.parse") as parser:
                with self.assertRaises(ValueError):
                    audit(self.manifest)
                parser.assert_not_called()

    def test_wrong_event_identity(self):
        self.write(self.event)
        parsed = dict(pdf_sha256=self.digest, races=[
            dict(track="Wrong", date="2026-12-19", number=5)])
        with patch("program_batch.parse", return_value=parsed), \
             patch("program_batch.export") as adapter:
            with self.assertRaisesRegex(ValueError, "identity"):
                audit(self.manifest)
            adapter.assert_not_called()

    def test_duplicate_race(self):
        self.write(self.event, dict(self.event, id="second"))
        parsed = dict(pdf_sha256=self.digest, races=[
            dict(track="Testbana", date="2026-12-19", number=5)])
        report = dict(status="audit_only_partial_history", snapshot_written=False)
        with patch("program_batch.parse", return_value=parsed), \
             patch("program_batch.export", return_value={}), \
             patch("program_batch.run", return_value=report):
            with self.assertRaisesRegex(ValueError, "duplicate race"):
                audit(self.manifest)


if __name__ == "__main__":
    unittest.main()
