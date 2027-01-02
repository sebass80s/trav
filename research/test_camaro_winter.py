import unittest
import numpy as np
from camaro_winter import balance, mix, annotate


class WinterTests(unittest.TestCase):
    def test_mix_common_only(self):
        def row(track,w):
            return dict(track=track,scores=np.array([[1-w],[w]]))
        a=[row('a',1),row('a',0),row('b',0)]
        b=[row('a',1),row('b',1),row('b',0),row('c',1)]
        self.assertEqual(mix(a,b,['track']),[3,-2,1])

    def test_unknown(self):
        self.assertEqual(balance(None),'unknown')
        self.assertEqual(balance('Barfota bak'),'bare')

    def test_prior_only(self):
        rows=[]
        for m in (11,12):
            for i in (0,1):
                rows.append(dict(date=f'2026-{m}-01',track='T',race=1,number=i+1,
                    horse_name_raw=str(i),place=i+1,scratched=False,distance_m=2140,
                    shoes='Barfota fram' if m==11 and not i else 'Skor runt om'))
        g=dict(date='2026-12-01',track='T',race=1,y=np.array([1.,0.]),method='auto',x=np.zeros((2,66)))
        p=dict(base=np.array([.6,.4]),cat=np.array([.4,.6]))
        a=annotate(rows,{12:[(g,p)]})[0]
        self.assertEqual(a['shoe'],'bare_shod')
        self.assertEqual(a['shod'],2)
