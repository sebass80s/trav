"""Chronological speed trajectories. Only aggregate outputs are publishable."""
from collections import Counter, defaultdict
from datetime import date
from itertools import groupby, combinations
import json
from pathlib import Path
from statistics import median
import sys
import numpy as np
from threadpoolctl import threadpool_limits
from camaro_2y import events, rows, check, features, IDX, fit, predict, metrics, racekey, heats, WIDTH
from camaro_capacity import band
from camaro_windows import paired

COLS={'base':IDX,'curve':IDX+list(range(WIDTH,WIDTH+6)),
      'hidden':IDX+list(range(WIDTH,WIDTH+8))}


def clip(x):
    return min(2.,max(-2.,x))


def curve(history,day):
    h=[r for r in history if 0<day-r[0]<=180]
    timed=[r for r in h if r[1] and r[2] is not None][-8:]
    if len(timed)<4:
        return [0.]*8
    rates,relative,early,late=[],[],[],[]
    mid=(timed[0][0]+timed[-1][0])/2
    for a,b in combinations(timed,2):
        dt=b[0]-a[0]
        if a[1]!=b[1] or dt<7:
            continue
        rate=clip((a[2]-b[2])*30/dt)
        rates.append(rate)
        (early if (a[0]+b[0])/2<mid else late).append(rate)
        if a[3] is not None and b[3] is not None:
            relative.append(clip((b[3]-a[3])*30/dt))
    if len(rates)<3:
        return [0.]*8
    slope=median(rates)
    w=len(rates)/(len(rates)+6)
    rel=len(relative)>=3
    acc=min(len(early),len(late))>=2
    hidden=slope>=.25 and not any(r[4] for r in h[-3:])
    return [w,w*slope,float(rel),w*median(relative) if rel else 0.,
            float(acc),w*clip(median(late)-median(early)) if acc else 0.,
            float(hidden),w*slope if hidden else 0.]


def weak(history,day):
    h=[r for r in history if 0<day-r[0]<=180]
    return len(h)>=3 and not any(r[4] for r in h[-3:])


def enrich(records,games):
    events()
    hist=defaultdict(list)
    blocked=set()
    active=sorted((r for r in records if not r['scratched']),key=lambda r:(*racekey(r),r['number']))
    it=iter(games)
    for stamp,group in groupby(active,lambda r:r['date']):
        today=list(group)
        day=date.fromisoformat(stamp).toordinal()
        for name,n in Counter(r['horse_name_raw'] for r in today).items():
            if n>1 and not heats.reviewed_heat(today,name):
                blocked.add(name)
                hist.pop(name,None)
        pending=[]
        for key,field in groupby(today,racekey):
            f=list(field)
            y=np.array([r['place']==1 for r in f],float)
            if len(f)<2 or not y.sum():
                continue
            g=next(it)
            if racekey(g)!=key or g['x'].shape!=(len(f),WIDTH):
                raise ValueError('Alignment error')
            np.testing.assert_array_equal(g['y'],y/y.sum())
            clean=[r['km_seconds'] if r['gallop'] is False else None for r in f]
            times=defaultdict(list)
            for r,t in zip(f,clean):
                if t is not None:
                    times[r['distance_m']].append(t)
            xx,changes=[],[]
            for r,t in zip(f,clean):
                name=r['horse_name_raw']
                h=hist[name]
                xx.append(curve(h,day))
                cond=band(g['method'],r['distance_m'])
                prev=next((v[2] for v in reversed(h) if cond and v[1]==cond and v[2] is not None
                           and day-v[0]<=180),None)
                changes.append(prev-t if prev is not None and t is not None else np.nan)
                cohort=times[r['distance_m']]
                rel=median(cohort)-t if t is not None and len(cohort)>=3 else None
                if name not in blocked:
                    pending.append((name,(day,cond,t,rel,r['place'] in (1,2,3))))
            g['x']=np.column_stack((g['x'],xx))
            g['observed_change']=np.array(changes)
            g['weak']=np.array([weak(hist[r['horse_name_raw']],day) for r in f])
        for name,record in pending:
            hist[name].append(record)
    if next(it,None) is not None:
        raise ValueError('Unused game')
    return games


