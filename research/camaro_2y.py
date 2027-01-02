"""Chronological conditional performance profiles. All outputs except aggregate scores stay private."""
from collections import defaultdict, Counter
from datetime import date
from itertools import groupby
from statistics import median
import json
import sys
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
from camaro_capacity import band
from camaro_history_span import check, features, rows
from camaro_individual import PROFILE
from camaro_freeze6 import IDX, NAMES
from camaro_windows import paired
from iris_rank_replay import racekey, fit, predict, metrics
import camaro_heat_days as heats

BLOCKS=['track','conditions','joint','season','return','year','conversion']
WIDTH=PROFILE[-1]+1
SLICES={k:list(range(WIDTH+4*i,WIDTH+4*i+4)) for i,k in enumerate(BLOCKS)}
EXPERIMENTS={'base':IDX,**{k:IDX+v for k,v in SLICES.items()},
             'all':IDX+sum(SLICES.values(),[])}


def contrast(h,sub):
    """Sample size, then differences in normalized finish, win surplus and speed."""
    if not sub:
        return [0.]*4
    result=[len(sub)/(len(sub)+4)]
    for j in (5,6,7):
        a=[r[j] for r in sub if r[j] is not None]
        if a:
            b=[r[j] for r in h if r[j] is not None]
            result.append((sum(a)/len(a)-sum(b)/len(b))*len(a)/(len(a)+4))
        else:
            result.append(0.)
    return result


def profile(h,day,track,cond,winter,year):
    returning=bool(h and day-h[-1][0]>=60)
    match=[r for r in h if r[1]==track]
    same=[r for r in h if cond and r[2]==cond]
    recent=[r for r in h if r[4]==year]
    prev=[r for r in h if r[4]==year-1]
    return (contrast(h,match)+contrast(h,same)+
            contrast(h,[r for r in match if cond and r[2]==cond])+
            contrast(h,[r for r in h if r[3]==winter])+
            ([1.]+contrast(h,[r for r in h if r[8]])[1:] if returning else [0.]*4)+
            (contrast(recent+prev,recent) if prev else [0.]*4))


def enrich(records,games):
    history=defaultdict(list)
    blocked=set()
    active=sorted((r for r in records if not r['scratched']),key=lambda r:(*racekey(r),r['number']))
    it=iter(games)
    for stamp,group in groupby(active,lambda r:r['date']):
        today=list(group)
        dt=date.fromisoformat(stamp)
        day=dt.toordinal()
        winter=dt.month in (12,1,2)
        for n,count in Counter(r['horse_name_raw'] for r in today).items():
            if count>1 and not heats.reviewed_heat(today,n):
                blocked.add(n)
                history.pop(n,None)
        pending=[]
        for key,group2 in groupby(today,racekey):
            field=list(group2)
            n=len(field)
            winners=sum(r['place']==1 for r in field)
            if n<2 or not winners:
                continue
            g=None
            if dt.year>=2026:
                g=next(it)
                if racekey(g)!=key or g['x'].shape!=(n,WIDTH):
                    raise ValueError('Field or feature order mismatch')
                np.testing.assert_array_equal(g['y'],[float(r['place']==1)/winners for r in field])
            cohort=defaultdict(list)
            for r in field:
                if r['km_seconds'] is not None and r['gallop'] is False:
                    cohort[r['distance_m']].append(r['km_seconds'])
            xx=[]
            for i,r in enumerate(field):
                name=r['horse_name_raw']
                h=history[name]
                cond=band(r['race_method_inferred'],r['distance_m'])
                if g is not None:
                    v=profile(h,day,r['track'],cond,winter,dt.year)
                    direct,total=map(int,g['support'][i,:2])
                    share=direct/total if total else 0.
                    xx.append(v+[share]+[share*g['x'][i,j] for j in (PROFILE[0],PROFILE[3],PROFILE[4])])
                if name in blocked:
                    continue
                rank=r['place'] if isinstance(r['place'],int) and r['place']>0 else n
                km=r['km_seconds']
                times=cohort[r['distance_m']]
                speed=None
                if r['gallop'] is False and km is not None and len(times)>=3:
                    speed=max(-4.,min(4.,median(times)-km))
                pending.append((name,(day,r['track'],cond,winter,dt.year,(n-rank)/(n-1),
                                (r['place']==1)/winners-1/n,speed,bool(h and day-h[-1][0]>=60))))
            if g is not None:
                g['x']=np.column_stack((g['x'],xx))
        for name,record in pending:
            history[name].append(record)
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
            if name=='base':
                base=z
                bp=pp
            out[name]=dict(means=z.mean(0).tolist(),ci=paired(z-base,dates),
                           changed=sum(int(a.argmax()!=b.argmax()) for a,b in zip(pp,bp)))
        x=np.vstack([g['x'] for g in tt])
        return dict(n=len(tt),starts=len(x),track2=int((x[:,WIDTH]>=2/6).sum()),
                    available={k:int((x[:,s[0]]>0).sum()) for k,s in SLICES.items()},models=out)
    return dict(dev=report(range(7,12)),dec=report([12]),
        monthly={str(m):{k:v['means'] for k,v in report([m])['models'].items()} for m in range(7,13)})


def events():
    data=json.loads(Path(__file__).with_name('camaro_heat_days_2025.json').read_text())
    heats.EVENTS.update({(e['date'],e['track']):e for e in data})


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
