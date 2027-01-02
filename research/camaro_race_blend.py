"""Chronological race-dependent blend. Only aggregates leave the private workspace."""
import json
from pathlib import Path
import sys
import numpy as np
from scipy.special import expit
from scipy.optimize import minimize
from threadpoolctl import threadpool_limits
from camaro_winter import events, rows, check, features, forecast, racekey, metrics, paired

TERMS=['intercept','volt','short','long','small','large','handicap','open','clear']


def tags(method,d,n,h,p):
    if h and method!='volt':
        raise ValueError('Unexpected handicap')
    return (method or 'unknown','short' if d<1900 else 'mid' if d<2400 else 'long',
            'small' if n<=8 else 'medium' if n<=11 else 'large',
            'handicap' if h else 'no_handicap',
            'open' if p<.25 else 'clear' if p>=.40 else 'middle',
            'level_volt' if method=='volt' and not h else 'other')


def prepare(records,z):
    index={racekey(g):(g,p) for batch in z.values() for g,p in batch}
    fields={k:[] for k in index}
    for r in records:
        if not r['scratched'] and racekey(r) in fields:
            fields[racekey(r)].append(r)
    data=[]
    for k,(g,p) in sorted(index.items()):
        f=sorted(fields[k],key=lambda r:r['number'])
        y=np.array([r['place']==1 for r in f],float)
        np.testing.assert_array_equal(g['y'],y/y.sum())
        dist=[r['distance_m'] for r in f]
        h=bool(g['x'][:,25].max()>0)
        if g['method']=='volt' and h!=(max(dist)>min(dist)):
            raise ValueError('Distance mismatch')
        t=tags(g['method'],min(dist),len(f),h,p['base'].max())
        data.append((k,t,p['base'],p['cat'],g['y']))
    return data


def design(t):
    return [1]+[int(k in t) for k in TERMS[1:]]


def objective(beta,x,a,b,y):
    # Only nonzero winner weights enter the race log loss.
    w=expit(x@beta)
    p=a+w*(b-a)
    return (-y@np.log(p)+2.5*(beta@beta),
            x.T@(y*(a-b)*w*(1-w)/p)+5*beta)


def learn(train,width):
    if any(not k[0].startswith('2025-') for k,*_ in train):
        raise ValueError('Only 2025 forecasts allowed')
    obs=[(design(t)[:width],a[i],b[i],y[i]) for _,t,a,b,y in train for i in np.flatnonzero(y)]
    args=tuple(np.array(v) for v in zip(*obs))
    res=minimize(objective,np.zeros(width),args=args,jac=True,method='L-BFGS-B',
                 options={'ftol':1e-13,'gtol':1e-9})
    if not res.success:
        raise ValueError(res.message)
    return res.x


def predictions(t,a,b,beta,constant):
    w=float(expit(np.dot(design(t),beta)))
    return w,dict(base=a,cat=b,half=(a+b)/2,cat75=(a+3*b)/4,
                  constant=(1-constant)*a+constant*b,adaptive=(1-w)*a+w*b)


def group_report(data):
    scores=np.array([[metrics(p,y)[0] for p in (a,b)] for _,_,a,b,y in data])
    out={}
    for tag in sorted({s for _,t,*_ in data for s in t}-{'other'}):
        idx=[i for i,(_,t,*_) in enumerate(data) if tag in t]
        a=scores[idx]
        diff=a[:,1]-a[:,0]
        dates=[data[i][0][0] for i in idx]
        out[tag]=dict(n=len(a),hits=a.sum(0).tolist(),diff=float(diff.mean()),
                      ci=paired(diff[:,None],dates)[0])
    return out


def evaluate(data,beta,constant,interval=True):
    pp=[predictions(t,a,b,beta,constant) for _,t,a,b,y in data]
    dates=[r[0][0] for r in data]
    weights=[w for w,p in pp]
    out={}
    scores={name:np.array([metrics(p[name],r[-1]) for (_,p),r in zip(pp,data,strict=True)])
            for name in pp[0][1]}
    for name,z in scores.items():
        out[name]=dict(means=z.mean(0).tolist(),
                       changes=sum(int(p[name].argmax()!=p['base'].argmax()) for w,p in pp))
    if interval:
        out['adaptive']['ci']={k:paired(scores['adaptive']-scores[k],dates)
                               for k in ('base','half','constant','cat75')}
    return dict(n=len(data),weights=np.quantile(weights,[0,.5,1]).tolist(),models=out)


def run(records,z25,z26):
    a,b=[prepare(records,z) for z in (z25,z26)]
    if not all(k[0].startswith('2026-') for k,*_ in b):
        raise ValueError('Test year')
    beta=learn(a,len(TERMS))
    constant=float(expit(learn(a,1)[0]))
    cards=json.loads(Path(__file__).with_name('camaro_v75_cards_20261229.json').read_text())
    keys={(c['date'],c['track'],n) for c in cards for n in c['races']}
    subset=[r for r in b if r[0] in keys]
    if len(a)!=3953 or len(b)!=3955 or len(subset)!=56:
        raise ValueError('Missing races')
    out=dict(beta=dict(zip(TERMS,beta.tolist())),constant=constant,
             total=evaluate(b,beta,constant),v75=evaluate(subset,beta,constant,False),
             groups={'2025':group_report(a),'2026':group_report(b)})
    for k,sub in [('dev',[r for r in b if r[0][0][5:7]!='12']),('dec',[r for r in b if r[0][0][5:7]=='12'])]:
        out[k]=evaluate(sub,beta,constant)
    ref=json.loads(Path(__file__).with_name('camaro_blend2y_metrics_20270102.json').read_text())
    for k in ('total','dev','dec','v75'):
        for name in ('base','cat','half','cat75'):
            np.testing.assert_allclose(out[k]['models'][name]['means'],
                ref[k]['models']['cat50' if name=='half' else name]['means'],atol=1e-10,rtol=0)
    return out


if __name__=='__main__':
    if 'from camaro_heat_days import reviewed_heat' not in Path(__file__).with_name('camaro_individual.py').read_text():
        raise ValueError('Apply reviewed heat patch in an isolated research copy first')
    events()
    a,b=map(rows,sys.argv[1:])
    check(2025,a)
    check(2026,b)
    with threadpool_limits(limits=1,user_api='blas'):
        games=features(a+b)
        print(json.dumps(run(a+b,forecast(games,2025),forecast(games,2026)),indent=2))
