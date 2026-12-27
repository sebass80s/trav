"""Frozen experimental rank-only scorer for future pre-race cards.
Not production. No market data, no system construction or wager execution.
Card requires date, track, captured_at, first_start_at, races [{race,method,
entrants [{number,horse_name_raw,spot,distance_m,driver,trainer,scratched}]}].
Exact source names; never guess identity or driver mappings.
"""
import argparse, datetime as dt, json
from pathlib import Path
import numpy as np
from camaro_longitudinal_research import prep_extended, ALL_NAMES, CANDIDATES
from iris_rank_replay import fit, predict
VARIANT='all_extended'
TRAIN_START='2026-10-01'; TRAIN_END='2026-12-01'
FRESH_START='2026-12-28'
def require(ok,msg):
 if not ok:raise ValueError(msg)
def freeze(history):
 rows=[r for r in history if r['date']<TRAIN_END]
 games,_=prep_extended(rows); train=[g for g in games if TRAIN_START<=g['date']<TRAIN_END]
 require(len(train)==1294,'Training archive differs from verified 1,294-race cohort')
 idx=CANDIDATES[VARIANT]; beta=fit(train,idx)
 return dict(variant=VARIANT,features=[ALL_NAMES[i] for i in idx],train_start=TRAIN_START,train_end=TRAIN_END,
             train_races=len(train),coefficients=beta.tolist(),status='research_only')
def validate(card):
 date=card['date']; require(dt.date.fromisoformat(date).isoformat()==date and date>=FRESH_START,'Only fresh pre-race dates after inspected period')
 captured=dt.datetime.fromisoformat(card['captured_at']);first=dt.datetime.fromisoformat(card['first_start_at'])
 require(captured.tzinfo is not None and first.tzinfo is not None and captured<first and str(first.date())==date,'Invalid pre-race capture')
 require(isinstance(card['track'],str) and card['track'].strip(),'Missing track')
 fixtures=[];seen=set();raced=set()
 for race in sorted(card['races'],key=lambda x:x['race']):
  rid=race['race'];method=race['method'];require(type(rid) is int and rid>0 and rid not in raced and method in ('auto','volt'),'Invalid race');raced.add(rid)
  nums=set()
  for e in sorted(race['entrants'],key=lambda x:x['number']):
   require(type(e['scratched']) is bool,'Scratches must be explicitly specified')
   if e['scratched']:continue
   n=e['number']; name=e['horse_name_raw']
   require(type(n) is int and n>0 and n not in nums and isinstance(name,str) and name.strip() and name not in seen,'Duplicate or invalid active horse')
   require(type(e['spot']) is int and e['spot']>0 and type(e['distance_m']) is int and e['distance_m']>0,'Missing declared spot/distance')
   require(all(e.get(k) is None or isinstance(e[k],str) for k in ('driver','trainer')),'Invalid personnel')
   nums.add(n);seen.add(name)
   # Equal synthetic place labels are necessary for the result-only feature builder.
   # All features are computed before current-day updates; labels never used
   # in coefficient training or final scores.
   fixtures.append(dict(date=date,track=card['track'],race=rid,number=n,horse_name_raw=name,scratched=False,
       spot=e['spot'],distance_m=e['distance_m'],race_method_inferred=method,driver=e.get('driver'),trainer=e.get('trainer'),
       place=1,km_seconds=None,gallop=None))
  require(len(nums)>=2,'At least two active entrants per race required')
 require(fixtures,'No races');return fixtures
def score(history,card,params):
 fixtures=validate(card); date=card['date']; past=[r for r in history if r['date']<date]
 idx=CANDIDATES[VARIANT]
 require(params['variant']==VARIANT and params['features']==[ALL_NAMES[i] for i in idx] and params['train_end']==TRAIN_END and params['train_start']==TRAIN_START,'Wrong frozen model')
 beta=np.array(params['coefficients']);require(beta.shape==(len(idx),) and np.isfinite(beta).all(),'Invalid frozen weights')
 games,_=prep_extended(past+fixtures); test=[g for g in games if g['date']==date]
 races=[]
 for rid,g in zip(sorted({r['race'] for r in fixtures}),test,strict=True):
  rr=[r for r in fixtures if r['race']==rid]; require(len(rr)==len(g['x']),'Field mismatch')
  p=predict(g,beta,idx)
  entries=sorted([dict(number=r['number'],horse_name=r['horse_name_raw'],relative_score=float(v)) for r,v in zip(rr,p)],key=lambda e:(-e['relative_score'],e['number']))
  races.append(dict(race=rid,rank=entries,relative_speed_known=g['relative_known'],matched_speed_known=g['raw_known']))
 return dict(kind='experimental_pre_race_rank',variant=VARIANT,date=date,captured_at=card['captured_at'],track=card['track'],races=races,validated_for_play=False)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('history');p.add_argument('--freeze',action='store_true');p.add_argument('--card');p.add_argument('--params');a=p.parse_args()
 with open(a.history) as f:history=list(map(json.loads,f))
 if a.freeze:out=freeze(history)
 else:
  require(a.card and a.params,'Provide a pre-race card and frozen params')
  out=score(history,json.loads(Path(a.card).read_text()),json.loads(Path(a.params).read_text()))
 print(json.dumps(out,ensure_ascii=False,indent=2))
