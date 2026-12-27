"""Private prospective shadow comparison: old research ranker vs new frozen candidate.
No betting, no odds, no promotion. Lock before first race; evaluate matching
fields only after results. This is not a cryptographic trusted timestamp.
"""
import argparse, datetime as dt, hashlib, json
from pathlib import Path
import numpy as np
from camaro_longitudinal_score import validate, require, TRAIN_START, TRAIN_END
from camaro_longitudinal_research import prep_extended, ALL_NAMES, CANDIDATES
from iris_rank_replay import fit,predict,metrics
BASE='baseline'; NEW='all_extended'
def canonical(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def digest(v):return hashlib.sha256(canonical(v)).hexdigest()
def freeze_baseline(history):
 games,_=prep_extended([r for r in history if r['date']<TRAIN_END]);train=[g for g in games if TRAIN_START<=g['date']<TRAIN_END]
 require(len(train)==1294,'Archive training cohort changed')
 idx=CANDIDATES[BASE]; return dict(variant=BASE,features=[ALL_NAMES[i] for i in idx],train_start=TRAIN_START,train_end=TRAIN_END,train_races=len(train),coefficients=fit(train,idx).tolist(),status='research_only')
def check_params(params,variant):
 idx=CANDIDATES[variant]; b=np.asarray(params['coefficients'],dtype=float)
 require(params['variant']==variant and params['features']==[ALL_NAMES[i] for i in idx] and params['train_start']==TRAIN_START and params['train_end']==TRAIN_END and params['train_races']==1294,'Wrong frozen weights')
 require(b.shape==(len(idx),) and np.isfinite(b).all(),'Invalid weights')
 return idx,b
def lock(history,card,old,new,*,now=None):
 fixtures=validate(card); date=card['date']; now=now or dt.datetime.now(dt.timezone.utc)
 capture=dt.datetime.fromisoformat(card['captured_at']); first=dt.datetime.fromisoformat(card['first_start_at'])
 require(now.tzinfo is not None and capture<=now<first,'Lock must be between capture and first start')
 past=[r for r in history if r['date']<date]
 models={BASE:check_params(old,BASE),NEW:check_params(new,NEW)}
 games,_=prep_extended(past+fixtures); test=[g for g in games if g['date']==date]
 races=[]
 for rid,g in zip(sorted({r['race'] for r in fixtures}),test,strict=True):
  rr=[r for r in fixtures if r['race']==rid];require(len(rr)==len(g['x']),'Field mismatch')
  predictions={}
  for k,(idx,b) in models.items():
   p=predict(g,b,idx)
   entries=sorted([dict(number=r['number'],name=r['horse_name_raw'],score=float(v)) for r,v in zip(rr,p)],key=lambda e:(-e['score'],e['number']))
   predictions[k]=dict(rank=entries,top_tie=abs(entries[0]['score']-entries[1]['score'])<=1e-12)
  races.append(dict(race=rid,models=predictions,relative_speed_known=g['relative_known'],matched_speed_known=g['raw_known']))
 # Rank-1 confidence rule, ties not spike candidates; no system construction.
 candidates={}
 for k in models:
  eligible=[r for r in races if not r['models'][k]['top_tie']]
  candidates[k]=[dict(race=r['race'],number=r['models'][k]['rank'][0]['number'],score=r['models'][k]['rank'][0]['score'])
   for r in sorted(eligible,key=lambda r:(-r['models'][k]['rank'][0]['score'],r['race']))]
 out=dict(kind='camaro_shadow_lock_v1',date=date,track=card['track'],locked_at=now.isoformat(),captured_at=card['captured_at'],first_start_at=card['first_start_at'],
      card_sha256=digest(card),history_sha256=digest(past),history_rows=len(past),model_sha256={BASE:digest(old),NEW:digest(new)},races=races,spike_candidates=candidates,validated_for_play=False)
 out['lock_sha256']=digest(out);return out
def evaluate(lockdoc,results,*,now=None):
 doc=dict(lockdoc); hash0=doc.pop('lock_sha256');require(doc.get('kind')=='camaro_shadow_lock_v1' and digest(doc)==hash0,'Lock integrity check failed')
 now=now or dt.datetime.now(dt.timezone.utc)
 capture=dt.datetime.fromisoformat(doc['captured_at']); locked=dt.datetime.fromisoformat(doc['locked_at']);first=dt.datetime.fromisoformat(doc['first_start_at'])
 require(capture<=locked<first<now,'Invalid lock/evaluation times')
 rr=[r for r in results if r['date']==doc['date'] and r['track']==doc['track'] and not r['scratched']]
 results_by_race={}
 for r in rr:results_by_race.setdefault(r['race'],[]).append(r)
 scored=[];excluded=[]
 for race in doc['races']:
  rid=race['race']; a=results_by_race.get(rid,[])
  pred=race['models'][BASE]['rank']; expected={(r['number'],r['name']) for r in pred}
  actual={(r['number'],r['horse_name_raw']) for r in a}
  winners={r['number'] for r in a if r['place']==1}
  if len(a)!=len(actual) or expected!=actual or not winners:
   excluded.append(dict(race=rid,reason='missing result, duplicate or changed active field'));continue
  detail=dict(race=rid,winners=sorted(winners),models={})
  for k in (BASE,NEW):
   r=race['models'][k]['rank'];require({(x['number'],x['name']) for x in r}==expected,'Model field mismatch')
   p=np.asarray([x['score'] for x in r]);require(np.isfinite(p).all() and (p>0).all() and np.isclose(p.sum(),1),'Invalid scores')
   y=np.asarray([float(x['number'] in winners)/len(winners) for x in r]); m=metrics(p,y)
   detail['models'][k]=dict(zip(['top1','top3','logloss','brier'],m))
  scored.append(detail)
 aggregate={}
 for k in (BASE,NEW):
  aggregate[k]={metric:float(np.mean([r['models'][k][metric] for r in scored])) for metric in ('top1','top3','logloss','brier')} if scored else None
  candidates=doc['spike_candidates'][k][:2]; scored_by_race={r['race']:r for r in scored}
  # No replacement if candidate race is excluded; report unscorable.
  aggregate[k+'_spikes']=[dict(race=c['race'],number=c['number'],hit=(float(c['number'] in scored_by_race[c['race']]['winners'])/len(scored_by_race[c['race']]['winners']) if c['race'] in scored_by_race else None)) for c in candidates]
 return dict(kind='camaro_shadow_evaluation',lock_sha256=hash0,matched_races=len(scored),excluded=excluded,aggregate=aggregate,races=scored)
def load(p):return json.loads(Path(p).read_text())
def rows(p):
 with open(p) as f:return list(map(json.loads,f))
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='cmd',required=True)
 f=sub.add_parser('freeze-baseline');f.add_argument('history');f.add_argument('out')
 l=sub.add_parser('lock');l.add_argument('history');l.add_argument('card');l.add_argument('old');l.add_argument('new');l.add_argument('out')
 e=sub.add_parser('evaluate');e.add_argument('lock');e.add_argument('results');e.add_argument('out');a=p.parse_args()
 if a.cmd=='freeze-baseline':out=freeze_baseline(rows(a.history))
 elif a.cmd=='lock':out=lock(rows(a.history),load(a.card),load(a.old),load(a.new))
 else:out=evaluate(load(a.lock),rows(a.results))
 with open(a.out,'x') as f:json.dump(out,f,indent=2,ensure_ascii=False,allow_nan=False)
 print('Wrote',a.out)
