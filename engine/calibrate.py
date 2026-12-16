"""Chronological offline calibration experiment; one frozen model version per archive."""
import argparse
import json
import math
from datetime import date
from statistics import mean

GRID = (0, .25, .5, 1, 2, 4, 8, 16)
MIN_TRAIN = 100
MIN_TEST = 50


def require(ok, message):
    if not ok:
        raise ValueError(message)


def probabilities(scores, beta):
    require(len(scores) >= 2 and all(type(x) in (float,int) and math.isfinite(x) and 0 <= x <= 100 for x in scores), 'bad scores')
    require(beta in GRID, 'unknown beta')
    z = [beta * x / 100 for x in scores]
    m = max(z)
    exp = [math.exp(x-m) for x in z]
    return [x/sum(exp) for x in exp]


def validate(doc):
    require(isinstance(doc['version'],str) and bool(doc['version']), 'version required')
    require(doc['kind'] in ('synthetic','historical'), 'declare dataset kind')
    seen=set(); result=[]
    for r in doc['races']:
        day=date.fromisoformat(r['date']); cutoff=date.fromisoformat(r['as_of'])
        require(cutoff < day, 'snapshot must precede race day')
        require(isinstance(r['id'],str) and r['id'] and r['id'] not in seen, 'duplicate race id'); seen.add(r['id'])
        require(bool(r.get('snapshot_source')) and bool(r.get('outcome_source')), 'missing provenance')
        entries=r['entries']; ids=[e['number'] for e in entries]
        require(all(type(n) is int and n>0 for n in ids) and len(ids)==len(set(ids)), 'bad entrant ids')
        require(len(ids)>=2 and type(r['winner']) is int and r['winner'] in ids, 'invalid winner')
        scores=[e['score'] for e in entries]; probabilities(scores,0)
        market=[e.get('market_share') for e in entries]
        direct=[e.get('market_probability') for e in entries]
        if any(x is not None for x in direct):
            require(all(x is None for x in market), 'mixed market representations')
            require(bool(r.get('market_source')), 'missing market provenance')
            require(all(type(x) in (int,float) and math.isfinite(x) and 0<x<=1 for x in direct), 'incomplete or invalid market probabilities')
            require(math.isclose(sum(direct),1,abs_tol=1e-9,rel_tol=0), 'market probabilities do not sum to one')
            market=direct
        elif any(x is not None for x in market):
            require(all(type(x) in (int,float) and math.isfinite(x) and 0<=x<=100 for x in market), 'incomplete or invalid market')
            require(abs(sum(market)-100)<=len(ids)*.5+1e-8, 'market share total inconsistent with rounding')
            # Nonzero pseudocount for rounded zeros, explicitly an approximation.
            adjusted=[max(x,.25) for x in market];market=[x/sum(adjusted) for x in adjusted]
        else:market=None
        result.append((day,scores,ids.index(r['winner']),market))
    require(bool(result),'empty archive')
    return result


def metrics(rows, predictor):
    losses=[]; briers=[]
    for _,scores,w,market in rows:
        p=predictor(scores,market)
        losses.append(-math.log(p[w])); briers.append(sum((v-(i==w))**2 for i,v in enumerate(p)))
    return {'races':len(rows),'log_loss':mean(losses),'brier_multiclass':mean(briers)} if rows else None


def experiment(doc, split_date):
    rows=validate(doc); split=date.fromisoformat(split_date)
    train=[r for r in rows if r[0]<split]; test=[r for r in rows if r[0]>=split]
    report={'version':doc['version'],'kind':doc['kind'],'split_date':split.isoformat(),'train_races':len(train),'holdout_races':len(test),'validated_for_play':False}
    if len(train)<MIN_TRAIN or len(test)<MIN_TEST or len({r[0] for r in train})<10 or len({r[0] for r in test})<5:
        return dict(report,status='insufficient_history')
    losses=[(metrics(train,lambda s,m:probabilities(s,b))['log_loss'],b) for b in GRID]
    beta=min(losses)[1]
    model=lambda s,m:probabilities(s,beta)
    uniform=lambda s,m:probabilities(s,0)
    common=[r for r in test if r[3] is not None]
    return dict(report,status='offline_experiment',beta=beta,training_grid=[{'beta':b,'log_loss':v} for v,b in losses],holdout={'model':metrics(test,model),'uniform':metrics(test,uniform)},market_common={'model':metrics(common,model),'uniform':metrics(common,uniform),'market':metrics(common,lambda s,m:m)})


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive');p.add_argument('--split-date',required=True);a=p.parse_args()
    with open(a.archive,encoding='utf-8') as f:doc=json.load(f)
    print(json.dumps(experiment(doc,a.split_date),indent=2,allow_nan=False))
