import copy,csv,math,sys,unittest
from datetime import date,timedelta
from engine import calculate,combine,WEIGHTS


def fixture(cutoff='2027-01-03', method='volt', n=4):
    d=date.fromisoformat(cutoff)
    def iso(delta):return (d+timedelta(days=delta)).isoformat()
    def stats(i,window=30):return dict(starts=100,wins=10+i,source='synthetic',complete=True,**{'from':iso(-window),'through':iso(-1)})
    entrants=[]
    for i in range(1,n+1):
        spot=i; handicap=20 if method=='volt' and i>2 else 0
        hist=[dict(race_id=f'{i}-{j}',date=iso(-j*5),discipline='sulky',distance=m,method=method,finish=i,gallop=False,km_seconds=74+i,first_prize_sek=10000*i,comparable_track=True) for j,m in enumerate([2140,2140,1640,1640],1)]
        entrants.append(dict(number=i*2,horse_id=f'h{i}',spot=spot,handicap=handicap,history=hist,driver=stats(i,365),stable=stats(i),start_reference=dict(stats(i),method=method,distance_group='medium',spot=spot,handicap=handicap,staircase=False)))
    return dict(as_of=cutoff,races=[dict(id='arbitrary-track-race',date=iso(2),distance=2140,method=method,entrants=entrants)])

class Tests(unittest.TestCase):
    def test_rollover_and_complete(self):
        a=calculate(fixture());self.assertEqual(len(a['rows']),4);self.assertEqual(a['mean_coverage_pct'],100)
        self.assertEqual(a['rows'][0]['evidence']['recent_starts'],4)
    def test_other_date_auto_and_field_size(self):
        a=calculate(fixture('2028-07-01','auto',6));self.assertEqual(len(a['rows']),6);self.assertEqual(a['mean_coverage_pct'],100)
    def test_missing_and_scratched(self):
        d=fixture();h=d['races'][0]['entrants'][0];h['history']=[]
        for k in ('driver','stable','start_reference'):h.pop(k)
        d['races'][0]['entrants'][-1]['scratched']=True
        a=calculate(d);self.assertEqual(len(a['rows']),3);self.assertEqual(a['rows'][0]['coverage_pct'],0);self.assertEqual(a['rows'][0]['partial_score'],50)
    def test_unknown_gallop(self):
        d=fixture();h=d['races'][0]['entrants'][0]
        for row in h['history']:row['gallop']=None
        a=calculate(d)['rows'][0];self.assertIsNone(a['features']['gait_reliability']);self.assertIsNone(a['features']['speed'])
    def test_future_and_duplicates(self):
        d=fixture();h=d['races'][0]['entrants'][0];h['history'][0]['date']=d['as_of']
        with self.assertRaises(ValueError):calculate(d)
        d=fixture();h=d['races'][0]['entrants'][0];h['history'].append(copy.deepcopy(h['history'][0]))
        with self.assertRaises(ValueError):calculate(d)
        d=fixture();d['races'][0]['entrants'].append(copy.deepcopy(d['races'][0]['entrants'][0]))
        with self.assertRaises(ValueError):calculate(d)
    def test_stale_stable_and_reference_mismatch(self):
        d=fixture();h=d['races'][0]['entrants'][0];h['stable']['through']='2026-12-30'
        self.assertIsNone(calculate(d)['rows'][0]['features']['stable'])
        h['start_reference']['handicap']=40
        with self.assertRaises(ValueError):calculate(d)
    def test_future_stats(self):
        d=fixture();d['races'][0]['entrants'][0]['driver']['through']=d['as_of']
        with self.assertRaises(ValueError):calculate(d)
    def test_bounds(self):
        self.assertEqual(combine({'form':80}),dict(coverage_pct=25,partial_score=57.5,missing_lower=20,missing_upper=95))
        self.assertEqual(combine(dict.fromkeys(WEIGHTS,100))['partial_score'],100)
        with self.assertRaises(ValueError):combine({'form':float('nan')})

if __name__=='__main__':
    if len(sys.argv)>1:
        path=sys.argv.pop(1)
        with open(path) as f:rows=list(csv.DictReader(f))
        for r in rows:
            f={k:float(r[k]) if r[k] else None for k in WEIGHTS}
            for k,v in combine(f).items():assert math.isclose(v,float(r[k]),abs_tol=1e-10)
        print('Frozen score arithmetic reproduced:',len(rows),'rows',flush=True)
    unittest.main()
