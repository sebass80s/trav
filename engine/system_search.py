"""Synthetic-only full Cartesian system optimization under a fixed price cap."""
import argparse
import json
import math
from decimal import Decimal
from itertools import product


def require(ok,message):
    if not ok:raise ValueError(message)


def cents(x):
    require(isinstance(x,str),'prices must be decimal strings')
    d=Decimal(x);require(d.is_finite() and d>0 and d*100==int(d*100),'invalid price')
    return int(d*100)


def optimize(doc):
    require(doc.get('kind')=='synthetic','research sandbox requires synthetic input')
    budget=cents(doc['budget_sek']);price=cents(doc['row_price_sek'])
    require(budget<=10000,'budget exceeds SEK 100 cap')
    limit=budget//price;require(limit>=1,'cannot afford one row')
    races=doc['races'];require(isinstance(races,list) and bool(races),'empty races')
    dp={1:(0.,())};seen=set()
    for race in races:
        rid=race['id'];require(isinstance(rid,str) and rid and rid not in seen,'duplicate or invalid race');seen.add(rid)
        entries=race['entries'];ids=[h['number'] for h in entries]
        require(ids and all(type(n) is int and n>0 for n in ids) and len(ids)==len(set(ids)),'invalid entrants')
        require(all(type(h['p']) in (int,float) and math.isfinite(h['p']) and 0<=h['p']<=1 for h in entries),'invalid probability')
        require(math.isclose(sum(h['p'] for h in entries),1,abs_tol=1e-9,rel_tol=0),'probabilities do not sum to one')
        ranked=sorted(entries,key=lambda h:(-h['p'],h['number']));options=[];mass=0.
        for k,h in enumerate(ranked,1):
            if k>limit:break
            mass+=h['p'];options.append((k,math.log(min(mass,1)),tuple(v['number'] for v in ranked[:k])))
        nd={}
        for rows,(v,selection) in dp.items():
            for k,logmass,nums in options:
                count=rows*k
                if count>limit:continue
                candidate=(v+logmass,selection+((rid,nums),))
                if count not in nd or candidate[0]>nd[count][0]+1e-14:nd[count]=candidate
        dp=nd
    rows,(logp,selection)=max(dp.items(),key=lambda item:(round(item[1][0],14),-item[0]))
    return dict(kind='synthetic',objective='all_winners_under_independence',rows=rows,cost_ore=rows*price,budget_ore=budget,illustrative_joint_probability=math.exp(logp),selection=[{'race':r,'numbers':list(n)} for r,n in selection],validated_for_play=False)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input');a=p.parse_args()
    with open(a.input,encoding='utf-8') as f:doc=json.load(f)
    print(json.dumps(optimize(doc),indent=2,allow_nan=False))
