"""Private V75 preview and paired post-race audit. No training at prediction time."""
from collections import Counter
from datetime import datetime, timezone
import json
from math import prod
import sys
import numpy as np
from scipy.special import expit
from camaro_capacity_shadow import params, REFERENCE, FROZEN, coefficients, verify
from camaro_capacity import VARIANTS
from camaro_freeze6 import IDX, NAMES, PROFILE, features
from camaro_shadow import load, rows, require, validate, digest
from camaro_singles import allocation, choose
from iris_rank_replay import predict, metrics

SIX = '141c3787cc2686c799ba40e4af8bd29824bee5e1e98d7a034f862b96e29528c5'
MODELS = ['Original','Converted','6M']


def plans(races, budget):
    fields = [r['field'] for r in races]
    scores = [np.array([e['6M'] for e in f]) for f in fields]
    candidates = sorted((i for i,p in enumerate(scores) if p[0]-p[1]>1e-12),
                        key=lambda i:(-scores[i][0],i))
    systems = {}
    for letter,rule,n in zip('ABCD',['one','two','three','lock'],[1,2,3,2]):
        if len(candidates)<n:
            continue
        fixed, lock = choose(scores,candidates,rule)
        widths = allocation(scores,fixed,lock,budget*100//60)
        if any(k<len(p) and p[k-1]-p[k]<=1e-12 for p,k in zip(scores,widths)):
            continue
        systems[letter] = dict(rows=prod(widths),ore=60*prod(widths),
            picks=[[e['number'] for e in f[:k]] for f,k in zip(fields,widths)])
    return [i+1 for i in candidates], systems


def lock(history, card, budget=100):
    fixtures = validate(card)
    past = [r for r in history if r['date']<card['date']]
    require(len(card['races'])==7 and type(budget)==int and budget>=39,'Invalid V75 or budget')
    first = datetime.fromisoformat(card['first_start_at'])
    captured = datetime.fromisoformat(card['captured_at'])
    require(captured<=datetime.now(timezone.utc)<first,'Outside lock window')
    six = params('camaro_6m_frozen_20261229.json',SIX)
    require(six['features']==NAMES,'Wrong 6M schema')
    ref = params('camaro_longitudinal_frozen.json',REFERENCE)
    beta = np.array(six['coefficients'])
    gait = six['gait']
    starts = Counter(r['horse_name_raw'] for r in past if not r['scratched'])
    games = [g for g in features(past+fixtures) if g['date']==card['date']]
    races = []
    for rid,g in zip(sorted({r['race'] for r in fixtures}),games,strict=True):
        field = [r for r in fixtures if r['race']==rid]
        require(g['race']==rid and len(field)==len(g['x']),'Misaligned field')
        p = [predict(g,np.array(ref['coefficients']),VARIANTS['extended']),
             predict(g,coefficients(),VARIANTS['converted']),predict(g,beta,IDX)]
        risk = expit(g['context']@gait['weights']+gait['intercept'])
        entries = []
        order = np.argsort(-p[-1],kind='stable')
        for i in order:
            r = field[i]
            w = g['x'][i,PROFILE[-1]]
            entries.append(dict(number=r['number'],name=r['horse_name_raw'],spot=r['spot'],
                distance=r['distance_m'],starts=starts[r['horse_name_raw']],risk=float(risk[i]),
                direct=int(g['support'][i,0]),converted=int(g['support'][i,1]),
                repeat=float(g['x'][i,PROFILE[2]]/w) if w else None,
                **{m:float(v[i]) for m,v in zip(MODELS,p)}))
        delta = (g['x'][order[0],IDX]-g['x'][order[1],IDX])*beta
        leaders = {m:[e['number'] for e in entries if max(v)-e[m]<=1e-12]
                   for m,v in zip(MODELS,p)}
        races.append(dict(race=rid,method=g['method'],field=entries,leaders=leaders,
            gap=entries[0]['6M']-entries[1]['6M'],delta=dict(zip(NAMES,delta.tolist()))))
    candidates,systems = plans(races,budget)
    now = datetime.now(timezone.utc)
    require(captured<=now<first,'Too late')
    out = dict(kind='camaro_preview_v1',validated_for_play=False,card=card,
        history_through=max(r['date'] for r in past),history_sha256=digest(past),
        models=dict(zip(MODELS,[REFERENCE,FROZEN,SIX])),locked_at=now.isoformat(),
        races=races,candidates=candidates,systems=systems,budget=budget)
    return dict(out,lock_sha256=digest(out))


def evaluate(doc, results):
    key = verify(doc)
    card = doc['card']
    require(doc['kind']=='camaro_preview_v1' and datetime.fromisoformat(card['captured_at'])
            <=datetime.fromisoformat(doc['locked_at'])<datetime.fromisoformat(card['first_start_at'])
            <datetime.now(timezone.utc),'Invalid preview or evaluation time')
    matched, excluded, hits = [], [], Counter()
    for i,r in enumerate(doc['races']):
        actual = [a for a in results if not a['scratched'] and
                  (a['date'],a['track'],a['race'])==(card['date'],card['track'],r['race'])]
        winners = {a['number'] for a in actual if a['place']==1}
        f = r['field']
        if not winners or len(actual)!=len(f) or {(a['number'],a['horse_name_raw']) for a in actual}!={
                (e['number'],e['name']) for e in f}:
            excluded.append(i+1)
            continue
        y = np.array([float(e['number'] in winners)/len(winners) for e in f])
        values = {m:dict(zip(['top1','top3','logloss','brier'],
                   metrics(np.array([e[m] for e in f]),y))) for m in MODELS}
        matched.append(dict(leg=i+1,winners=sorted(winners),scores=values))
        for letter,s in doc['systems'].items():
            hits[letter]+=int(bool(winners.intersection(s['picks'][i])))
    return dict(source=key,matched=matched,excluded=excluded,hits=None if excluded else dict(hits))


if __name__=='__main__':
    cmd,a,b,dest = sys.argv[1:]
    require(cmd in ('lock','evaluate'),'Use lock or evaluate')
    result = lock(rows(a),load(b)) if cmd=='lock' else evaluate(load(a),rows(b))
    with open(dest,'x') as out:
        json.dump(result,out,ensure_ascii=False,indent=2,allow_nan=False)
