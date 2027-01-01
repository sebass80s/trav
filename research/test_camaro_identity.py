import unittest
from camaro_identity import audit, key, near, one


def row(n,d='2026-01-01',race=1,trainer='T'):
    return dict(horse_name_raw=n,date=d,track='A',race=race,trainer=trainer,scratched=False)


class Identity(unittest.TestCase):
    def test_loose_key_only(self):
        self.assertEqual(key('Å-B.C* (NO)'),key('A B C'))
        a=audit([row('Å-B.C* (NO)')],['A B C'])
        self.assertEqual(a['checks'][0]['state'],'review_format')

    def test_collision_not_merged(self):
        a=audit([row('AB (NO)'),row('AB (DK)')],['AB'])
        self.assertEqual(a['checks'][0]['state'],'ambiguous')
        self.assertEqual(a['names'],2)

    def test_near(self):
        for other in ['ABD','AB','ABCD','ACB']:
            self.assertTrue(one('ABC',other))
        self.assertFalse(one('ABC','AXD'))
        self.assertEqual(near(['ABC','ACB','ABC']),[('ABC','ACB')])

    def test_keep_separate(self):
        a=audit([row('BILL'),row('BULL')],['BALL'])
        self.assertTrue(a['pairs'][0]['same_race'])
        self.assertEqual(a['checks'][0]['state'],'missing')

    def test_heat(self):
        a=audit([row('A'),row('A',race=8),row('A','2026-02-02')],['A'])
        self.assertTrue(a['doubles'][0]['possible_heats'])
        self.assertEqual(a['later_starts'],1)
        self.assertEqual(a['checks'][0]['blocked'],['A'])

    def test_unverified(self):
        a=audit([row('A'),row('A',race=2,trainer=None)])
        self.assertFalse(a['doubles'][0]['possible_heats'])
