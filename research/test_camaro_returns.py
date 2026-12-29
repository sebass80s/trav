import unittest
from camaro_returns import settle, row_counts, summary, EXCLUDED


class TestReturns(unittest.TestCase):
    def test_dead_heat(self):
        self.assertEqual(row_counts([3,2],[2,1]), [1,3,2])

    def test_jackpot(self):
        a = settle([2]*7,[[1,0]]*7,60,{'5':0,'6':46,'7':3538})
        self.assertEqual(a['rows_5'],21)
        self.assertEqual(a['sek_5'],0)
        self.assertEqual(a['gross_sek'],3860)
        self.assertEqual(a['net_ore'],378320)

    def test_full_win(self):
        w = [1,1,4,1,2,4,5,5]
        a = settle(w,[[1]+[0]*(k-1) for k in w],50,{'5':7,'6':32,'7':1063,'8':142962})
        self.assertEqual(a['rows_8'],1)
        self.assertEqual(a['rows_7'],15)
        self.assertEqual(a['cost_ore'],40000)

    def test_exclusion(self):
        a = dict(pool='V85',model='6p_soft',rule='three',cap=400,
                 date=EXCLUDED,cost_ore=40000,gross_sek=1500,sek_8=1000,sek_7=500)
        b = dict(a,date='2026-09-12',gross_sek=0,sek_8=0,sek_7=0)
        self.assertEqual([x['net_ore'] for x in summary([a,b])],[70000,-40000,-30000])
