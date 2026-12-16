import json,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from snapshot import freeze
from test_engine import fixture
from evaluate import load_snapshot

class Tests(unittest.TestCase):
    def test_roundtrip(self):
        with TemporaryDirectory() as d:
            src=Path(d)/'input.json'; dst=Path(d)/'snapshot.csv'
            src.write_text(json.dumps(fixture())); info=freeze(src,dst)
            self.assertEqual(len(load_snapshot(dst,info['sha256'],'race_id')),4)
            self.assertEqual(json.loads(dst.with_suffix('.csv.json').read_text()),info)
            with self.assertRaises(FileExistsError):freeze(src,dst)
    def test_invalid_input(self):
        with TemporaryDirectory() as d:
            src=Path(d)/'input.json';dst=Path(d)/'snapshot.csv';src.write_text('{}')
            with self.assertRaises(KeyError):freeze(src,dst)
            self.assertFalse(dst.exists())
if __name__=='__main__':unittest.main()
