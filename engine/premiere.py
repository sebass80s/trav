"""Offline experimental rank-based system construction, not a probability model.

Caller supplies verified current race mapping, active field and row price.
No wagering, network requests, probability estimates or expected-return claims.
"""
import argparse
import json
import math
from decimal import Decimal
from fractions import Fraction
from datetime import datetime
from system_search import cents

LEGS={"V64":6,"V75":7,"V85":8,"V86":8}

def require(ok,msg):
    if not ok: raise ValueError(msg)

def timestamp(value):
    d=datetime.fromisoformat(value)
    require(d.tzinfo is not None and d.utcoffset() is not None,"timezone required")
    return d

def construct(doc, *, require_single=False):
    require(type(require_single) is bool,"invalid single constraint")
    require(doc.get("kind")=="experimental_rank_input","wrong input kind")
    pool=doc["pool"]
    require(pool in LEGS and len(doc["legs"])==LEGS[pool],"wrong leg count")
    budget,price=cents(doc["budget_sek"]),cents(doc["row_price_sek"])
    participants=doc.get("participants",1)
    require(type(participants) is int and 1<=participants<=budget,"invalid participant count")
    require(price<=budget,"cannot afford one row")
    captured,first_start=timestamp(doc["captured_at"]),timestamp(doc["first_start_at"])
    require(captured<first_start,"capture must precede first start")
    require(all(isinstance(doc.get(k),str) and doc[k].strip() for k in
                ("field_source","price_source","model_version","score_source")),"missing provenance")
    hypothetical=doc.get("hypothetical_field") is True
    require(doc.get("active_field_confirmed") is True or hypothetical,"active field confirmation required")
    require(not (hypothetical and doc.get("active_field_confirmed") is True),"conflicting field status")
    limit=budget//price
    seen=set()
    dp={(1, False):(Fraction(1),())}
    rankings=[]
    for i,leg in enumerate(doc["legs"],1):
        rid=leg["race_id"]
        require(isinstance(rid,str) and rid and rid not in seen and leg["leg"]==i,"invalid leg mapping")
        seen.add(rid)
        entries=leg["entries"]
        nums=[e["number"] for e in entries]
        require(len(nums)>=2 and all(type(n) is int and n>0 for n in nums) and len(set(nums))==len(nums),"invalid active field")
        require(all(type(e["score"]) in (int,float) and math.isfinite(e["score"]) and 0<=e["score"]<=100
                    and type(e["coverage"]) in (int,float) and math.isfinite(e["coverage"]) and 0<=e["coverage"]<=100 for e in entries),"invalid score")
        require(any(e["coverage"]>0 for e in entries),"leg has no observed features")
        ranked=sorted(entries,key=lambda e:(-e["score"],e["number"]))
        n=len(ranked)
        # Equal scores receive equal average ordinal points. Normalization is
        # only a dimensionless ranking utility, NOT an estimated probability.
        points=[]
        for e in ranked:
            above=sum(x["score"]>e["score"] for x in ranked)
            equal=sum(x["score"]==e["score"] for x in ranked)
            points.append(Fraction(2*n-2*above-equal+1,2))
        total=sum(points)
        options=[]
        for k in range(1,min(n,limit)+1):
            options.append((k,sum(points[:k])/total,tuple(x["number"] for x in ranked[:k])))
        nd={}
        for (rows,has_single),(utility,selection) in dp.items():
            for k,weight,nums0 in options:
                count=rows*k
                if count>limit: continue
                value=utility*weight
                key=(count, has_single or (require_single and k==1))
                if key not in nd or value>nd[key][0]:
                    nd[key]=(value,selection+((rid,nums0),))
        dp=nd
        rankings.append(dict(race_id=rid,ranked=ranked))
    (rows,_),(_,selected)=max(((key,value) for key,value in dp.items() if not require_single or key[1]),
                            key=lambda x:(x[1][0],-x[0][0]))
    selection=[]
    for i,((rid,nums),ranking) in enumerate(zip(selected,rankings),1):
        r=ranking["ranked"]
        k=len(nums)
        selection.append(dict(leg=i,race_id=rid,numbers=list(nums),
            boundary_tie=k<len(r) and r[k-1]["score"]==r[k]["score"],
            selected_min_coverage=min(e["coverage"] for e in r[:k])))
    cost=rows*price
    share,remainder=divmod(cost,participants)
    contributions=[share+int(i<remainder) for i in range(participants)]
    require(sum(contributions)==cost and cost<=budget,"budget accounting mismatch")
    return dict(participants=participants,
        contributions_ore=contributions,kind="hypothetical_rank_system" if hypothetical else "experimental_rank_system",pool=pool,model_version=doc["model_version"],
        captured_at=doc["captured_at"],first_start_at=doc["first_start_at"],rows=rows,
        cost_ore=rows*price,budget_ore=budget,row_price_ore=price,selection=selection,
        objective="fixed_ordinal_rank_utility_not_probability",
        **({"min_singles":1} if require_single else {}),
        win_probability=None,expected_return=None,validated_for_play=False,
        provenance=dict(field=doc["field_source"],price=doc["price_source"],score=doc["score_source"]),
        active_field_independently_verified=False,hypothetical_field=hypothetical,
        limitations=["source declarations require independent verification","rank-only objective ignores dividends and market value",
                     "ties broken by start number","recheck scratches and price before any submission"])

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input")
    p.add_argument("--require-single",action="store_true",help="Camaro C: at least one single, same ordinal objective")
    a=p.parse_args()
    with open(a.input,encoding="utf-8") as f: doc=json.load(f)
    print(json.dumps(construct(doc,require_single=a.require_single),indent=2,ensure_ascii=False,allow_nan=False))
