"""Chronological 2Y winner replay. Private inputs, aggregate outputs."""
from pathlib import Path
import json
import sys
import numpy as np
from threadpoolctl import threadpool_limits
from camaro_2y import events, rows, check, features, IDX, fit, predict, metrics, racekey
from camaro_windows import paired
from sklearn.linear_model import LogisticRegression

SEED=20270102


def models():
    from catboost import CatBoostClassifier
    from lightgbm import LGBMClassifier
    from xgboost import XGBClassifier
    common=dict(n_estimators=200,learning_rate=.05,max_depth=5,reg_lambda=5,
                n_jobs=3,random_state=SEED)
    return dict(logistic=LogisticRegression(C=1.,max_iter=1000,tol=1e-8),
                cat=CatBoostClassifier(iterations=200,learning_rate=.05,depth=5,
                      l2_leaf_reg=5,random_seed=SEED,thread_count=3,verbose=False,
                      allow_writing_files=False,loss_function='Logloss'),
                light=LGBMClassifier(**common,objective='binary',verbosity=-1,
                                     deterministic=True,force_col_wise=True),
                xgb=XGBClassifier(**common,objective='binary:logistic',tree_method='hist'))


def design(g):
    x=g['x'][:,IDX]
    return np.column_stack((x-x.mean(0),np.full(len(x),np.log(len(x)))))


def expand(x,y):
    a,b=y>0,y<1
    return np.vstack([x[a],x[b]]),np.r_[np.ones(a.sum()),np.zeros(b.sum())],np.r_[y[a],1-y[b]]


def normalize(p):
    p=np.asarray(p,dtype=float)
    if not np.all(np.isfinite(p)&(p>0)&(p<=1)):
        raise ValueError('Invalid prediction')
    return p/p.sum()


def fold(train,test):
    if len(set(g['month'] for g in train))!=6 or max(g['date'] for g in train)>=min(g['date'] for g in test):
        raise ValueError('Bad chronology')
    b=fit(train,IDX)
    x,y,w=expand(np.vstack([design(g) for g in train]),np.concatenate([g['y'] for g in train]))
    t=np.vstack([design(g) for g in test])
    scores={}
    for name,model in models().items():
        model.fit(x,y,sample_weight=w)
        if name=='logistic' and model.n_iter_[0]>=1000:
            raise ValueError('No convergence')
        if name=='light':
            scores[name]=model.booster_.predict(t,num_threads=3)
        else:
            scores[name]=model.predict_proba(t)[:,1]
    pos=0
    for g in test:
        end=pos+len(g['x'])
        pp=dict(base=predict(g,b,IDX))
        pp.update({k:normalize(v[pos:end]) for k,v in scores.items()})
        yield g,pp
        pos=end


def replay(games):
    months={m:[g for g in games if g['date'].startswith('2026-') and g['month']==m] for m in range(1,13)}
    return {m:list(fold(sum([months[j] for j in range(m-6,m)],[]),months[m])) for m in range(7,13)}


def report(data,interval=True):
    dates=[g['date'] for g,p in data]
    z={k:np.array([metrics(p[k],g['y']) for g,p in data]) for k in data[0][1]}
    out={}
    for k,a in z.items():
        out[k]=dict(means=a.mean(0).tolist(),
                    changed=sum(int(p[k].argmax()!=p['base'].argmax()) for g,p in data))
        if interval:
            out[k]['ci']=paired(a-z['base'],dates)
            out[k]['vs_logistic']=paired(a-z['logistic'],dates)
    return dict(n=len(data),starts=sum(len(g['y']) for g,p in data),models=out)


def analyze(z,records):
    ref=json.loads(Path(__file__).with_name('camaro_2y_metrics_20270102.json').read_text())
    out=dict(dev=report(sum([z[m] for m in range(7,12)],[])),dec=report(z[12]))
    for k,r in out.items():
        np.testing.assert_allclose(r['models']['base']['means'],ref[k]['models']['base']['means'],
                                   rtol=0,atol=1e-10)
    out['monthly']={str(m):report(v,False) for m,v in z.items()}
    cards=json.loads(Path(__file__).with_name('camaro_v75_cards_20261229.json').read_text())
    selected={(c['date'],c['track'],r):w for c in cards for r,w in zip(c['races'],c['winners'],strict=True)}
    active={k:[] for k in selected}
    for r in records:
        if not r['scratched'] and racekey(r) in selected:
            active[racekey(r)].append(r)
    subset=[]
    for data in z.values():
        for g,p in data:
            k=racekey(g)
            if k in selected:
                field=sorted(active[k],key=lambda r:r['number'])
                if [r['number'] for r in field if r['place']==1]!=[selected[k]]:
                    raise ValueError('Wrong card winner')
                np.testing.assert_array_equal(g['y'],[float(r['place']==1) for r in field])
                subset.append((g,p))
    if len(subset)!=len(selected) or len(selected)!=56:
        raise ValueError('Card mismatch')
    out['v75']=report(subset,False)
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
        print(json.dumps(analyze(replay(games),a+b),indent=2))
