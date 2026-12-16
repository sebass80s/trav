import copy,math,unittest
from datetime import date,timedelta
from calibrate import probabilities,experiment,validate


def fixture():
    start=date(2025,1,1);rows=[]
    for i in range(150):
        d=start+timedelta(days=i//5)
        rows.append(dict(id=str(i),date=d.isoformat(),as_of=(d-timedelta(days=1)).isoformat(),snapshot_source='synthetic',outcome_source='synthetic',winner=1,entries=[dict(number=1,score=80,market_share=60),dict(number=2,score=20,market_share=40)]))
    return dict(version='synthetic-v1',kind='synthetic',races=rows)


class Tests(unittest.TestCase):
    def test_normalization(self):
        p=probabilities([0,50,100],16);self.assertAlmostEqual(sum(p),1);self.assertTrue(p[2]>p[1]>p[0]>0)
        self.assertEqual(probabilities([0,100],0),[.5,.5])
    def test_insufficient(self):
        d=fixture();d['races']=d['races'][:1];self.assertEqual(experiment(d,'2025-01-21')['status'],'insufficient_history')
    def test_split(self):
        r=experiment(fixture(),'2025-01-21');self.assertEqual((r['train_races'],r['holdout_races']),(100,50));self.assertEqual(r['beta'],16);self.assertFalse(r['validated_for_play']);self.assertLess(r['holdout']['model']['log_loss'],r['holdout']['uniform']['log_loss'])
    def test_holdout_not_used_to_fit(self):
        d=fixture();a=experiment(d,'2025-01-21');
        for r in d['races'][100:]:r['winner']=2
        b=experiment(d,'2025-01-21');self.assertEqual(a['beta'],b['beta']);self.assertGreater(b['holdout']['model']['log_loss'],a['holdout']['model']['log_loss'])
    def test_future_and_duplicate(self):
        d=fixture();d['races'][0]['as_of']=d['races'][0]['date']
        with self.assertRaises(ValueError):validate(d)
        d=fixture();d['races'].append(copy.deepcopy(d['races'][0]))
        with self.assertRaises(ValueError):validate(d)
    def test_market_common(self):
        d=fixture();d['races'][-1]['entries'][0].pop('market_share');d['races'][-1]['entries'][1].pop('market_share')
        r=experiment(d,'2025-01-21');self.assertEqual(r['market_common']['market']['races'],49);self.assertEqual(r['market_common']['model']['races'],49)
        d['races'][-1]['entries'][0]['market_share']=60
        with self.assertRaises(ValueError):validate(d)
    def test_zero_beta_for_wrong_direction(self):
        d=fixture()
        for r in d['races']:r['winner']=2
        self.assertEqual(experiment(d,'2025-01-21')['beta'],0)

if __name__=='__main__':unittest.main()
