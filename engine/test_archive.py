import hashlib,json,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from archive import build
from calibrate import experiment

class Tests(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory();self.addCleanup(tmp.cleanup);self.root=Path(tmp.name)
        self.e={'id':'e','version':'v','as_of':'2026-12-16','date':'2026-12-19','snapshot':self.table('snapshot.csv','race,horse_number,partial_score,coverage_pct,missing_lower,missing_upper\nr,1,80,100,80,80\nr,2,20,100,20,20\nr,3,50,0,0,100\n'),'outcomes':self.table('outcomes.csv','race,winner\nr,1\n'),'scratches':self.table('scratches.csv','race,horse_number\nr,3\n')}
    def table(self,name,raw):
        p=self.root/name;p.write_text(raw);return {'file':name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
    def run_build(self,events=None):
        p=self.root/'manifest.json';p.write_text(json.dumps({'version':'v','kind':'synthetic','events':events if events is not None else [self.e]}));return build(p)
    def test_roundtrip(self):
        r=self.run_build();self.assertEqual(len(r['races'][0]['entries']),2);self.assertEqual(experiment(r,'2027-01-01')['status'],'insufficient_history')
    def test_outcome_tampering(self):
        (self.root/'outcomes.csv').write_text('race,winner\nr,2\n')
        with self.assertRaises(ValueError):self.run_build()
    def test_winner_scratched(self):
        self.e['outcomes']=self.table('outcomes.csv','race,winner\nr,3\n')
        with self.assertRaises(ValueError):self.run_build()
    def test_version(self):
        self.e['version']='w'
        with self.assertRaises(ValueError):self.run_build()
    def test_duplicate_event(self):
        with self.assertRaises(ValueError):self.run_build([self.e,self.e])

if __name__=='__main__':unittest.main()
