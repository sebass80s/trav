"""Chronological research extension to iris_rank_replay, not production.
Strict prior-date features, final fields are retrospective proxies.
Model selection uses Sep–Nov walk-forward only. December is a previously
inspected diagnostic, not a new independent holdout. No betting data.
"""
import argparse, collections, json, math, statistics
from itertools import groupby
import datetime as dt
import numpy as np
from scipy.special import expit
from iris_rank_replay import prep, fit, predict, summarize, metrics, clip, racekey, FEATURES

BASE=len(FEATURES)
GROUPS={
 'recency':['recent_finish','recent_win','recent_relative','recent_gallop','days_since_start','recent_start_count'],
 'trend':['finish_trend','relative_trend','last3_finish','last3_relative'],
 'capacity':['matched_recent_median','matched_recent_best','matched_recent_count','relative_best5'],
 'opposition':['elo','prior_opponents_vs_today','prior_elo_residual'],
 'reliability':['prior_top3','prior_clean_finish','recent_top3','finish_consistency'],
 'people':['driver_residual','driver_coverage','trainer_residual','trainer_coverage'],
}
EXTRA=sum(GROUPS.values(),[])
ALL_NAMES=FEATURES+EXTRA
def indices(*groups):
 return list(range(BASE))+[BASE+EXTRA.index(f) for group in groups for f in GROUPS[group]]
CANDIDATES={'baseline':list(range(BASE)),**{g:indices(g) for g in GROUPS},
 'recency_trend':indices('recency','trend'),
 'recency_capacity':indices('recency','capacity'),
 'recency_opposition':indices('recency','opposition'),
 'form_capacity_opposition':indices('recency','trend','capacity','opposition'),
 'all_extended':indices(*GROUPS)}
def sm(vals,prior=2):return sum(vals)/(len(vals)+prior) if vals else 0.
def weighted(history,key,day,half=45,prior=2):
 values=[(p[key],2**(-(day-p['day'])/half)) for p in history if p[key] is not None]
 return sum(v*w for v,w in values)/(sum(w for _,w in values)+prior)
def recent(history,key,n=3):
 return [p[key] for p in history[-n:] if p[key] is not None]
def trend(history,key):
 a=recent(history,key); b=[p[key] for p in history[-6:-3] if p[key] is not None]
 return (statistics.mean(a)-statistics.mean(b))*min(len(a),len(b))/3 if a and b else 0.
