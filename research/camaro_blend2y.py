"""Aggregate replay of predeclared blends and leader agreement."""
from pathlib import Path
import json
import sys
import numpy as np
from threadpoolctl import threadpool_limits
from camaro_boost import events, rows, check, features, replay, racekey, metrics, paired


def blends(p):
    a,b=p['base'],p['cat']
    for v in (a,b):
        if not np.isclose(v.sum(),1) or not np.all(v>0):
            raise ValueError('Bad probabilities')
    return {'base':a,**{f'cat{w}':((100-w)*a+w*b)/100 for w in (25,50,75)},'cat':b}


def contrast(v):
    # replicate, probability band, disagreement/agreement, count/hits/prediction
    n,h,p=np.moveaxis(v,-1,0)
    w=n[...,0]*n[...,1]/np.maximum(1,n.sum(-1))
    def diff(a):
        means=a/np.maximum(1,n)
        return (w*(means[...,1]-means[...,0])).sum(1)/w.sum(1)
    return np.column_stack([diff(h),diff(h-p)])


def report(data,interval=True):
    dates=[g['date'] for g,p in data]
    days,inv=np.unique(dates,return_inverse=True)
    daily=np.zeros((len(days),20,2,4))
    scores={}
    for k in data[0][1]:
        z=np.array([metrics(p[k],g['y']) for g,p in data])
        if k=='base':
            base=z
        scores[k]=dict(means=z.mean(0).tolist(),
                       changed=sum(int(p[k].argmax()!=p['base'].argmax()) for g,p in data))
        if interval:
            scores[k]['ci']=paired(z-base,dates)
    for d,(g,p) in zip(inv,data):
        i,j=(int(p[k].argmax()) for k in ('base','cat'))
        a=p['base'][i]
        daily[d,min(19,int(a*20)),int(i==j)]+=[1,g['y'][i],a,g['y'][j]]
    totals=daily.sum(0)
    out=dict(n=len(data),models=scores,groups=totals.sum(0).tolist())
    if interval:
        draws=np.random.default_rng(20270102).multinomial(len(days),np.ones(len(days))/len(days),size=3000)
        boot=(draws@daily.reshape(len(days),-1)).reshape(-1,20,2,4)
        out['bands']=totals.tolist()
        out['matched']=contrast(totals[None,:,:,:3])[0].tolist()
        out['matched_ci']=np.quantile(contrast(boot[:,:,:,:3]),[.025,.975],axis=0).T.tolist()
    return out


def pick(fields,rule):
    k='base' if rule=='agreement' else rule
    rank=[int(p[k].argmax()) for p in fields]
    s=[p[k][i] for p,i in zip(fields,rank)]
    left=sorted(range(len(s)),key=lambda i:-s[i])
    selected=[]
    for _ in range(2):
        j=left[0]
        if rule=='agreement':
            j=next((i for i in left if s[j]-s[i]<=.03+1e-12 and
                    rank[i]==fields[i]['cat'].argmax()),j)
        selected.append((j,rank[j]))
        left.remove(j)
    return selected


def cards(pool,index):
    source=json.loads(Path(__file__).with_name(f'camaro_{pool}_cards_20261229.json').read_text())
    rounds=[]
    for c in source:
        card=[index[c['date'],c['track'],i] for i in c['races']]
        if len(card)!=(7 if pool=='v75' else 8):
            raise ValueError('Bad card')
        rounds.append(card)
    result=report(sum(rounds,[]),False)
    result['singles']={}
    for rule in [*result['models'],'agreement']:
        counts=[]
        for card in rounds:
            fields=[p for g,p in card]
            choices=pick(fields,rule)
            a,b=[int(card[i][0]['y'][h]>0) for i,h in choices]
            counts.append([a,b,a*b,int(set(choices)!=set(pick(fields,'base')))])
        result['singles'][rule]=np.sum(counts,axis=0).tolist()
    return result


def run(z):
    sets={}
    for m in range(7,13):
        for g,p in z[m]:
            key=racekey(g)
            if key in sets or g['month']!=m:
                raise ValueError('Duplicate or month mismatch')
            q=blends(p)
            if any(np.sum(abs(v-v.max())<=1e-12)!=1 for v in q.values()):
                raise ValueError('Ambiguous leader')
            sets[key]=(g,q)
    data=list(sets.values())
    parts={m:[r for r in data if r[0]['month']==m] for m in range(7,13)}
    out=dict(total=report(data),dev=report(sum([parts[m] for m in range(7,12)],[])),
             dec=report(parts[12]),v75=cards('v75',sets),v85=cards('v85',sets),
             monthly={str(m):report(a,False) for m,a in parts.items()})
    ref=json.loads(Path(__file__).with_name('camaro_boost_metrics_20270102.json').read_text())
    for k in ('dev','dec','v75'):
        for name in ('base','cat'):
            np.testing.assert_allclose(out[k]['models'][name]['means'],ref[k]['models'][name]['means'],
                                       atol=1e-10,rtol=0)
    old=json.loads(Path(__file__).with_name('camaro_gait_singles_metrics_20270102.json').read_text())
    for k in ('v75','v85'):
        if out[k]['singles']['base'][:3]!=[old[k]['rules']['base'][j] for j in ('first','second','both')]:
            raise ValueError('Card mismatch')
    return out


if __name__=='__main__':
    if 'from camaro_heat_days import reviewed_heat' not in Path(__file__).with_name('camaro_individual.py').read_text():
        raise ValueError('Apply reviewed heat patch in an isolated research copy first')
    events()
    a,b=map(rows,sys.argv[1:])
    check(2025,a)
    check(2026,b)
    with threadpool_limits(limits=1,user_api='blas'):
        games=[g for g in features(a+b) if g['date'].startswith('2026-')]
        print(json.dumps(run(replay(games)),indent=2))
