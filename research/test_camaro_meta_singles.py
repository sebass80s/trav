import unittest
import numpy as np
from camaro_meta_singles import pick,report,meta


class MetaTests(unittest.TestCase):
    def test_free_both(self):
        scores=[[.5,.1],[.4,.2],[.3,.4],[.2,.4]]
        self.assertEqual(pick(scores,0),[0,1])
        self.assertEqual(pick(scores,1),[2,3])

    def test_swap_is_same_pair(self):
        card=[([.5,.1,.1,.1],1,None),([.4,.6,.6,.6],0,None)]
        r=report([('2026-07-01',card)])['rules']['full']
        self.assertEqual((r['first_changes'],r['pair_changes'],r['total']),(1,0,1))

    def test_future_labels_hidden(self):
        data={(f'2026-{m:02}-01','x',i):(np.full(6,i/10),i%2,None)
              for m in range(4,13) for i in range(6)}
        a,_=meta(data)
        for k,(s,y,_) in list(data.items()):
            if k[0]>='2026-07':
                data[k]=(s,1-y,None)
        b,_=meta(data)
        for k in a:
            if k[0].startswith('2026-07'):
                np.testing.assert_array_equal(a[k][0],b[k][0])
