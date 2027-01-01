"""Private Axevalla diagnostics and calendar-forward factorial replay."""
import json
import re
import sys
from collections import defaultdict
from threadpoolctl import threadpool_limits
import numpy as np
from camaro_round import SIX, params, verify, digest, validate, load, rows
from camaro_windows import SETS, split, fit, paired, features, predict, coefficients
from camaro_freeze6 import NAMES
from iris_rank_replay import racekey, topk

KEYS = ['2c','2p','6c','6p']


def scores(p,y):
    return [topk(p,y,1), topk(p,y,3), 1-topk(p,y,8), -y@np.log(p)]


def diagnostic(games, history, doc):
    assert verify(doc)=='8accbe52fc72bb31964947bf2fed3ca0439d6e26f84248fda72acf36e089bbab'
    assert digest(history)==doc['history_sha256']
    names=defaultdict(list)
    for r in sorted(history,key=lambda r:(*racekey(r),r['number'])):
        if not r['scratched']:
            names[racekey(r)].append(r['horse_name_raw'])
    sample=[g for g in games if g['date']<=doc['history_through']]
    ax=[g for g in games if g['date']==doc['card']['date']]
    groups=defaultdict(list)
    coverage=defaultdict(list)
    cases=[]
    for month in range(9,13):
        b={}
        for key in KEYS:
            train,test=split(sample,month,int(key[0]))
            b[key]=fit(train,SETS[key[1]])
        if month==12:
            for k,weights in [('2c',coefficients()),
                              ('6p',params('camaro_6m_frozen_20261229.json',SIX)['coefficients'])]:
                np.testing.assert_allclose(b[k],weights,atol=1e-8)
                b[k]=np.asarray(weights)
            for g,r in zip(ax,doc['races'],strict=True):
                field=sorted(r['field'],key=lambda x:x['number'])
                p={k:predict(g,b[k],SETS[k[1]]) for k in KEYS}
                for k,m in [('2c','Converted'),('6p','6M')]:
                    np.testing.assert_allclose(p[k],[e[m] for e in field],rtol=0,atol=1e-10)
                if r['race'] not in (7,8,11):
                    continue
                i=next(i for i,e in enumerate(field) if e['number']=={7:9,8:11,11:7}[r['race']])
                j=int(np.argmax(p['6p']))
                z=g['x'][:,SETS['p']]
                def contrast(beta):
                    v=(z[i]-z[j])*beta
                    return {NAMES[t]:round(float(v[t]),5) for t in np.argsort(-abs(v))[:8]}
                cases.append(dict(leg=r['race']-4, support=g['support'][i].tolist(),
                    rank={k:int(1+sum(v>v[i]+1e-12)) for k,v in p.items()},
                    points={k:round(float(v[i]*100),3) for k,v in p.items()},
                    gap_to_fourth=round(float(100*(sorted(p['6p'])[-4]-p['6p'][i])),3),
                    vs_top=contrast(b['6p']),window_change=contrast(b['6p']-b['2p']),
                    direct_profile=float((z[i,-6:]-z[j,-6:])@b['6p'][-6:])))
        for g in test:
            y=g['y']
            p={k:predict(g,b[k],SETS[k[1]]) for k in KEYS}
            a=np.array([scores(v,y) for v in p.values()])
            h=g['x'][:,25]
            tags=['all']
            if g['method']=='volt':
                tags.append('level' if not h.max() else '20' if h.max()==1 else '40plus')
                if h.max():
                    tags.append('handicap')
            elif g['method']=='auto':
                tags.append('auto')
            if len(y)>=12:
                tags.append('large')
            period='dev' if month<12 else 'dec'
            for tag in tags:
                groups[period+'_'+tag].append((g['date'],a))
            nn=names[(g['date'],g['track'],g['race'])]
            assert len(nn)==len(y)
            foreign=np.array([bool(re.search(r'\([A-Z]{2,3}\)$',n)) for n in nn])
            cold=g['x'][:,0]==0
            direct=g['support'][:,0]
            conv=g['support'][:,1]
            for tag,mask in [('zero',cold),('zero_suffix',cold&foreign),('zero_other',cold&~foreign),
                             ('converted_only',(direct==0)&(conv>=3)),('direct3',direct>=3),
                             ('back',h>0)]:
                if mask.any():
                    coverage[period+'_'+tag].append([mask.sum(),y[mask].sum(),p['6p'][mask].sum(),
                        sum(y[i] for i in np.flatnonzero(mask) if sum(p['6p']>p['6p'][i]+1e-12)>=8)])
    summary={}
    for tag,values in groups.items():
        days,arr=zip(*values)
        x=np.stack(arr)
        summary[tag]=dict(n=len(x),means=x.mean(axis=0).tolist(),
            profile_ci=paired(x[:,3]-x[:,2],days),window_ci=paired(x[:,3]-x[:,1],days))
    return dict(models=KEYS,metrics=['top1','top3','rank9plus','logloss'],cases=cases,groups=summary,
                coverage={k:np.sum(v,axis=0).tolist() for k,v in coverage.items()})


def sensitivity(games,doc):
    # Post-hoc refits. Keep the 6-month window, varying only omitted columns.
    drop=[[],['trend_known'],['driver_coverage','trainer_coverage']]
    groups=defaultdict(list)
    cases={}
    for month in range(9,13):
        train,test=split(games,month,6)
        fits=[]
        for omit in drop:
            idx=[j for j,n in zip(SETS['p'],NAMES,strict=True) if n not in omit]
            fits.append((fit(train,idx),idx))
        for g in test:
            ps=[predict(g,*f) for f in fits]
            if g['date']=='2026-12-31':
                if g['race'] in (7,8,11):
                    r=next(r for r in doc['races'] if r['race']==g['race'])
                    nums=sorted(e['number'] for e in r['field'])
                    i=nums.index({7:9,8:11,11:7}[g['race']])
                    cases[g['race']-4]=[(int(1+sum(p>p[i]+1e-12)),float(p[i])) for p in ps]
                continue
            tag='dec' if month==12 else 'dev'
            a=np.array([scores(p,g['y']) for p in ps])
            groups[tag].append((g['date'],a))
            if g['x'][:,25].max()>0:
                groups[tag+'_volt'].append((g['date'],a))
    out={}
    for k,v in groups.items():
        days,arr=zip(*v)
        x=np.stack(arr)
        out[k]=dict(n=len(x),means=x.mean(axis=0).tolist(),
                    ci=[paired(x[:,i]-x[:,0],days) for i in [1,2]])
    return dict(cases=cases,groups=out)


if __name__=='__main__':
    history=rows(sys.argv[1])
    doc=load(sys.argv[2])
    with threadpool_limits(limits=1):
        games=features(history+validate(doc['card']))
        out=diagnostic(games,history,doc)
        out['sensitivity']=sensitivity(games,doc)
        print(json.dumps(out,indent=2))
