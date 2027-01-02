"""Exploratory 2Y field strength. Inputs and row-level results stay private."""
from collections import Counter, defaultdict
from datetime import date
from itertools import groupby
import json
from pathlib import Path
from statistics import median
import sys
import numpy as np
from threadpoolctl import threadpool_limits
from camaro_2y import WIDTH, IDX, events, check, rows, features, heats
from camaro_capacity import band
from camaro_windows import paired
from iris_rank_replay import racekey, fit, predict, metrics

SLICES={k:list(range(WIDTH+i,WIDTH+j)) for k,i,j in
        [('raw',0,3),('adjusted',3,6),('class',6,8),('ceiling',8,12)]}
EXPERIMENTS={'base':IDX,**{k:IDX+v for k,v in SLICES.items()},
             'all':IDX+SLICES['adjusted']+SLICES['class']+SLICES['ceiling']}


def opposition(values,i):
    v=[x for j,x in enumerate(values) if i!=j and x is not None]
    return median(v) if len(v)>=3 else None


def summary(h,day,opp):
    # History tuples contain date, clean time, expected opposition, adjusted time.
    out=[]
    matched=[r for r in h if r[3] is not None][-5:]
    for col in (1,3):
        v=[r[col] for r in matched]
        out.extend([len(v)/5,80-median(v),80-min(v)] if v else [0.]*3)
    prev=[r[2] for r in h if r[2] is not None][-3:]
    out.extend([len(prev)/3,opp-median(prev)] if prev and opp is not None else [0.]*2)
    timed=[(x,t) for t,x,_,_ in h if x is not None]
    if len(timed)<2:
        return out+[0.]*4
    (best,t),(second,_)=sorted(timed,key=lambda p:(p[0],-p[1]))[:2]
    peak=(best+second)/2
    return out+[len(timed)/(len(timed)+4),80-peak,median([x for x,_ in timed[-3:]])-peak,(day-t)/365]


def field_features(field,day,history,blocked):
    keys=[(r['horse_name_raw'],band(r['race_method_inferred'],r['distance_m'])) for r in field]
    prior=[[a for a in history.get(k,()) if 0<day-a[0]<=365] if k[1] and k[0] not in blocked else []
           for k in keys]
    typical=[]
    for h in prior:
        v=[r[1] for r in h if r[1] is not None][-5:]
        typical.append(median(v) if v else None)
    clean=[r['km_seconds'] if r['gallop'] is False else None for r in field]
    xx,pending=[],[]
    for i,(name,cond) in enumerate(keys):
        opp=opposition([x if k[1]==cond else None for x,k in zip(typical,keys)],i)
        xx.append(summary(prior[i],day,opp))
        if not cond or name in blocked:
            continue
        actual=opposition([x if r['distance_m']==field[i]['distance_m'] else None
                           for x,r in zip(clean,field)],i)
        km=clean[i]
        adj=None if None in (km,opp,actual) else km+.5*(opp-actual)
        pending.append((keys[i],(day,km,opp,adj)))
    return xx,pending


def enrich(records,games):
    history=defaultdict(list)
    blocked=set()
    active=sorted((r for r in records if not r['scratched']),key=lambda r:(*racekey(r),r['number']))
    it=iter(games)
    for stamp,group in groupby(active,lambda r:r['date']):
        today=list(group)
        dt=date.fromisoformat(stamp)
        for n,count in Counter(r['horse_name_raw'] for r in today).items():
            if count>1 and not heats.reviewed_heat(today,n):
                blocked.add(n)
        pending=[]
        for key,group2 in groupby(today,racekey):
            field=list(group2)
            winners=sum(r['place']==1 for r in field)
            if len(field)<2 or not winners:
                continue
            xx,updates=field_features(field,dt.toordinal(),history,blocked)
            pending.extend(updates)
            if dt.year>=2026:
                g=next(it)
                if racekey(g)!=key or g['x'].shape!=(len(field),WIDTH):
                    raise ValueError('Field or feature order mismatch')
                np.testing.assert_array_equal(g['y'],[float(r['place']==1)/winners for r in field])
                g['x']=np.column_stack((g['x'],xx))
        for key,record in pending:
            history[key].append(record)
    if next(it,None) is not None:
        raise ValueError('Extra race')
    return games


def compare(games):
    results={}
    for month in range(7,13):
        train=[g for g in games if g['date'].startswith('2026-') and month-6<=g['month']<month]
        test=[g for g in games if g['date'].startswith('2026-') and g['month']==month]
        if len(set(g['month'] for g in train))!=6 or max(g['date'] for g in train)>=min(g['date'] for g in test):
            raise ValueError('Bad split')
        scores={}
        for name,idx in EXPERIMENTS.items():
            coef=fit(train,idx)
            scores[name]=[predict(g,coef,idx) for g in test]
        results[month]=(test,scores)
    def report(months):
        tt=[g for m in months for g in results[m][0]]
        dates=[g['date'] for g in tt]
        out={}
        for name in EXPERIMENTS:
            pp=[p for m in months for p in results[m][1][name]]
            z=np.array([metrics(p,g['y']) for p,g in zip(pp,tt,strict=True)])
            if name=="raw": raw=z
            if name=='base':
                base=z
                bp=pp
            out[name]=dict(means=z.mean(0).tolist(),ci=paired(z-base,dates),
                           changed=sum(int(a.argmax()!=b.argmax()) for a,b in zip(pp,bp)))
            if name=="adjusted": out[name]["ci_vs_raw"]=paired(z-raw,dates)
        x=np.vstack([g['x'] for g in tt])
        return dict(n=len(tt),starts=len(x),
                    available={k:int((x[:,s[0]]>0).sum()) for k,s in SLICES.items()},models=out)
    return dict(dev=report(range(7,12)),dec=report([12]),
        monthly={str(m):{k:v['means'] for k,v in report([m])['models'].items()} for m in range(7,13)})


if __name__=='__main__':
    if 'from camaro_heat_days import reviewed_heat' not in Path(__file__).with_name('camaro_individual.py').read_text():
        raise ValueError('Apply reviewed heat patch in an isolated research copy first')
    events()
    a,b=map(rows,sys.argv[1:])
    check(2025,a)
    check(2026,b)
    with threadpool_limits(limits=1):
        games=[g for g in features(a+b) if g['date'].startswith('2026-')]
        print(json.dumps(compare(enrich(a+b,games)),indent=2))
