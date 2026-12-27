"""Exploratory result-only chronological audit; not a production or live replay.
Input: private JSONL from travsport_results_import.py. Output aggregate metrics only.
No current outcomes used in features; final active fields and inferred race method
are retrospective proxies. Exact name strings are provisional identifiers.
Requires numpy/scipy. Fixed feature definitions, dates and regularization.
"""
import argparse, collections, json, statistics
from itertools import groupby
import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp

TRAIN_START='2026-10-01'
TEST_START='2026-12-01'
L2=5.
FEATURES=['prior_coverage','prior_finish','prior_win','relative_time','relative_coverage',
          'matched_raw_time','matched_coverage','gallop','gallop_coverage'] + [
          'auto_'+str(i) for i in range(1,13)] + ['volt_1_3','volt_4_5','volt_6_7','volt_8plus','volt_handicap']
VARIANTS={'uniform':[], 'form':[0,1,2], 'form_rel_speed':[0,1,2,3,4],
          'form_raw_speed':[0,1,2,5,6], 'form_both_speed':list(range(7)),
          'form_gallop':[0,1,2,7,8], 'form_spot':[0,1,2]+list(range(9,len(FEATURES))),
          'form_all':list(range(len(FEATURES)))}
def shrink(a, prior=2):
    return sum(a)/(len(a)+prior) if a else 0.
def clip(x,limit): return max(-limit,min(limit,x))
def racekey(r):return r['date'], r['track'], r['race']
def prep(rows):
    bydate=collections.defaultdict(list); hist=collections.defaultdict(list); games=[]
    for r in rows:
        if not r['scratched']: bydate[r['date']].append(r)
    ambiguous=set()
    for date,rr in sorted(bydate.items()):
        counts=collections.Counter(r['horse_name_raw'] for r in rr)
        ambiguous.update(k for k,n in counts.items() if n>1)
        past_updates=[]
        for key, iterator in groupby(sorted(rr,key=racekey),racekey):
            race=list(iterator); n=len(race)
            if n<2 or not any(r['place']==1 for r in race):continue
            raw=[]; feats=[]; methods={r['race_method_inferred'] for r in race}
            method=next(iter(methods)) if len(methods)==1 else None
            mindist=min(r['distance_m'] for r in race)
            known=0; rawknown=0
            for r in race:
                previous=[] if r['horse_name_raw'] in ambiguous else hist[r['horse_name_raw']]
                finish=[p['finish'] for p in previous]
                wins=[p['win']-p['uniform'] for p in previous]
                rel=[p['relative'] for p in previous if p['relative'] is not None]
                matched=[p['km'] for p in previous if p['km'] is not None and p['method']==method and abs(p['distance']-r['distance_m'])<=200] if method else []
                gait=[float(p['gait'])-.20 for p in previous if p['gait'] is not None]
                known+=bool(rel); rawknown+=bool(matched)
                raw.append((statistics.median(matched),len(matched)) if matched else None)
                spot=r['spot']; auto=[float(method=='auto' and min(spot,12)==i) for i in range(1,13)]
                volt=[float(method=='volt' and pred) for pred in (spot<=3,4<=spot<=5,6<=spot<=7,spot>=8)]
                handicap=(r['distance_m']-mindist)/20 if method=='volt' else 0.
                feats.append([min(len(previous),4)/4,shrink(finish),shrink(wins),shrink(rel),min(len(rel),4)/4,
                              0.,min(len(matched),4)/4,shrink(gait),min(len(gait),4)/4]+auto+volt+[min(handicap,4)])
            # Field-relative raw time; no current race time used.
            center=statistics.median(p[0] for p in raw if p is not None) if rawknown>=2 else None
            for i,p in enumerate(raw):
                if p is not None and center is not None:feats[i][5]=clip(center-p[0],8)*p[1]/(p[1]+2)
            y=np.array([float(r['place']==1) for r in race]);y/=y.sum()
            games.append(dict(date=date,track=key[1],x=np.array(feats),y=y,relative_known=known,raw_known=rawknown,method=method))
            # Historical contemporaneous cohort: same-distance clean times, at least 3.
            clean=collections.defaultdict(list)
            for r in race:
                if r['gallop'] is False and r['km_seconds'] is not None:clean[r['distance_m']].append(r['km_seconds'])
            for r in race:
                if r['horse_name_raw'] in ambiguous:continue
                place=r['place']
                # unplaced 0 or disqualified are treated as last, not rank zero.
                rank=place if isinstance(place,int) and place>0 else n
                finish=(n-rank)/(n-1)-.5
                km=r['km_seconds'] if r['gallop'] is False else None
                cohort=clean[r['distance_m']]
                relative=clip(statistics.median(cohort)-km,4) if km is not None and len(cohort)>=3 else None
                past_updates.append((r['horse_name_raw'],dict(finish=finish,win=float(place==1)/sum(z['place']==1 for z in race),uniform=1/n,
                    relative=relative,km=km,method=method,distance=r['distance_m'],gait=r['gallop'])))
        for name,p in past_updates: hist[name].append(p)
    return games,len(ambiguous)
