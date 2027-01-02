"""Private replay and aggregate diagnostics of seasonal stability."""
from collections import defaultdict, Counter
from itertools import groupby
from pathlib import Path
import sys
import json
import numpy as np
from threadpoolctl import threadpool_limits
from camaro_boost import (events,rows,check,features,IDX,fit,predict,metrics,racekey,
                          paired,models,expand,design,normalize)
import camaro_heat_days as heats


def forecast(games,year,months=range(7,13)):
    out={}
    for m in months:
        train=[g for g in games if g['date'].startswith(str(year)) and m-6<=g['month']<m]
        test=[g for g in games if g['date'].startswith(str(year)) and g['month']==m
              and (m<12 or int(g['date'][-2:])<=27)]
        if len(set(g['month'] for g in train))!=6 or max(g['date'] for g in train)>=min(g['date'] for g in test):
            raise ValueError('Bad chronology')
        b=fit(train,IDX)
        x,y,w=expand(np.vstack([design(g) for g in train]),np.concatenate([g['y'] for g in train]))
        model=models()['cat']
        model.fit(x,y,sample_weight=w)
        a=model.predict_proba(np.vstack([design(g) for g in test]))[:,1]
        pos=0
        out[m]=[]
        for g in test:
            end=pos+len(g['x'])
            out[m].append((g,dict(base=predict(g,b,IDX),cat=normalize(a[pos:end]))))
            pos=end
    return out


def balance(prev):
    if prev=='Skor runt om':
        return 'shod'
    if prev and prev.startswith('Barfota'):
        return 'bare'
    return 'unknown'


def annotate(records,z):
    games={racekey(g):(g,p) for block in z.values() for g,p in block}
    active=sorted((r for r in records if not r['scratched']),key=lambda r:(*racekey(r),r['number']))
    last={}
    blocked=set()
    out=[]
    for stamp,group in groupby(active,lambda r:r['date']):
        today=list(group)
        for h,n in Counter(r['horse_name_raw'] for r in today).items():
            if n>1 and not heats.reviewed_heat(today,h):
                blocked.add(h)
        for key,field in groupby(today,racekey):
            if key not in games:
                continue
            g,p=games.pop(key)
            f=list(field)
            y=np.array([r['place']==1 for r in f],float)
            np.testing.assert_array_equal(g['y'],y/y.sum())
            a,b=[p[k].argmax() for k in ('base','cat')]
            def shoe(i):
                name=f[i]['horse_name_raw']
                return balance(last.get(name)) if name not in blocked else 'unknown'
            def compare(j):
                return 'cat' if g['x'][b,j]>g['x'][a,j] else 'base' if g['x'][b,j]<g['x'][a,j] else 'tie'
            d=min(r['distance_m'] for r in f)
            out.append(dict(date=stamp,track=key[1],key=key,method=g['method'] or 'unknown',
                distance='short' if d<1900 else 'mid' if d<2400 else 'long',
                size='small' if len(f)<9 else 'medium' if len(f)<12 else 'large',
                n=len(f),shod=sum(balance(r['shoes'])=='shod' for r in f),disagree=a!=b,
                shoe=shoe(a)+'_'+shoe(b),trend=compare(32),
                rest='_'.join(str(int(g['x'][i,30]>=np.log1p(60)/5)) for i in (a,b)),
                scores=np.array([metrics(p[k],g['y']) for k in ('base','cat')])))
        for r in today:
            last[r['horse_name_raw']]=r['shoes']
    if games:
        raise ValueError('Missing field')
    return out


def split_by(data,cols):
    groups=defaultdict(list)
    for r in data:
        groups[tuple(r[c] for c in cols)].append(r)
    return groups


def summary(data):
    a=np.array([r['scores'] for r in data])
    return [len(a),*a[:,:,0].sum(0).tolist(),float((a[:,1,0]-a[:,0,0]).sum())]


def mix(dev,dec,cols):
    before,after=[split_by(v,cols) for v in (dev,dec)]
    pairs=[(summary(before[k]),summary(v)) for k,v in after.items() if k in before]
    n=sum(b[0] for a,b in pairs)
    return [n,sum(a[3]*b[0]/a[0] for a,b in pairs),sum(b[3] for a,b in pairs)]


def report(data):
    dev=[r for r in data if r['date'][5:7]!='12']
    dec=[r for r in data if r['date'][5:7]=='12']
    out={}
    for name,v in [('dev',dev),('dec',dec)]:
        a=np.array([r['scores'] for r in v])
        out[name]=dict(counts=summary(v),means=a.mean(0).tolist(),
            ci=paired(a[:,1]-a[:,0],[r['date'] for r in v]),starts=sum(r['n'] for r in v),
            shod=sum(r['shod'] for r in v))
    out['mix']={'+'.join(cols):mix(dev,dec,cols) for cols in
                [('track',),('method','distance','size'),('track','method','distance','size')]}
    out['groups']={}
    for c in ('track','date','distance','size','method','shoe','trend','rest'):
        sub=[r for r in dec if r['disagree']] if c in ('shoe','trend','rest') else dec
        out['groups'][c]={k[0]:summary(v) for k,v in split_by(sub,[c]).items()}
    return out


def analyze(records,z25,z26):
    events()
    out={str(y):report(annotate(records,z)) for y,z in [(2025,z25),(2026,z26)]}
    ref=json.loads(Path(__file__).with_name('camaro_boost_metrics_20270102.json').read_text())
    for k in ('dev','dec'):
        for i,m in enumerate(('base','cat')):
            np.testing.assert_allclose(out['2026'][k]['means'][i],ref[k]['models'][m]['means'],atol=1e-10,rtol=0)
    cards=json.loads(Path(__file__).with_name('camaro_v75_cards_20261229.json').read_text())
    keys={(c['date'],c['track'],r) for c in cards for r in c['races']}
    subset=[(g,p) for g,p in z26[12] if racekey(g) not in keys]
    out['2026']['without_v75']=summary([dict(scores=np.array([metrics(p[m],g['y']) for m in ('base','cat')])) for g,p in subset])
    return out


def short_history(games):
    z=forecast(games,2026,[12])[12]
    a=np.array([[metrics(p[k],g['y']) for k in ('base','cat')] for g,p in z])
    return dict(n=len(z),means=a.mean(0).tolist(),ci=paired(a[:,1]-a[:,0],[g['date'] for g,p in z]))


if __name__=='__main__':
    if 'from camaro_heat_days import reviewed_heat' not in Path(__file__).with_name('camaro_individual.py').read_text():
        raise ValueError('Apply reviewed heat patch in an isolated research copy first')
    events()
    a,b=map(rows,sys.argv[1:])
    check(2025,a)
    check(2026,b)
    with threadpool_limits(limits=1,user_api='blas'):
        games=features(a+b)
        out=analyze(a+b,forecast(games,2025),forecast(games,2026))
        out['short2026']=short_history(features(b))
        print(json.dumps(out,indent=2))
