import itertools,math,unittest
from system_search import optimize


def fixture():
    return dict(kind='synthetic',budget_sek='2.00',row_price_sek='0.50',races=[dict(id=str(i),entries=[dict(number=j+1,p=p) for j,p in enumerate(ps)]) for i,ps in enumerate([[.7,.2,.1],[.5,.4,.1],[.6,.25,.15]])])

class Tests(unittest.TestCase):
    def test_exact_against_brute_force(self):
        d=fixture();r=optimize(d)
        best=max(math.prod(sum(sorted((h['p'] for h in leg['entries']),reverse=True)[:k]) for leg,k in zip(d['races'],ks)) for ks in itertools.product(range(1,4),repeat=3) if math.prod(ks)<=4)
        self.assertAlmostEqual(r['illustrative_joint_probability'],best);self.assertLessEqual(r['cost_ore'],200);self.assertFalse(r['validated_for_play'])
    def test_configurable_budget(self):
        d=fixture();d['budget_sek']='101.00'
        r=optimize(d);self.assertEqual(r['budget_ore'],10100);self.assertLessEqual(r['cost_ore'],10100)
    def test_live_blocked(self):
        d=fixture();d['kind']='historical'
        with self.assertRaises(ValueError):optimize(d)
    def test_bad_probs(self):
        d=fixture();d['races'][0]['entries'][0]['p']=.6
        with self.assertRaises(ValueError):optimize(d)
    def test_no_affordable_row(self):
        d=fixture();d['budget_sek']='0.01'
        with self.assertRaises(ValueError):optimize(d)
    def test_tie_cost(self):
        d=fixture();d['races']=[dict(id='r',entries=[dict(number=1,p=1),dict(number=2,p=0)])];self.assertEqual(optimize(d)['rows'],1)
    def test_budget_integer(self):
        d=fixture();d['budget_sek']='1.19';d['row_price_sek']='0.30';self.assertLessEqual(optimize(d)['cost_ore'],90)

if __name__=='__main__':unittest.main()
