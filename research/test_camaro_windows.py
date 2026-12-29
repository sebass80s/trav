import unittest
import numpy as np
from camaro_windows import unique, split, agreement


class Tests(unittest.TestCase):
    def test_tie(self):
        self.assertIsNone(unique(np.array([.5, .5])))
        self.assertIsNone(unique(np.array([.5, .5+1e-13])))

    def test_windows(self):
        gs = [dict(month=i, date=f'2026-{i:02}-01') for i in range(1,13)]
        for w in [2,4,6]:
            tr, te = split(gs, 9, w)
            self.assertEqual([g['month'] for g in tr], list(range(9-w,9)))
            self.assertEqual(te, gs[8:9])
        with self.assertRaises(ValueError):
            split(gs[5:], 9, 6)

    def test_equal_coverage(self):
        gs, a, b = [], [], []
        for track, n in [('A',7), ('B',7), ('C',6), ('D',7)]:
            for i in range(n):
                gs.append(dict(date='2026-09-01', race=i+1, track=track,
                               y=np.array([float(i==1), float(i!=1)])))
                x, y = (.98,.48) if i == 0 else (.6,.6)
                if track == 'B':
                    x,y = .9,.45
                if track == 'D':
                    x,y = .6,.4
                a.append([x,1-x])
                b.append([y,1-y])
        a,b = np.array(a),np.array(b)
        s = agreement(gs, dict(z_soft=a,z_hist=b,z_blend=(a+b)/2), 'z')
        self.assertEqual([s[k] for k in ('eligible','cards','changes','fallback','gains')],
                         [3,2,1,1,1])
