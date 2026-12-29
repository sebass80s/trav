import unittest
from camaro_round import MODELS, SIX, NAMES, digest, evaluate, plans, params


class Round(unittest.TestCase):
    def setUp(self):
        self.races = [dict(race=i,field=[dict(number=j,name=str(j),**dict.fromkeys(MODELS,p))
                         for j,p in enumerate([.5,.3,.2],1)]) for i in range(1,8)]
        card = dict(date='2026-01-02',track='TEST',captured_at='2026-01-01T10:00+00:00',
                    first_start_at='2026-01-02T10:00+00:00')
        self.rows = [dict(number=j,horse_name_raw=str(j),race=i,place=j,date=card['date'],
                          track='TEST',scratched=False) for i in range(1,8) for j in range(1,4)]
        candidates,systems = plans(self.races,100)
        self.doc = dict(card=card,kind='camaro_preview_v1',locked_at='2026-01-01T11:00+00:00',
                        races=self.races,systems=systems,candidates=candidates)
        self.doc['lock_sha256'] = digest(self.doc)

    def test_freeze(self):
        self.assertEqual(params('camaro_6m_frozen_20261229.json',SIX)['features'],NAMES)

    def test_budget_and_order(self):
        self.assertEqual(list(self.doc['systems']),list('ABCD'))
        for s,n in zip(self.doc['systems'].values(),[1,2,3,1]):
            self.assertLessEqual(s['ore'],10000)
            self.assertEqual([len(a)==1 for a in s['picks']],[True]*n+[False]*(7-n))
        self.assertEqual(len(self.doc['systems']['D']['picks'][1]),2)

    def test_tied_leader(self):
        self.races[0]['field'][0]['6M']=.3
        self.assertNotIn(1,plans(self.races,100)[0])

    def test_dead_heat(self):
        self.rows[1]['place']=1
        result=evaluate(self.doc,self.rows)
        self.assertEqual(result['matched'][0]['scores']['6M']['top1'],.5)
        self.assertEqual(result['hits'],dict.fromkeys('ABCD',7))

    def test_scratch(self):
        self.rows[2]['scratched']=True
        result=evaluate(self.doc,self.rows)
        self.assertEqual(result['excluded'],[1])
        self.assertIsNone(result['hits'])

    def test_mutation(self):
        self.doc['systems'].clear()
        with self.assertRaises(ValueError):
            evaluate(self.doc,self.rows)
