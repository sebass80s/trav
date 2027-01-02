"""Private out-of-month leader training. No changes to within-race order."""
from collections import defaultdict
from pathlib import Path
import json
import sys
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits
from camaro_gait2y import (events, rows, check, features, IDX, fit, predict, racekey,
                           enrich, binary, design)
from camaro_interplay import extend, MODELS
from camaro_windows import paired


def split(games,m):
    train=[g for g in games if max(1,m-6)<=g['month']<m]
    test=[g for g in games if g['month']==m]
    if len(set(g['month'] for g in train))!=min(6,m-1) or max(g['date'] for g in train)>=min(g['date'] for g in test):
        raise ValueError('Bad chronology')
    return train,test


def leaders(records,games):
    events()
    enrich(records,games)
    games=[extend(g) for g in games]
    out={}
    for m in range(4,13):
        train,test=split(games,m)
        b=fit(train,IDX)
        volt=MODELS['volt']
        v=fit(train,volt)
        z=np.concatenate([g['status'] for g in train])
        known=np.isfinite(z)
        r,x=[np.vstack(a) for a in zip(*(design(g) for g in train))]
        s,t=[np.vstack(a) for a in zip(*(design(g) for g in test))]
        q=binary(r[known],z[known],s)
        direct=binary(x,np.concatenate([g['y'] for g in train]),t)
        pos=0
        for g in test:
            p=predict(g,b,IDX)
            i,j=np.argsort(-p)[:2]
            if p[i]-p[j]<=1e-12 or racekey(g) in out:
                raise ValueError('Ambiguous leader or duplicate')
            d=direct[pos:pos+len(p)]
            votes=int(d.argmax()==i)+int(predict(g,v,volt).argmax()==i)
            a=np.array([p[i],p[i]-p[j],q[pos+i],g['x'][i,46],g['x'][i,0],votes])
            out[racekey(g)]=(a,int(g['y'][i]>0),g['y'])
            pos+=len(p)
    return out


RULES=['base','gap','stability','full']


def meta(data):
    out={}
    params={}
    for m in range(7,13):
        train=[k for k in sorted(data) if m-3<=int(k[0][5:7])<m]
        test=[k for k in sorted(data) if int(k[0][5:7])==m]
        if len({k[0][:7] for k in train})!=3 or train[-1][0]>=test[0][0]:
            raise ValueError('Bad meta chronology')
        x,t=[np.vstack([data[k][0] for k in part]) for part in (train,test)]
        y=np.array([data[k][1] for k in train])
        scores=[t[:,0]]
        for width in (2,5,6):
            model=make_pipeline(StandardScaler(),LogisticRegression(C=1.,max_iter=500,tol=1e-8))
            model.fit(x[:,:width],y)
            scores.append(model.predict_proba(t[:,:width])[:,1])
        params[str(m)]=dict(n=len(train),weights=model[-1].coef_[0].tolist())
        for k,a in zip(test,np.column_stack(scores),strict=True):
            out[k]=(a,*data[k][1:])
    return out,params


def pick(scores,col):
    return sorted(range(len(scores)),key=lambda i:(-scores[i][col],-scores[i][0],i))[:2]


def report(cards):
    res={}
    dates=[d for d,c in cards]
    for j,rule in enumerate(RULES):
        vals=[]
        for date,card in cards:
            scores=[s for s,h,y in card]
            first,second=pick(scores,j)
            ref=pick(scores,0)
            a,b=card[first][1],card[second][1]
            vals.append([a,b,a*b,a+b,int(first!=ref[0]),int({first,second}!=set(ref))])
        x=np.array(vals)
        if j==0:
            baseline=x
        delta=x[:,2]-baseline[:,2]
        r=dict(zip(['first','second','both','total','first_changes','pair_changes'],x.sum(0).tolist()))
        r.update(gained=int(sum(delta>0)),lost=int(sum(delta<0)))
        if len(cards)>30:
            r['ci']=paired(x[:,[0,2,3]]-baseline[:,[0,2,3]],dates)
        res[rule]=r
    return dict(n=len(cards),rules=res)


def evaluate(records,out):
    active=defaultdict(list)
    for r in records:
        if not r['scratched']:
            active[racekey(r)].append(r)
    used=set()
    groups=defaultdict(list)
    for pool,n in [('v75',7),('v85',8)]:
        cards=json.loads(Path(__file__).with_name('camaro_'+pool+'_cards_20261229.json').read_text())
        for card in cards:
            day=card['date'],card['track']
            if day in used or len(set(card['races']))!=n or len(card['races'])!=n:
                raise ValueError('Bad round')
            used.add(day)
            field=[]
            for rid,w in zip(card['races'],card['winners'],strict=True):
                key=(*day,rid)
                starters=sorted(active[key],key=lambda r:r['number'])
                if [r['number'] for r in starters if r['place']==1]!=([w] if n==7 else w):
                    raise ValueError('Winner mismatch')
                np.testing.assert_array_equal(out[key][2]>0,[r['place']==1 for r in starters])
                field.append(out[key])
            groups[pool].append((day[0],field))
    days=defaultdict(list)
    for key in sorted(out):
        if key[:2] not in used:
            days[key[:2]].append(out[key])
    for (date,track),field in days.items():
        if len(field)>=7:
            groups['dec' if date.startswith('2026-12') else 'dev'].append((date,field[:7]))
    return {k:report(v) for k,v in groups.items()}


def run(records,data):
    out,params=meta(data)
    result=evaluate(records,out)
    ref=json.loads(Path(__file__).with_name('camaro_gait_singles_metrics_20270102.json').read_text())
    for k,item in ref.items():
        if result[k]['n']!=item['n'] or any(result[k]['rules']['base'][j]!=item['rules']['base'][j]
                                            for j in ('first','second','both')):
            raise ValueError('Baseline mismatch')
    return dict(groups=result,training=params)


if __name__=='__main__':
    if 'from camaro_heat_days import reviewed_heat' not in Path(__file__).with_name('camaro_individual.py').read_text():
        raise ValueError('Apply reviewed heat patch in an isolated research copy first')
    events()
    a,b=map(rows,sys.argv[1:])
    check(2025,a)
    check(2026,b)
    with threadpool_limits(limits=1):
        games=[g for g in features(a+b) if g['date'].startswith('2026-')]
        print(json.dumps(run(a+b,leaders(a+b,games)),indent=2))