def prep_extended(rows):
 # Reuse frozen baseline features byte-for-byte, append proposed new columns.
 games,amb0=prep(rows); hist=collections.defaultdict(list)
 ratings=collections.defaultdict(float); people=collections.defaultdict(lambda:[0.,0])
 ambiguous=set(); pos=0
 for date,rr in sorted((d,rs) for d,rs in _group_dates(rows).items()):
  day=dt.date.fromisoformat(date).toordinal()
  counts=collections.Counter(r['horse_name_raw'] for r in rr)
  ambiguous.update(k for k,n in counts.items() if n>1)
  updates=[]; rating_updates=[]; human_updates=[]
  for key,iterator in groupby(sorted(rr,key=racekey),racekey):
   race=list(iterator); n=len(race)
   if n<2 or not any(r['place']==1 for r in race):continue
   g=games[pos];pos+=1
   assert g['date']==date and g['track']==key[1] and np.array_equal(g['y'],np.array([float(r['place']==1) for r in race])/sum(r['place']==1 for r in race))
   names=[r['horse_name_raw'] for r in race]
   pre=np.array([ratings[x] if x not in ambiguous else 0. for x in names]); other=(sum(pre)-pre)/(n-1)
   method=g['method']; feats=[]; raw=[]
   for i,r in enumerate(race):
    h=[] if names[i] in ambiguous else hist[names[i]]
    m=[p for p in h if p['km'] is not None and method is not None and p['method']==method and abs(p['distance']-r['distance_m'])<=200 and day-p['day']<=120][-5:]
    raw.append((statistics.median([p['km'] for p in m]),min(p['km'] for p in m),len(m)) if m else None)
    # best of up to 5 recent race-relative clean times, with shrink to unknown.
    rel=recent(h,'relative',5); best=max(rel)*len(rel)/(len(rel)+2) if rel else 0.
    f=[weighted(h,'finish',day),weighted(h,'win',day),weighted(h,'relative',day),weighted(h,'gallop',day),
       math.log1p(min(day-h[-1]['day'],180))/5 if h else 0.,min(sum(day-p['day']<=60 for p in h),6)/6,
       trend(h,'finish'),trend(h,'relative'),sm(recent(h,'finish')),sm(recent(h,'relative')),
       0.,0.,min(len(m),5)/5,best,
       float(pre[i]),sm([p['opponents']-float(other[i]) for p in h[-5:]]),sm([p['elo_residual'] for p in h[-5:]]),
       sm([p['top3']-p['uniform3'] for p in h]),sm([p['clean_finish']-.7 for p in h]),weighted(h,'top3_residual',day),
       (statistics.pstdev([p['finish'] for p in h[-5:]]) * len(h[-5:])/(len(h[-5:])+2)) if len(h)>=2 else 0.]
    for role in ('driver','trainer'):
     name=r.get(role)
     total,count=people[(role,name)] if name else (0.,0)
     f.extend([total/(count+20),min(count,100)/100])
    feats.append(f)
   # Current field center only from historical times. Never current outcomes.
   present=[p for p in raw if p]
   if len(present)>=2:
    med=statistics.median([p[0] for p in present]); best=statistics.median([p[1] for p in present])
    for f,p in zip(feats,raw):
     if p:f[10]=clip(med-p[0],8)*p[2]/(p[2]+2);f[11]=clip(best-p[1],8)*p[2]/(p[2]+2)
   g['x']=np.column_stack((g['x'],np.array(feats)))
   # Update only after all races on date have formed their features.
   rank=np.array([r['place'] if isinstance(r['place'],int) and r['place']>0 else n for r in race])
   actual=(rank[:,None]<rank[None,:]).astype(float)+.5*(rank[:,None]==rank[None,:])
   expected=expit(pre[:,None]-pre[None,:])
   residual=(actual-expected).sum(axis=1)/(n-1)
   clean=collections.defaultdict(list)
   for r in race:
    if r['gallop'] is False and r['km_seconds'] is not None:clean[r['distance_m']].append(r['km_seconds'])
   for i,r in enumerate(race):
    if names[i] in ambiguous: continue
    km=r['km_seconds'] if r['gallop'] is False else None; cohort=clean[r['distance_m']]
    relative=clip(statistics.median(cohort)-km,4) if km is not None and len(cohort)>=3 else None
    ranki=rank[i]; top3=float(r['place'] in (1,2,3))
    updates.append((names[i],dict(day=day,finish=(n-ranki)/(n-1)-.5,
        win=float(r['place']==1)/sum(x['place']==1 for x in race)-1/n,relative=relative,
        km=km,method=method,distance=r['distance_m'],gallop=float(r['gallop'])-.2 if r['gallop'] is not None else None,
        opponents=float(other[i]),elo_residual=float(residual[i]),top3=top3,uniform3=min(3/n,1),top3_residual=top3-min(3/n,1),
        clean_finish=float(r['gallop'] is False and isinstance(r['place'],int) and r['place']>0))))
    rating_updates.append((names[i],.6*float(residual[i])))
    for role in ('driver','trainer'):
     name=r.get(role)
     if name:human_updates.append(((role,name),float(residual[i])))
  for k,p in updates:hist[k].append(p)
  for k,delta in rating_updates:ratings[k]+=delta
  for k,v in human_updates:people[k][0]+=v;people[k][1]+=1
 assert pos==len(games) and len(ambiguous)==amb0
 return games,amb0
def _group_dates(rows):
 bydate=collections.defaultdict(list)
 for r in rows:
  if not r['scratched']:bydate[r['date']].append(r)
 return bydate
