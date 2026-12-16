"""Frozen descriptive comparator, not a financial simulation or probability model."""
import argparse, csv, hashlib, json, math
from collections import defaultdict
from pathlib import Path

def join_market(rows, market):
    seen=set(); result=[]
    for r in rows:
        k=(int(r['race']),int(r['horse_number']))
        if k in seen or k not in market:raise ValueError('key mismatch')
        seen.add(k);v=market[k]
        if not math.isfinite(v) or not 0<=v<=100:raise ValueError('invalid share')
        result.append(dict(r,market_share_rounded=v))
    if seen!=set(market):raise ValueError('market rows not matched')
    return result

def evaluate(rows, winners, scratches=()):
    groups=defaultdict(list); seen=set(); scratches=set(scratches)
    for r in rows:
        key=(int(r['race']),int(r['horse_number']))
        if key in seen:raise ValueError('duplicate horse')
        seen.add(key)
        if key not in scratches:groups[key[0]].append(r)
    if not scratches<=seen or set(groups)!=set(winners):raise ValueError('race or scratch mismatch')
    result=[]
    for race,rr in sorted(groups.items()):
        winner=winners[race]; rec={'race':race,'field':len(rr)}
        if not any(int(r['horse_number'])==winner for r in rr):raise ValueError('winner missing or scratched')
        for name,field,mincov in [('model','partial_score',0),('market','market_share_rounded',0),('model60','partial_score',60),('market60','market_share_rounded',60)]:
            v={int(r['horse_number']):float(r[field]) for r in rr if int(r['coverage_pct'])>=mincov}
            if any(not math.isfinite(x) for x in v.values()):raise ValueError('invalid value')
            if winner not in v or len(v)<2:rec[name]=None;continue
            x=v[winner];others=[y for k,y in v.items() if k!=winner]
            tied=sum(math.isclose(x,y,abs_tol=1e-9,rel_tol=0) for y in others)
            above=sum(y>x and not math.isclose(x,y,abs_tol=1e-9,rel_tol=0) for y in others)
            rec[name]={'n':len(v),'winner_percentile':(len(others)-above-.5*tied)/len(others),'top1_credit':1/(tied+1) if above==0 else 0}
        result.append(rec)
    summary={}
    for name in ('model','market','model60','market60'):
        rr=[r[name] for r in result if r[name] is not None]
        summary[name]={'races_evaluable':len(rr),'mean_winner_percentile':sum(x['winner_percentile'] for x in rr)/len(rr) if rr else None,'sum_top1_credit':sum(x['top1_credit'] for x in rr)}
    return {'summary':summary,'races':result}

def tests():
    rows=[{'race':'1','horse_number':str(n),'partial_score':s,'coverage_pct':c} for n,s,c in [(1,80,60),(2,80,60),(3,50,0)]]
    a=join_market(rows,{(1,1):20,(1,2):30,(1,3):50});r=evaluate(a,{1:1})
    assert r['summary']['model']['sum_top1_credit']==.5
    assert r['summary']['model']['mean_winner_percentile']==.75
    assert r['summary']['market']['mean_winner_percentile']==0
    assert evaluate(a,{1:3})['summary']['model60']['races_evaluable']==0
    assert evaluate(a,{1:1},{(1,2)})['summary']['model']['sum_top1_credit']==1
    for w,s in [({1:4},()),({1:1},{(1,1)}),({1:1},{(1,4)})]:
        try:evaluate(a,w,s)
        except ValueError:pass
        else:raise AssertionError('bad result accepted')

if __name__=='__main__':
    tests(); p=argparse.ArgumentParser();p.add_argument('snapshot',type=Path);p.add_argument('outcomes',type=Path,nargs='?');p.add_argument('--sha256');p.add_argument('--scratches',type=Path);a=p.parse_args()
    if a.outcomes:
        if not a.sha256 or hashlib.sha256(a.snapshot.read_bytes()).hexdigest()!=a.sha256:raise ValueError('checksum mismatch')
        raw=list(csv.DictReader(a.outcomes.open()));w={int(r['race']):int(r['winner']) for r in raw}
        if len(raw)!=len(w):raise ValueError('duplicate winner / dead heat')
        s={(int(r['race']),int(r['horse_number'])) for r in csv.DictReader(a.scratches.open())} if a.scratches else set()
        print(json.dumps(evaluate(list(csv.DictReader(a.snapshot.open())),w,s),indent=2))
    else:
        market={}; root=a.snapshot.parent
        for line in (root/'market.txt').read_text().splitlines():
            race,values=line.split(':')
            for i,v in enumerate(values.split(),1):market[int(race),i]=int(v)
        rows=join_market(list(csv.DictReader(a.snapshot.open())),market);out=root/'pilot_comparison.csv'
        with out.open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
        print('rows',len(rows),'share totals',{r:sum(v for (race,n),v in market.items() if race==r) for r in range(1,8)})
        print('sha256',hashlib.sha256(out.read_bytes()).hexdigest())
