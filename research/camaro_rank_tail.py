"""Aggregate 2Y Bas calibration and same-rank residual contrasts."""
import json
from pathlib import Path
import sys
import numpy as np
from threadpoolctl import threadpool_limits
from iris_rank_replay import topk
from camaro_2y import events, rows, check, features, IDX, fit, predict, metrics

LABELS=['thin','no_speed_pair','break60','driver_change','auto_back','handicap',
        'fast','improving','gallop30','driver_top3','trainer_top3','elo_top3',
        'large','volt','open','no_direct','stronger_past']


def tags(g,p):
    x,c=g['x'],g['context']
    def top(j):
        a=x[:,j]
        return (a[:,None]<a).sum(axis=1)<3 if len(set(a))>=3 else np.zeros(len(a),bool)
    return np.column_stack([x[:,0]<1,x[:,65]==0,x[:,30]>=np.log1p(60)/5,
        c[:,9]>0,x[:,17:21].sum(1)>0,x[:,25]>0,x[:,37]>0,x[:,32]>0,c[:,0]>=.30,
        top(47),top(49),top(40),np.full(len(p),len(p)>=12),np.full(len(p),g['method']=='volt'),
        np.full(len(p),max(p)<.25),g['support'][:,0]==0,x[:,41]>0])


def scan(games):
    for m in range(7,13):
        train=[g for g in games if g['date'].startswith('2026-') and m-6<=g['month']<m]
        test=[g for g in games if g['date'].startswith('2026-') and g['month']==m]
        if len(set(g['month'] for g in train))!=6 or max(g['date'] for g in train)>=min(g['date'] for g in test):
            raise ValueError('split')
        b=fit(train,IDX)
        for g in test:
            yield g,predict(g,b,IDX)


def contrast(v):
    # axes: replicate, rank, tag, group, (count, actual, expected)
    n,y,p=np.moveaxis(v,-1,0)
    w=n[...,0]*n[...,1]/np.maximum(n.sum(-1),1)
    def gap(a):
        means=a/np.maximum(n,1)
        return ((means[...,1]-means[...,0])*w).sum(1)/np.maximum(w.sum(1),1)
    return gap(y),gap(y-p)


def report(pairs):
    dates,day=np.unique([g['date'] for g,p in pairs],return_inverse=True)
    daily=np.zeros((len(dates),6,len(LABELS),2,3))
    totals=np.zeros((6,3))
    bands=np.zeros((4,2))
    gait=np.zeros((2,2))
    cross=np.zeros((4,3))
    volt=np.zeros((2,3))
    scores=[]
    tied=0
    for d,(g,p) in zip(day,pairs):
        y=g['y']
        scores.append(metrics(p,y))
        flags=tags(g,p)
        for i,q in enumerate(p):
            lo=int((p>q+1e-12).sum())
            hi=lo+int((abs(p-q)<=1e-12).sum())
            tied+=int(hi-lo>1)
            for k in range(lo,hi):
                a=np.array([1,y[i],q])/(hi-lo)
                bands[0 if k==0 else 1 if k<4 else 2 if k<10 else 3]+=a[1:]
                if 4<=k<10:
                    totals[k-4]+=a
                    cross[2*int(flags[i,9])+int(flags[i,10])]+=a
                    if g['method']=='volt' and flags[:,5].any():
                        volt[int(flags[i,5])]+=a
                    daily[d,k-4,np.arange(len(LABELS)),flags[i].astype(int)]+=a
                if k==0 and np.isfinite(g['status'][i]):
                    # Only unique leaders for the post-race diagnostic.
                    if hi==1:
                        t=topk(p,y,10)-topk(p,y,4)
                        gait+=np.outer([t,1-t],[1,g['status'][i]])
    v=daily.sum(0,keepdims=True)
    raw,est=contrast(v)
    rng=np.random.default_rng(20270102)
    draws=rng.multinomial(len(dates),np.ones(len(dates))/len(dates),size=3000)
    sim=contrast((draws@daily.reshape(len(dates),-1)).reshape((-1,)+daily.shape[1:]))[1]
    sd=sim.std(0)
    limit=np.quantile(np.max(abs(sim-est)/np.maximum(sd,1e-12),axis=1),.95)
    out={}
    for j,key in enumerate(LABELS):
        e=est[0,j]
        out[key]=dict(groups=v[0,:,j].sum(0).tolist(),raw_gap=raw[0,j],gap=e,
            ci=np.quantile(sim[:,j],[.025,.975]).tolist(),joint=[e-limit*sd[j],e+limit*sd[j]])
    return dict(n=len(pairs),days=len(dates),means=np.mean(scores,0).tolist(),ties=tied,
        people=cross.tolist(),volt=volt.tolist(),bands=bands.tolist(),ranks=totals.tolist(),leader_gait=gait.tolist(),tags=out)


def run(games):
    pairs=list(scan(games))
    result={k:report([(g,p) for g,p in pairs if (g['month']==12)==(k=='dec')]) for k in ('dev','dec')}
    ref=json.loads(Path(__file__).with_name('camaro_2y_metrics_20270102.json').read_text())
    for k,r in result.items():
        np.testing.assert_allclose(r['means'],ref[k]['models']['base']['means'],rtol=0,atol=1e-10)
    return result


if __name__=='__main__':
    if 'from camaro_heat_days import reviewed_heat' not in Path(__file__).with_name('camaro_individual.py').read_text():
        raise ValueError('Apply reviewed heat patch in an isolated research copy first')
    events()
    a,b=map(rows,sys.argv[1:])
    check(2025,a)
    check(2026,b)
    with threadpool_limits(limits=1):
        print(json.dumps(run([g for g in features(a+b) if g['date'].startswith('2026-')]),indent=2))
