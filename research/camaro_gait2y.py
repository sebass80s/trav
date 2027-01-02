"""Private 2Y replay of gait risk and conditional win probabilities."""
from collections import Counter, defaultdict
from itertools import groupby
import json
from pathlib import Path
import sys
import numpy as np
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits
from camaro_2y import events, rows, check, features, IDX, fit, predict, metrics, racekey, heats
from camaro_windows import paired


def enrich(records,games):
    hist=defaultdict(lambda:np.zeros(4))
    it=iter(games)
    blocked=set()
    active=sorted((r for r in records if not r['scratched']),key=lambda r:(*racekey(r),r['number']))
    for stamp,group in groupby(active,lambda r:r['date']):
        today=list(group)
        for name,n in Counter(r['horse_name_raw'] for r in today).items():
            if n>1 and not heats.reviewed_heat(today,name):
                blocked.add(name)
        pending=[]
        for key,field in groupby(today,racekey):
            f=list(field)
            n=len(f)
            w=sum(r['place']==1 for r in f)
            if n<2 or not w:
                continue
            extra=[]
            for r in f:
                h,d=r['horse_name_raw'],r.get('driver')
                keys=[('driver',d) if d else None,('pair',h,d) if d and h not in blocked else None,
                      ('horse',h) if h not in blocked else None]
                a=[]
                for k,s in zip(keys[:2],[50,10]):
                    total,g,_,_=hist[k]
                    a.extend([(g+.2*s)/(total+s),total/(total+s)])
                total,g,finish,win=hist[keys[2]]
                clean=total-g
                extra.append(a+[finish/(clean+3),win/(clean+3),clean/(clean+3)])
                if r['gallop'] is None:
                    continue
                rank=r['place'] if isinstance(r['place'],int) and r['place']>0 else n
                ok=not r['gallop']
                delta=np.array([1,int(r['gallop']),ok*((n-rank)/(n-1)-.5),
                                ok*((r['place']==1)/w-1/n)])
                pending.extend((k,delta) for k in keys if k is not None)
            if stamp>='2026-01-01':
                game=next(it)
                if racekey(game)!=key:
                    raise ValueError('Misaligned race')
                np.testing.assert_array_equal(game['y'],[(r['place']==1)/w for r in f])
                np.testing.assert_array_equal(game['status'],np.array([r['gallop'] for r in f],float))
                game['extra']=np.array(extra)
        for k,delta in pending:
            hist[k]+=delta
    if next(it,None) is not None:
        raise ValueError('Extra race')
    return games


def design(g):
    x=g['x'][:,IDX]
    e=g['extra']
    base=np.column_stack([x-x.mean(0),np.full(len(x),np.log(len(x)))])
    clean=e[:,4:]
    return np.column_stack([g['context'],e[:,:4]]),np.column_stack([base,clean-clean.mean(0)])


def binary(x,y,t):
    # Split fractional dead-heat outcomes into weighted positive and negative rows.
    a,b=y>0,y<1
    model=LogisticRegression(C=1.,max_iter=1000,tol=1e-8)
    model.fit(np.vstack([x[a],x[b]]),np.r_[np.ones(a.sum()),np.zeros(b.sum())],
              sample_weight=np.r_[y[a],1-y[b]])
    if model.n_iter_[0]>=1000:
        raise ValueError('No convergence')
    return model.predict_proba(t)[:,1]


def mix(q,c,g):
    v=(1-q)*c+q*g
    return v/v.sum()


def fold(train,test):
    if max(g['date'] for g in train)>=min(g['date'] for g in test):
        raise ValueError('Time overlap')
    b=fit(train,IDX)
    def stack(gs):
        return [np.vstack(v) for v in zip(*(design(g) for g in gs))]
    r,x=stack(train)
    s,t=stack(test)
    z=np.concatenate([g['status'] for g in train])
    y=np.concatenate([g['y'] for g in train])
    q=np.column_stack([binary(r[np.isfinite(z),:j],z[np.isfinite(z)],s[:,:j]) for j in (2,35,39)])
    direct=binary(x,y,t)
    c=binary(x[z==0,:-3],y[z==0],t[:,:-3])
    ext=binary(x[z==0],y[z==0],t)
    gal=binary(x[z==1],y[z==1],t)
    pos=0
    for g in test:
        i=slice(pos,pos+len(g['y']))
        pos=i.stop
        pp=dict(base=predict(g,b,IDX),direct=direct[i]/direct[i].sum(),
                split=mix(q[i,2],c[i],gal[i]),full=mix(q[i,2],ext[i],gal[i]))
        yield g,pp,q[i],np.column_stack([c[i],ext[i]])


def report(data):
    dates=[g['date'] for g,*_ in data]
    out={}
    for name in data[0][1]:
        a=np.array([metrics(p[name],g['y']) for g,p,*_ in data])
        if name=='base':
            base=a
        out[name]=dict(means=a.mean(0).tolist(),ci=paired(a-base,dates),
                       changed=sum(int(p[name].argmax()!=p['base'].argmax()) for g,p,*_ in data))
    z=np.concatenate([g['status'] for g,*_ in data])
    y=np.concatenate([g['y'] for g,*_ in data])
    dt=np.repeat(dates,[len(g['y']) for g,*_ in data])
    q=np.vstack([q for _,_,q,_ in data])
    c=np.vstack([c for _,_,_,c in data])
    def score(p,target,mask):
        err=(p[mask]-target[mask,None])**2
        return dict(n=len(err),brier=err.mean(0).tolist(),
                    ci_last_diff=paired(err[:,[-1]]-err[:,[-2]],dt[mask])[0])
    idx=np.cumsum([0]+[len(g['y']) for g,*_ in data[:-1]])+np.array([p['base'].argmax() for _,p,*_ in data])
    bins=[]
    for lo,hi in [(0,.1),(.1,.2),(.2,.3),(.3,1.01)]:
        i=idx[(q[idx,2]>=lo)&(q[idx,2]<hi)]
        j=i[np.isfinite(z[i])]
        bins.append([len(i),float(y[i].sum()),len(j),float(z[j].sum()),float(q[j,2].sum())])
    return dict(n=len(data),starts=len(z),models=out,leader=bins,gait=score(q,z,np.isfinite(z)),
                clean=score(c,y,z==0),gallops=int((z==1).sum()),gallop_wins=float(y[z==1].sum()),
                unknown_wins=float(y[np.isnan(z)].sum()))


def run(records,games):
    events()
    enrich(records,games)
    results={}
    for m in range(7,13):
        train=[g for g in games if m-6<=g['month']<m]
        if len(set(g['month'] for g in train))!=6:
            raise ValueError('Missing month')
        results[m]=list(fold(train,[g for g in games if g['month']==m]))
    ref=json.loads(Path(__file__).with_name('camaro_2y_metrics_20270102.json').read_text())
    out=dict(dev=report(sum([results[m] for m in range(7,12)],[])),dec=report(results[12]))
    for k,v in out.items():
        np.testing.assert_allclose(v['models']['base']['means'],ref[k]['models']['base']['means'],atol=1e-10,rtol=0)
    out['monthly']={str(m):report(data) for m,data in results.items()}
    return out


if __name__=='__main__':
    if 'from camaro_heat_days import reviewed_heat' not in Path(__file__).with_name('camaro_individual.py').read_text():
        raise ValueError('Apply reviewed heat patch in an isolated research copy first')
    events()
    a,b=map(rows,sys.argv[1:])
    check(2025,a)
    check(2026,b)
    with threadpool_limits(limits=1):
        print(json.dumps(run(a+b,[g for g in features(a+b) if g['date'].startswith('2026-')]),indent=2))
