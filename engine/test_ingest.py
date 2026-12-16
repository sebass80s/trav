import csv,hashlib,json,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from ingest import normalize
from engine import calculate

class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        self.m={'as_of':'2027-01-03','history_scope':'partial','tables':{}}
        self.races=[['r','2027-01-04','2140','auto','false','test']]
        self.entrants=[['r','2','h','1','0','false','test']]
        self.hist=[['r','2','old','2026-12-29','sulky','2140','auto','2','','','','','test']]
    def manifest(self):
        for name,header,rows in [('races','race_id,date,distance,method,staircase,source',self.races),('entrants','race_id,number,horse_id,spot,handicap,scratched,source',self.entrants),('history','race_id,number,history_id,date,discipline,distance,method,finish,gallop,km_seconds,first_prize_sek,comparable_track,source',self.hist)]:
            p=self.root/(name+'.csv')
            with p.open('w',newline='') as f:w=csv.writer(f);w.writerow(header.split(','));w.writerows(rows)
            self.m['tables'][name]={'file':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
        p=self.root/'manifest.json';p.write_text(json.dumps(self.m));return p
    def test_roundtrip(self):
        d=normalize(self.manifest());self.assertEqual(d['races'][0]['entrants'][0]['history'][0]['gallop'],None)
        self.assertEqual(calculate(d)['rows'][0]['evidence']['recent_starts'],1)
    def test_orphan(self):
        self.hist[0][1]='3'
        with self.assertRaises(ValueError):normalize(self.manifest())
    def test_duplicate(self):
        self.hist.append(self.hist[0])
        with self.assertRaises(ValueError):normalize(self.manifest())
    def test_future(self):
        self.hist[0][3]='2027-01-03'
        with self.assertRaises(ValueError):normalize(self.manifest())
    def test_checksum(self):
        p=self.manifest();(self.root/'history.csv').write_text('changed')
        with self.assertRaises(ValueError):normalize(p)
    def test_missing_source(self):
        self.hist[0][-1]=''
        with self.assertRaises(ValueError):normalize(self.manifest())
    def test_bad_flag(self):
        self.hist[0][8]='unknown'
        with self.assertRaises(ValueError):normalize(self.manifest())
if __name__=='__main__':unittest.main()
