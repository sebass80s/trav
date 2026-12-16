import unittest
from class_audit import audit

def row(finish,prize="35'",track='E',d='2026-11-10'):
    return dict(date=d,discipline='sulky',track=track,finish=finish,raw_date=d+'-1',raw_first_prize=prize)
def doc(*hist):return {'races':[dict(number=1,date='2026-12-01',entrants=[dict(number=i+1,history=h) for i,h in enumerate(hist)])]}
class Tests(unittest.TestCase):
    def test_class_and_form(self):
        a=audit(doc([row('1',"20'"),row('3',"50'",d='2026-11-11')],[row('0',"50'")]),'2026-11-30',{'1':35000})
        self.assertEqual((a['experienced_at_level'],a['top3_at_level'],a['top3_below']),(2,1,1))
    def test_unknown_not_zero(self):
        a=audit(doc([row('1','-'),row('1',track='Foreign',d='2026-11-11')]),'2026-11-30',{'1':35000});self.assertEqual(a['known_prizes'],0);self.assertEqual(a['rows'][0]['unknown_prizes'],2);self.assertIsNone(a['rows'][0]['median_prize'])
    def test_conflict(self):
        a=audit(doc([row('1')],[row('2',"50'")]),'2026-11-30',{'1':35000});self.assertEqual(len(a['conflicts']),1);self.assertEqual(a['pairwise_meetings'],0)
    def test_shared(self):
        a=audit(doc([row('1')],[row('2')],[row('3')]),'2026-11-30',{'1':35000});self.assertEqual(a['pairwise_meetings'],3)
    def test_future(self):
        with self.assertRaises(ValueError):audit(doc([row('1',d='2026-11-30')]),'2026-11-30',{'1':35000})
if __name__=='__main__':unittest.main()
