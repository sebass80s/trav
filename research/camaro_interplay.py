"""Chronological research replay. Publish only aggregate results."""
import json
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.special import softmax, logsumexp
from threadpoolctl import threadpool_limits
from camaro_2y import events, rows, check, features, IDX, fit, predict, metrics, WIDTH
from camaro_windows import paired

MODELS={'base':IDX,'people':IDX+[WIDTH,WIDTH+1],
        'interaction':IDX+list(range(WIDTH,WIDTH+3)),
        'volt':IDX+list(range(WIDTH+3,WIDTH+6))}


def extend(g):
    x=g['x']
    if x.shape[1]!=WIDTH:
        raise ValueError('Wrong baseline width')
    def top(j):
        a=x[:,j]
        return ((a[:,None]<a).sum(axis=1)<3) & (len(set(a))>=3)
    d,t=top(47),top(49)
    h=x[:,25]
    if g['method']!='volt' and np.any(h):
        raise ValueError('Handicap in non-volt race')
    front=(h[:,None]>h).sum(1)/10
    extra=np.column_stack([d,t,d&t,h>0,front,(h>0)*(x[:,40]-x[:,40].mean())])
    return dict(g,x=np.column_stack((x,extra)))


def gaps(p):
    order=np.argsort(-p)
    a=np.zeros((len(p),3))
    k=np.arange(1,len(p))
    a[k,np.where(k==1,0,np.where(k<4,1,2))]=np.diff(np.log(p[order]))
    return a.cumsum(0)[np.argsort(order)]


def calibrate(history):
    n=len(history)
    m=max(len(y) for p,y in history)
    x=np.zeros((n,m,3))
    target=np.zeros((n,m))
    mask=np.zeros((n,m),bool)
    for i,(p,y) in enumerate(history):
        x[i,:len(p)]=gaps(p)
        target[i,:len(p)]=y
        mask[i,:len(p)]=True
    def objective(b):
        z=x@b
        norm=logsumexp(np.where(mask,z,-np.inf),axis=1)
        prob=np.where(mask,np.exp(z-norm[:,None]),0.)
        loss=(norm-(target*z).sum(1)).sum()+2.5*((b-1)**2).sum()
        return loss,np.einsum('ijk,ij->k',x,prob-target)+5*(b-1)
    r=minimize(objective,np.ones(3),jac=True,bounds=[(.25,4)]*3,method='L-BFGS-B')
    if not r.success:
        raise RuntimeError(r.message)
    return r.x


def replay(games):
    months={m:[] for m in range(1,13)}
    for g in games:
        if g['date'].startswith('2026-'):
            months[g['month']].append(extend(g))
    history,params,records={},{},[]
    for m in range(4,13):
        train=[g for j in range(max(1,m-6),m) for g in months[j]]
        test=months[m]
        if len(set(g['month'] for g in train))!=min(6,m-1) or max(g['date'] for g in train)>=min(g['date'] for g in test):
            raise ValueError('Bad chronology')
        models=MODELS if m>=7 else {'base':IDX}
        coef={k:fit(train,v) for k,v in models.items()}
        if m>=7:
            b=calibrate([pair for j in range(m-3,m) for pair in history[j]])
            params[str(m)]=dict(scales=b.tolist(),interaction=float(coef['interaction'][-1]),
                                volt=coef['volt'][-3:].tolist())
        history[m]=[]
        for g in test:
            pp={k:predict(g,coef[k],idx) for k,idx in models.items()}
            p=pp['base']
            history[m].append((p,g['y']))
            if m>=7:
                pp['cal']=softmax(gaps(p)@b)
                np.testing.assert_array_equal(np.argsort(-p),np.argsort(-pp['cal']))
                records.append((g,pp))
    return params,records


def bands(p,v):
    # Baseline ranks for comparing probability mass.
    s=v[np.argsort(-p)]
    return np.array([s[:1].sum(),s[1:4].sum(),s[4:10].sum(),s[10:].sum()])


def report(records,detail=True):
    dates=[g['date'] for g,pp in records]
    result={}
    z={}
    for k in [*MODELS,'cal']:
        z[k]=np.array([metrics(pp[k],g['y']) for g,pp in records])
        result[k]=dict(means=z[k].mean(0).tolist(),
                       changed=sum(int(pp[k].argmax()!=pp['base'].argmax()) for g,pp in records))
        if detail:
            result[k]['ci']=paired(z[k]-z['base'],dates)
    if detail:
        result['interaction']['vs_people']=paired(z['interaction']-z['people'],dates)
    mass={k:sum(bands(pp['base'],g['y'] if k=='actual' else pp[k]) for g,pp in records).tolist()
          for k in ('actual','base','cal')}
    return dict(n=len(records),models=result,bands=mass)


def run(games):
    params,records=replay(games)
    out=dict(params=params,monthly={str(m):report([r for r in records if r[0]['month']==m],False)
                                    for m in range(7,13)})
    ref=json.loads(Path(__file__).with_name('camaro_2y_metrics_20270102.json').read_text())
    for k in ('dev','dec'):
        subset=[r for r in records if (r[0]['month']==12)==(k=='dec')]
        out[k]=report(subset)
        out[k]['handicap']=report([r for r in subset if r[0]['x'][:,25].max()>0])
        np.testing.assert_allclose(out[k]['models']['base']['means'],ref[k]['models']['base']['means'],
                                   rtol=0,atol=1e-10)
    return out


if __name__=='__main__':
    if 'from camaro_heat_days import reviewed_heat' not in Path(__file__).with_name('camaro_individual.py').read_text():
        raise ValueError('Apply reviewed heat patch in an isolated research copy first')
    events()
    a,b=map(rows,sys.argv[1:])
    check(2025,a)
    check(2026,b)
    with threadpool_limits(limits=1):
        print(json.dumps(run([g for g in features(a+b) if g['date'].startswith('2026-')]),indent=2))
