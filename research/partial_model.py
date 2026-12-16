"""Frozen exploratory partial model; no odds or calibrated probabilities.
All missing variables contribute neutral 50, with exact missing-input bounds.
Field percentiles are descriptive transformations, not fitted coefficients.
"""
import csv, math, sys, hashlib
from pathlib import Path
from collections import defaultdict, Counter
W={'form':25,'speed':20,'opposition':20,'driver':10,'start':10,'distance':5,'gait_reliability':5,'stable':5}

def percentiles(values):
    if len(values)<3:return {}
    if not all(math.isfinite(v) for v in values.values()):raise ValueError('nonfinite value')
    return {k:100*sum(.5 if v==u else float(v>u) for j,u in values.items() if j!=k)/(len(values)-1) for k,v in values.items()}

def score(features):
    if set(features)-set(W):raise ValueError('unknown variable')
    if any(not math.isfinite(v) or not 0<=v<=100 for v in features.values()):raise ValueError('invalid score')
    covered=sum(W[k] for k in features); lo=sum(W[k]*v/100 for k,v in features.items()); missing=100-covered
    return {'coverage_pct':covered,'partial_score':lo+missing/2,'missing_lower':lo,'missing_upper':lo+missing}

def calculate(rows):
    groups=defaultdict(list);seen=set()
    for r in rows:
        k=(int(r['race']),int(r['horse_number']))
        if k in seen:raise ValueError('duplicate horse')
        seen.add(k);groups[k[0]].append(r)
    results=[]
    for race,rr in sorted(groups.items()):
        maps={}
        for name,value,ncol,min_n,direction in [('speed','median_km_seconds_over_minute','comparable_times',2,-1),('opposition','median_first_prize_ksek','known_prizes',2,1),('driver','driver_observed_win_rate','driver_annual_starts',20,1)]:
            maps[name]=percentiles({int(r['horse_number']):direction*float(r[value]) for r in rr if r[value] and r[ncol] and int(r[ncol])>=min_n})
        for r in rr:
            h=int(r['horse_number']);f={k:float(r[k]) for k in ('form','gait_reliability') if r[k] and int(r['recent_starts'])>=2}
            for k,m in maps.items():
                if h in m:f[k]=m[h]
            results.append({'race':race,'horse_number':h,**{k:f.get(k) for k in W},**score(f)})
    return results

def tests():
    assert percentiles({1:1,2:2,3:3})=={1:0,2:50,3:100}
    assert percentiles({1:1,2:1,3:3})=={1:25,2:25,3:100}
    assert percentiles({1:1,2:2})=={}
    assert score({})=={'coverage_pct':0,'partial_score':50,'missing_lower':0,'missing_upper':100}
    assert score({'form':80})=={'coverage_pct':25,'partial_score':57.5,'missing_lower':20,'missing_upper':95}
    assert score(dict.fromkeys(W,100))['partial_score']==100
    for f in ({'form':101},{'foo':20},{'form':float('nan')}):
        try:score(f)
        except ValueError:pass
        else:raise AssertionError('bad score accepted')

if __name__=='__main__':
    tests(); src=Path(sys.argv[1]); rows=calculate(list(csv.DictReader(src.open())));out=src.with_name('partial_model.csv')
    with out.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    print('coverage',Counter(r['coverage_pct'] for r in rows));print('mean',sum(r['coverage_pct'] for r in rows)/len(rows))
    print('observed', {k:sum(r[k] is not None for r in rows) for k in W})
    for race in range(1,8):
        rr=[r for r in rows if r['race']==race];print(race,len(rr),sum(r['coverage_pct'] for r in rr)/len(rr),sum(r['coverage_pct']>=60 for r in rr),any(r['missing_lower']>max((q['missing_upper'] for q in rr if q is not r),default=-1) for r in rr))
    print('sha256',hashlib.sha256(out.read_bytes()).hexdigest())
