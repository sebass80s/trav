import json,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import test_ingest
from pipeline import run

class Tests(unittest.TestCase):
    def setUp(self):
        self.fixture=test_ingest.Tests('test_roundtrip');self.fixture.setUp();self.addCleanup(self.fixture.doCleanups)
        self.manifest=self.fixture.manifest();self.out=self.fixture.root/'output'
    def test_partial_audit_only(self):
        r=run(self.manifest,self.out);self.assertEqual(r['status'],'audit_only_partial_history');self.assertFalse(self.out.exists());self.assertFalse(r['validated_prediction'])
    def test_explicit_partial_snapshot(self):
        r=run(self.manifest,self.out,True);self.assertTrue(r['snapshot_written']);self.assertEqual(json.loads((self.out/'report.json').read_text())['history_scope'],'partial')
        with self.assertRaises(FileExistsError):run(self.manifest,self.out,True)
    def test_declared_complete_is_not_validated(self):
        m=json.loads(self.manifest.read_text());m['history_scope']='complete_for_declared_window';self.manifest.write_text(json.dumps(m));r=run(self.manifest,self.out)
        self.assertTrue(r['snapshot_written']);self.assertFalse(r['validated_prediction'])
if __name__=='__main__':unittest.main()
