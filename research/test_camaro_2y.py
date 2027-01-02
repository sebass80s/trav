import unittest
import numpy as np
from datetime import date
from camaro_2y import WIDTH, profile, enrich, SLICES


class TwoYears(unittest.TestCase):
    def test_unknown(self):
        self.assertEqual(profile([],30,'X',None,False,2026),[0.]*24)

    def test_shrink(self):
        h=[(1,'X',('auto',2140),False,2025,1.,.5,None,False),
           (5,'Y',('volt',2140),True,2026,0.,-.5,1.,False)]
        x=profile(h,65,'X',('auto',2140),False,2026)
        np.testing.assert_allclose(x[:4],[.2,.1,.1,0])
        self.assertEqual(x[:4],x[8:12])
        self.assertEqual(x[16],1.)
        self.assertEqual(profile(h,64,'X',None,False,2026)[16],0.)
        self.assertLess(x[21],0.)

    def test_day_boundary(self):
        def run(first):
            records=[]
            games=[]
            for stamp,race,winner in [('2026-07-08',2,first),('2026-07-08',8,2),('2026-07-15',3,1)]:
                for i in [1,2]:
                    records.append(dict(horse_name_raw=str(i),date=stamp,race=race,track='ÅBY',
                        number=i,place=1 if i==winner else 2,km_seconds=75.,gallop=False,
                        race_method_inferred='auto',distance_m=2140,scratched=False,trainer='T',
                        actual_start_local='14:46' if race==8 else '12:42'))
                games.append(dict(date=stamp,track='ÅBY',race=race,x=np.zeros((2,WIDTH)),
                    support=np.zeros((2,3)),y=np.array([i==winner for i in [1,2]],dtype=float)))
            return enrich(records,games)
        a,b=run(1),run(2)
        np.testing.assert_array_equal(a[1]['x'],b[1]['x'])
        self.assertEqual(a[1]['x'][0,WIDTH],0.)
        self.assertAlmostEqual(a[2]['x'][0,WIDTH],2/6)

    def test_distinct_blocks(self):
        self.assertEqual(len(set(sum(SLICES.values(),[]))),28)


class Shadow(unittest.TestCase):
    def test_frozen(self):
        from camaro_2y_shadow import load, digest, FROZEN, COLUMNS, Path
        w=load(Path(__file__).with_name('camaro_2y_frozen_20270102.json'))
        self.assertEqual(digest(w),FROZEN)
        self.assertEqual(w['columns'],COLUMNS)

    def test_evaluation(self):
        from camaro_2y_shadow import evaluate, digest, FROZEN, datetime
        card=dict(date='2027-01-03',track='X',captured_at='2027-01-02T10:00+00:00',
                  first_start_at='2027-01-03T10:00+00:00')
        field=[dict(number=i,name=str(i),base=v,track=1-v) for i,v in enumerate([.7,.3],1)]
        d=dict(kind='camaro_2y_shadow',card=card,model_sha256=FROZEN,races=[dict(race=1,field=field)],
               locked_at='2027-01-02T11:00+00:00')
        d['lock_sha256']=digest(d)
        rows=[dict(number=i,horse_name_raw=str(i),place=i,scratched=False,date=card['date'],
                   track='X',race=1) for i in [1,2]]
        clock=lambda:datetime.fromisoformat('2027-01-04T10:00+00:00')
        with self.assertRaises(ValueError):
            evaluate(d,rows,lambda:datetime.fromisoformat(card['captured_at']))
        self.assertEqual(evaluate(d,rows,clock)['matched'][0]['models']['base'][0],1.)
        self.assertEqual(evaluate(d,rows[:1],clock)['excluded'],[1])
        field[0]['base']=.9
        with self.assertRaises(ValueError):
            evaluate(d,rows,clock)
