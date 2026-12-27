"""Research only: choose rank-1 candidates after a fixed ranker, without market.
One/two candidates per ordinary track-day (>=7 races), not a V75 replay.
Meta-training Sep-Oct walk-forward predictions, Nov rule selection, Dec diagnostic.
"""
import argparse, collections, json, math
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from camaro_longitudinal_research import prep_extended, CANDIDATES, ALL_NAMES
from iris_rank_replay import fit,predict
IDX=CANDIDATES['all_extended']
RISK=['prior_coverage','relative_coverage','matched_coverage','gallop','recent_gallop','days_since_start',
      'recent_start_count','prior_clean_finish','finish_consistency','elo','driver_residual','driver_coverage','trainer_residual','trainer_coverage']
NAMES=['logit_top','log_ratio','normalized_entropy','log_field_size']+RISK
def feature(g,p):
 n=len(p);order=np.argsort(-p,kind='stable');a,b=order[:2];top=float(p[a]);second=float(p[b])
 if abs(top-second)<=1e-12:return None
 x=[math.log(top/max(1-top,1e-15)),math.log(top/max(second,1e-15)),float(-p@np.log(p))/math.log(n),math.log(n)]
 x.extend(float(g['x'][a,ALL_NAMES.index(k)]) for k in RISK)
 return dict(x=x,top=top,gap=top-second,y=float(g['y'][a]),date=g['date'],track=g['track'])
def preds(games,train_start,train_end,stop):
 tr=[g for g in games if train_start<=g['date']<train_end]; test=[g for g in games if train_end<=g['date']<stop]
 b=fit(tr,IDX); out=[]
 for g in test:
  f=feature(g,predict(g,b,IDX))
  # Card race count needs full card (ties only absent from candidate set).
  out.append(f or dict(date=g['date'],track=g['track'],tie=True))
 return out
def fit_meta(rows,kind):
 cols=list(range(4)) if kind=='calibrated' else list(range(len(NAMES)))
 rs=[r for r in rows if not r.get('tie')]
 x=np.asarray([r['x'] for r in rs])[:,cols];y=np.asarray([r['y'] for r in rs])
 mu=x.mean(axis=0);std=np.maximum(x.std(axis=0),.05); z=np.column_stack([np.ones(len(x)),(x-mu)/std])
 def objective(b):
  v=z@b;pen=np.r_[0.,b[1:]]
  return float(np.sum(np.logaddexp(0,v)-y*v)+5*np.dot(pen,pen)),z.T@(expit(v)-y)+10*pen
 opt=minimize(objective,np.zeros(z.shape[1]),jac=True,method='L-BFGS-B',options={'maxiter':400})
 if not opt.success:raise RuntimeError(opt.message)
 return dict(kind=kind,columns=cols,mean=mu.tolist(),std=std.tolist(),coef=opt.x.tolist())
def confidence(row,kind,param=None):
 if kind=='top':return row['top']
 if kind=='gap':return row['gap']
 x=np.asarray(row['x'])[param['columns']];z=np.r_[1.,(x-np.asarray(param['mean']))/np.asarray(param['std'])]
 return float(expit(z@np.asarray(param['coef'])))
def evaluation(rows,methods,params):
 groups=collections.defaultdict(list)
 for r in rows:groups[(r['date'],r['track'])].append(r)
 groups={k:v for k,v in groups.items() if len(v)>=7 and sum(not r.get('tie') for r in v)>=2}
 out={}
 for name in methods:
  first=[];second=[]; allscores=[]; allobs=[]
  for key,rs in sorted(groups.items()):
   ranked=sorted([r for r in rs if not r.get('tie')],key=lambda r:-confidence(r,name,params.get(name)))
   first.append(ranked[0]['y']);second.append(ranked[1]['y'])
   if name!='gap':
    allscores.extend(confidence(r,name,params.get(name)) for r in ranked);allobs.extend(r['y'] for r in ranked)
  metrics=dict(days=len(first),one_precision=float(np.mean(first)),two_precision=float(np.mean(first+second)),two_both=float(np.mean(np.asarray(first)*np.asarray(second))))
  if allscores:
   p=np.clip(allscores,1e-12,1-1e-12);y=np.asarray(allobs)
   metrics['binary_logloss']=float(np.mean(-y*np.log(p)-(1-y)*np.log(1-p)))
  out[name]=metrics
 return out
def run(rows):
 games,_=prep_extended(rows)
 sep=preds(games,'2026-07-01','2026-09-01','2026-10-01')
 octo=preds(games,'2026-08-01','2026-10-01','2026-11-01')
 nov=preds(games,'2026-09-01','2026-11-01','2026-12-01')
 dec=preds(games,'2026-10-01','2026-12-01','2027-01-01')
 methods=['top','gap','calibrated','risk']
 params={k:fit_meta(sep+octo,k) for k in ('calibrated','risk')}
 validation=evaluation(nov,methods,params)
 # Choose on one candidate per track-day; exact ties favor simpler rule.
 selected=max(methods,key=lambda k:(validation[k]['one_precision'],-methods.index(k)))
 frozen={k:fit_meta(sep+octo+nov,k) for k in ('calibrated','risk')}
 out=evaluation(dec,['top','gap']+([selected] if selected not in ('top','gap') else []),frozen)
 return dict(meta_train_races=len(sep+octo),nov_races=len(nov),dec_races=len(dec),validation=validation,
     selected=selected,december=out,feature_names=NAMES,selected_params=frozen.get(selected),rules='one or two highest candidates per track-day with >=7 ordinary races, not V75')
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('jsonl');a=p.parse_args()
 with open(a.jsonl) as f:rows=list(map(json.loads,f))
 print(json.dumps(run(rows),indent=2))
