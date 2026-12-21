"""Camaro C may change only the feasible rank-utility systems, not their weights."""
import itertools
import math
import unittest
from fractions import Fraction
from premiere import construct
from test_premiere import fixture

def utility(legs, counts):
    result=Fraction(1)
    for leg,k in zip(legs,counts):
        ents=sorted(leg["entries"],key=lambda e:(-e["score"],e["number"]))
        n=len(ents)
        scores=[Fraction(2*n-2*sum(x["score"]>e["score"] for x in ents)
                         -sum(x["score"]==e["score"] for x in ents)+1,2) for e in ents]
        result*=sum(scores[:k])/sum(scores)
    return result

class TestCamaroC(unittest.TestCase):
    def test_exact_constrained_optimum(self):
        for tied in (False,True):
            d=fixture()
            d.update(pool="V64",legs=d["legs"][:6],budget_sek="32.00")
            for i,l in enumerate(d["legs"]):
                l["entries"]=l["entries"][:(2+i%2)]
                if tied and i%2==0:
                    l["entries"][1]["score"]=l["entries"][0]["score"]
            c=construct(d,require_single=True)
            counts=tuple(len(l["numbers"]) for l in c["selection"])
            allowed=[ns for ns in itertools.product(*(range(1,len(l["entries"])+1) for l in d["legs"]))
                     if 1 in ns and math.prod(ns)<=64]
            optimum=max((utility(d["legs"],ns),-math.prod(ns)) for ns in allowed)
            self.assertEqual((utility(d["legs"],counts),-c["rows"]),optimum)
            self.assertIn(1,counts)
            self.assertEqual(c["rows"],math.prod(counts))
    def test_unconstrained_unchanged(self):
        d=fixture()
        d.update(pool="V64",legs=d["legs"][:6],budget_sek="1000.00")
        a=construct(d)
        self.assertEqual(a,construct(d,require_single=False))
        self.assertTrue(all(len(x["numbers"])>1 for x in a["selection"]))
        c=construct(d,require_single=True)
        self.assertTrue(any(len(x["numbers"])==1 for x in c["selection"]))
        self.assertLessEqual(c["cost_ore"],c["budget_ore"])
    def test_budget_and_ties(self):
        d=fixture()
        d.update(participants=2,budget_sek="0.51",row_price_sek="0.51")
        for e in d["legs"][0]["entries"]: e["score"]=50
        c=construct(d,require_single=True)
        self.assertEqual(c["rows"],1)
        self.assertEqual(c["contributions_ore"],[26,25])
        self.assertEqual(c["selection"][0]["numbers"],[1])
        self.assertTrue(c["selection"][0]["boundary_tie"])
        self.assertFalse(c["validated_for_play"])
    def test_gap_and_coverage_do_not_change_rank_objective(self):
        d=fixture()
        c=construct(d,require_single=True)
        for leg in d["legs"]:
            for i,e in enumerate(leg["entries"]):
                e.update(score=80-i*0.01,coverage=100)
        changed=construct(d,require_single=True)
        self.assertEqual([x["numbers"] for x in c["selection"]],
                         [x["numbers"] for x in changed["selection"]])