def fit(games,idx):
    if not idx:return np.zeros(0)
    n=len(games); m=max(len(g['y']) for g in games)
    x=np.zeros((n,m,len(idx))); y=np.zeros((n,m)); mask=np.zeros((n,m),dtype=bool)
    for i,g in enumerate(games):
        k=len(g['y']); x[i,:k]=g['x'][:,idx]; y[i,:k]=g['y']; mask[i,:k]=True
    def objective(b):
        z=x@b; a=logsumexp(np.where(mask,z,-np.inf),axis=1)
        p=np.where(mask,np.exp(z-a[:,None]),0.)
        loss=L2/2*np.dot(b,b)+np.sum(a-np.sum(y*z,axis=1))
        grad=L2*b+np.einsum('ijk,ij->k',x,p-y)
        return loss,grad
    opt=minimize(objective,np.zeros(len(idx)),jac=True,method='L-BFGS-B',options={'maxiter':400,'ftol':1e-10})
    if not opt.success:raise RuntimeError(str(opt.message))
    return opt.x
def predict(g,b,idx):
    z=g['x'][:,idx]@b if idx else np.zeros(len(g['y']))
    return np.exp(z-logsumexp(z))
def topk(p,y,k):
    # random tie breaking in expectation, not using start number as an undeclared signal
    k=min(k,len(y)); threshold=np.sort(p)[-k]
    above=p>threshold+1e-12; tie=np.isclose(p,threshold,atol=1e-12,rtol=0)
    return float(y[above].sum()+(k-above.sum())/tie.sum()*y[tie].sum())
def metrics(p,y):
    return [topk(p,y,1),topk(p,y,3),float(-y@np.log(p)),float(np.sum((p-y)**2))]
def summarize(pred, games):
    result={}
    for name,p in pred.items():
        m=np.array([metrics(p[i],g['y']) for i,g in enumerate(games)])
        result[name]=dict(zip(['top1','top3','logloss','brier'],m.mean(axis=0).tolist()))
    return result
def bootstrap(pred,games):
    days=sorted({g['date'] for g in games}); positions={d:np.array([i for i,g in enumerate(games) if g['date']==d]) for d in days}
    rng=np.random.default_rng(20261227)
    baseline=np.array([metrics(p,g['y']) for p,g in zip(pred['form'],games)])
    out={}
    for name,pp in pred.items():
        if name in ('form','uniform'):continue
        diff=np.array([metrics(p,g['y']) for p,g in zip(pp,games)])-baseline
        sums=np.array([diff[positions[d]].sum(axis=0) for d in days]); ns=np.array([len(positions[d]) for d in days])
        samples=rng.integers(len(days),size=(2000,len(days)))
        means=sums[samples].sum(axis=1)/ns[samples].sum(axis=1)[:,None]
        out[name]=dict(top1_delta_ci=np.quantile(means[:,0],[.025,.975]).tolist(),logloss_delta_ci=np.quantile(means[:,2],[.025,.975]).tolist())
    return out
def run(rows):
    games,ambiguous=prep(rows); train=[g for g in games if TRAIN_START<=g['date']<TEST_START]; test=[g for g in games if g['date']>=TEST_START]
    beta={name:fit(train,idx) for name,idx in VARIANTS.items()}
    pred={name:[predict(g,beta[name],idx) for g in test] for name,idx in VARIANTS.items()}
    subset={}
    for label,check in [('relative_coverage_half',lambda g: g['relative_known']>=len(g['y'])/2),
                        ('raw_coverage_half',lambda g:g['raw_known']>=len(g['y'])/2),
                        ('non_solvalla',lambda g:g['track']!='SOLVALLA'),('auto',lambda g:g['method']=='auto'),('volt',lambda g:g['method']=='volt')]:
        ids=[i for i,g in enumerate(test) if check(g)]
        if ids:subset[label]={'races':len(ids),'metrics':summarize({k:[v[i] for i in ids] for k,v in pred.items()},[test[i] for i in ids])}
    # Leave each test track out of parameter estimation, while all strictly prior
    # tracks remain available for horse histories. No local test outcomes used.
    held={k:[None]*len(test) for k in VARIANTS}
    for track in sorted({g['track'] for g in test}):
        tr=[g for g in train if g['track']!=track]
        for name,idx in VARIANTS.items():
            b=fit(tr,idx)
            for i,g in enumerate(test):
                if g['track']==track:held[name][i]=predict(g,b,idx)
    return dict(train_races=len(train),test_races=len(test),test_days=len({g['date'] for g in test}),test_tracks=len({g['track'] for g in test}),
        ambiguous_names_excluded=ambiguous,coverage={'relative':sum(g['relative_known'] for g in test),'raw':sum(g['raw_known'] for g in test),'active':sum(len(g['y']) for g in test)},
        primary=summarize(pred,test),bootstrap=bootstrap(pred,test),subsets=subset,track_held_out=summarize(held,test),
        by_track={track:dict(races=len(ids),metrics=summarize({k:[v[i] for i in ids] for k,v in pred.items()},[test[i] for i in ids])) for track in sorted({g['track'] for g in test}) if (ids:=[i for i,g in enumerate(test) if g['track']==track])})
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('jsonl');a=p.parse_args()
    with open(a.jsonl) as f: rows=[json.loads(line) for line in f]
    print(json.dumps(run(rows),indent=2))