def replay(games,year):
    result=[]
    for m in range(7,13):
        train=[g for g in games if g['date'].startswith(str(year)) and m-6<=g['month']<m]
        test=[g for g in games if g['date'].startswith(str(year)) and g['month']==m
              and (m<12 or int(g['date'][-2:])<=27)]
        if len(set(g['month'] for g in train))!=6 or max(g['date'] for g in train)>=min(g['date'] for g in test):
            raise ValueError('Bad chronology')
        coefs={k:fit(train,idx) for k,idx in COLS.items()}
        for g in test:
            result.append((g,{k:predict(g,coefs[k],idx) for k,idx in COLS.items()}))
    return result


def report(data,interval=True):
    dates=[g['date'] for g,p in data]
    out={}
    scores={k:np.array([metrics(p[k],g['y']) for g,p in data]) for k in COLS}
    for k,z in scores.items():
        out[k]=dict(means=z.mean(0).tolist(),wins=float(z[:,0].sum()),
                    changed=sum(int(p[k].argmax()!=p['base'].argmax()) for g,p in data))
        if interval and k!='base':
            out[k]['ci']=paired(z-scores['base'],dates)
    if interval:
        out['hidden']['vs_curve']=paired(scores['hidden']-scores['curve'],dates)
    x=np.vstack([g['x'][:,WIDTH:] for g,p in data])
    y=np.concatenate([g['y'] for g,p in data])
    p=np.concatenate([p['base'] for g,p in data])
    changes=np.concatenate([g['observed_change'] for g,p in data])
    dt=np.repeat(dates,[len(g['y']) for g,p in data])
    hidden=x[:,6]>0
    known=hidden&np.isfinite(changes)
    group=dict(n=int(hidden.sum()),wins=float(y[hidden].sum()),expected=float(p[hidden].sum()),
               comparable=int(known.sum()),faster=int((changes[known]>0).sum()),
               median_gain=float(np.median(changes[known])) if known.any() else None)
    if interval and hidden.any():
        group['residual_ci']=paired((y-p)[hidden,None],dt[hidden])[0]
    control=(x[:,0]>0)&(x[:,6]==0)&np.concatenate([g['weak'] for g,p in data])
    subset=control&np.isfinite(changes)
    group['control']=dict(n=int(control.sum()),comparable=int(subset.sum()),
        faster=int((changes[subset]>0).sum()),median_gain=float(np.median(changes[subset])) if subset.any() else None)
    return dict(n=len(data),starts=len(x),covered=int((x[:,0]>0).sum()),models=out,hidden=group)


def analyze(data,year):
    out=dict(total=report(data))
    ref=json.loads(Path(__file__).with_name('camaro_winter_metrics_20270102.json').read_text())[str(year)]
    for key in ('dev','dec'):
        r=report([a for a in data if (a[0]['month']==12)==(key=='dec')],False)
        np.testing.assert_allclose(r['models']['base']['means'],ref[key]['means'][0],atol=1e-10,rtol=0)
        out[key]=r
    out['monthly']={str(m):report([r for r in data if r[0]['month']==m],False) for m in range(7,13)}
    if year==2026:
        cards=json.loads(Path(__file__).with_name('camaro_v75_cards_20261229.json').read_text())
        keys={(c['date'],c['track'],n) for c in cards for n in c['races']}
        subset=[r for r in data if racekey(r[0]) in keys]
        if len(subset)!=56:
            raise ValueError('V75 mismatch')
        out['v75']=report(subset,False)
    return out


if __name__=='__main__':
    if 'from camaro_heat_days import reviewed_heat' not in Path(__file__).with_name('camaro_individual.py').read_text():
        raise ValueError('Apply reviewed heat patch in an isolated research copy first')
    events()
    a,b=map(rows,sys.argv[1:])
    check(2025,a)
    check(2026,b)
    with threadpool_limits(limits=1):
        games=enrich(a+b,features(a+b))
        print(json.dumps({str(y):analyze(replay(games,y),y) for y in (2025,2026)},indent=2))