def estimates(train,test,variants):
 return {name:[predict(g,b,idx) for g in test] for name,idx in variants.items() for b in [fit(train,idx)]}
def subset(pred,test,check):
 ids=[i for i,g in enumerate(test) if check(g)]
 return dict(races=len(ids),metrics=summarize({k:[v[i] for i in ids] for k,v in pred.items()},[test[i] for i in ids]))
def run(rows):
 games,amb=prep_extended(rows); folds=[]; dev=[]; dp={k:[] for k in CANDIDATES}
 for start,end,stop in [('2026-07-01','2026-09-01','2026-10-01'),('2026-08-01','2026-10-01','2026-11-01'),('2026-09-01','2026-11-01','2026-12-01')]:
  train=[g for g in games if start<=g['date']<end]; test=[g for g in games if end<=g['date']<stop]
  p=estimates(train,test,CANDIDATES);folds.append(dict(start=start,test_start=end,train_races=len(train),test_races=len(test),metrics=summarize(p,test)))
  dev+=test
  for k,v in p.items():dp[k]+=v
 dm=summarize(dp,dev);b=dm['baseline']
 eligible=[k for k,m in dm.items() if m['top1']>=b['top1'] and m['top3']>=b['top3']]
 selected=min(eligible,key=lambda k:(dm[k]['logloss'],len(CANDIDATES[k]),k))
 train=[g for g in games if '2026-10-01'<=g['date']<'2026-12-01']; test=[g for g in games if g['date']>='2026-12-01']
 variants={'baseline':CANDIDATES['baseline'],'selected':CANDIDATES[selected]}
 p=estimates(train,test,variants)
 # Leave test venue out of parameter estimation; prior horse history still available.
 held={k:[None]*len(test) for k in variants}
 for track in sorted({g['track'] for g in test}):
  tr=[g for g in train if g['track']!=track]; ids=[i for i,g in enumerate(test) if g['track']==track]
  out=estimates(tr,[test[i] for i in ids],variants)
  for k,pp in out.items():
   for i,v in zip(ids,pp):held[k][i]=v
 # Paired clustered bootstrap.
 rng=np.random.default_rng(20261227)
 days=sorted({g['date'] for g in test}); diff=np.array([np.array(metrics(a,g['y']))-np.array(metrics(b,g['y'])) for g,a,b in zip(test,p['selected'],p['baseline'])])
 positions=[np.array([i for i,g in enumerate(test) if g['date']==d]) for d in days]
 sums=np.array([diff[ix].sum(axis=0) for ix in positions]);ns=np.array([len(ix) for ix in positions]); ix=rng.integers(len(days),size=(3000,len(days)))
 ci=np.quantile(sums[ix].sum(axis=1)/ns[ix].sum(axis=1)[:,None],[.025,.975],axis=0).T.tolist()
 # Equal coverage diagnostic for rank-1 confidence: top 20% races by model top probability.
 # No threshold tuning, future calibration still required.
 confidence={}
 for name,pp in p.items():
  ids=sorted(range(len(test)),key=lambda i:(-max(pp[i]),i))[:len(test)//5]
  confidence[name]={'races':len(ids),'top1':float(np.mean([metrics(pp[i],test[i]['y'])[0] for i in ids]))}
 return dict(ambiguous_names=amb,development_races=len(dev),folds=folds,development=dm,eligible=eligible,selected=selected,
  december_races=len(test),december=summarize(p,test),december_ci=dict(zip(['top1','top3','logloss','brier'],ci)),
  december_non_solvalla=subset(p,test,lambda g:g['track']!='SOLVALLA'),december_auto=subset(p,test,lambda g:g['method']=='auto'),december_volt=subset(p,test,lambda g:g['method']=='volt'),
  held_track=summarize(held,test),confidence=confidence,feature_names=ALL_NAMES,variants=CANDIDATES)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('jsonl');a=p.parse_args()
 with open(a.jsonl) as f:rows=list(map(json.loads,f))
 print(json.dumps(run(rows),indent=2))
