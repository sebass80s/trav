import json,unittest
import test_archive
from market import condition,load_market
from calibrate import validate


class Tests(unittest.TestCase):
    def setUp(self):
        self.f=test_archive.Tests('test_roundtrip');self.f.setUp();self.addCleanup(self.f.doCleanups)
        self.spec=self.f.table('market.csv','race,horse_number,market_share_rounded\nr,1,50\nr,2,30\nr,3,20\n')
        self.f.e['market']=dict(self.spec,as_of=self.f.e['as_of'])
    def test_scratch_conditioning(self):
        d=self.f.run_build();r=d['races'][0]
        self.assertEqual(r['market_source'],self.spec['sha256'])
        self.assertEqual([e['market_probability'] for e in r['entries']],[.625,.375])
        self.assertEqual(validate(d)[0][3],[.625,.375])
    def test_zero_floor(self):
        self.assertAlmostEqual(condition({1:100,2:0},[1,2])[2],.25/100.25)
    def test_missing_market_row(self):
        self.f.e['market']=dict(self.f.table('market.csv','race,horse_number,market_share_rounded\nr,1,50\nr,2,50\n'),as_of=self.f.e['as_of'])
        with self.assertRaises(ValueError):self.f.run_build()
    def test_invalid_total(self):
        self.f.e['market']=dict(self.f.table('market.csv','race,horse_number,market_share_rounded\nr,1,10\nr,2,10\nr,3,10\n'),as_of=self.f.e['as_of'])
        with self.assertRaises(ValueError):self.f.run_build()
    def test_different_cutoff(self):
        self.f.e['market']['as_of']='2026-12-17'
        with self.assertRaises(ValueError):self.f.run_build()
    def test_hash(self):
        self.f.e['market']['sha256']='bad'
        with self.assertRaises(ValueError):self.f.run_build()
    def test_direct_probability_provenance(self):
        d=self.f.run_build();d['races'][0].pop('market_source')
        with self.assertRaises(ValueError):validate(d)

if __name__=='__main__':unittest.main()
