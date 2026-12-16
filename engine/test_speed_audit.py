import unittest
from datetime import date
from speed_audit import race_audit,observations,audit

def history(t,track='S',distance=2140,condition=None,day='2026-11-10'):
    return dict(date=day,discipline='sulky',track=track,raw_condition=condition,finish='1',raw_time=t,raw_distance='1/'+str(distance),raw_date=day+'-1')
def horse(n,t,track='S',distance=2140):
    return dict(number=n,history=[history(t,track,distance),history(t,track,distance,day='2026-11-11')])
def race(horses):return dict(number=1,date='2026-12-01',distance=2140,method='auto',entrants=horses)
CUTOFF=date(2026,11,30)
class Tests(unittest.TestCase):
    def test_same_track(self):
        r=race_audit(race([horse(1,'12,0a'),horse(2,'13,0a'),horse(3,'14,0a')]),CUTOFF)
        self.assertEqual([x['experimental_speed'] for x in r['entries']],[100,50,0])
    def test_cross_track(self):
        r=race_audit(race([horse(1,'12,0a','S'),horse(2,'13,0a','E'),horse(3,'14,0a','Hd')]),CUTOFF)
        self.assertTrue(all(x['experimental_speed'] is None for x in r['entries']))
    def test_exact_distance(self):
        r=race_audit(race([horse(1,'12,0a',distance=2140),horse(2,'13,0a',distance=2160),horse(3,'14,0a',distance=2140)]),CUTOFF)
        self.assertTrue(all(x['experimental_speed'] is None for x in r['entries']))
    def test_exclusions(self):
        h=dict(history=[history('12,0ag'),history('12,0'),history('12,0a',condition='n'),history('12,0a',track='Unknown'),history('12,0a',distance=1640)])
        self.assertEqual(observations(h,CUTOFF,2140,'auto'),{})
    def test_future(self):
        with self.assertRaises(ValueError):observations(dict(history=[history('12,0a',day='2026-11-30')]),CUTOFF,2140,'auto')
    def test_ties(self):
        r=race_audit(race([horse(i,'12,0a') for i in range(1,4)]),CUTOFF)
        self.assertEqual([x['experimental_speed'] for x in r['entries']],[50,50,50])
    def test_one_time_insufficient(self):
        h=horse(1,'12,0a');h['history'].pop();r=race_audit(race([h,horse(2,'13,0a'),horse(3,'14,0a')]),CUTOFF)
        self.assertTrue(all(x['experimental_speed'] is None for x in r['entries']))
    def test_selection(self):
        with self.assertRaises(ValueError):audit({'races':[race([horse(1,'12,0a')])]},'2026-11-30',[1,2])
if __name__=='__main__':unittest.main()
