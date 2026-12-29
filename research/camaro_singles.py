"""Offline strategy replay. Never pass outcomes into allocation or candidate selection."""
import argparse
from collections import Counter, defaultdict
import json
from math import prod
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

import camaro_v75 as v75
import camaro_v85 as v85
from camaro_individual import features
from camaro_offset import forecasts
from iris_rank_replay import racekey

RULES = ('one', 'two', 'three', 'lock', 'dynamic')
MODELS = ('6p_soft', 'converted', 'extended')


def allocation(scores, fixed, lock, limit):
    dp = {1:(1., ())}
    for i, p in enumerate(scores):
        prefix = np.cumsum(p)/p.sum()
        nxt = {}
        for rows, (utility, widths) in dp.items():
            if i in fixed:
                options = [1]
            elif i == lock:
                options = [2]
            else:
                options = range(2,min(len(p),limit//rows)+1)
            for k in options:
                count = k*rows
                if count <= limit:
                    value = float(utility*prefix[k-1])
                    if count not in nxt or value > nxt[count][0]:
                        nxt[count] = value, widths+(k,)
        dp = nxt
    if not dp:
        raise ValueError('Insufficient budget')
    return max(dp.items(), key=lambda item:(item[1][0],-item[0]))[1][1]


def choose(scores, candidates, rule):
    if rule == 'dynamic':
        n = sum(scores[i][0] >= .40 for i in candidates[:3])
    else:
        n = dict(one=1,two=2,three=3,lock=1)[rule]
    return candidates[:n], candidates[1] if rule == 'lock' else None


def plans(pool, fields):
    order = pool.rank(fields)
    scores = [p[ix] for p,ix in zip(fields,order,strict=True)]
    candidates = sorted(range(len(scores)),key=lambda i:(-scores[i][0],i))
    result = {}
    for rule in RULES:
        fixed, lock = choose(scores,candidates,rule)
        if fixed:
            result[rule] = {str(b):allocation(scores,fixed,lock,b*100//pool.PRICE)
                            for b in v75.BUDGETS}
    return order, candidates, result


def evaluate(pool, fields, outcomes):
    order, candidates, systems = plans(pool,fields)
    ranks = [int(np.flatnonzero(y[ix])[0])+1 for y,ix in zip(outcomes,order,strict=True)]
    second = candidates[1]
    result = {}
    for rule, budgets in systems.items():
        result[rule] = {}
        for b,w in budgets.items():
            ref = systems['two'][b]
            hits = [r<=k for r,k in zip(ranks,w)]
            other = [int(h)-int(r<=k) for i,(h,r,k) in enumerate(zip(hits,ranks,ref))
                     if i != second]
            result[rule][b] = dict(rows=prod(w),hits=sum(hits),singles=w.count(1),
                survived=all(h for h,k in zip(hits,w) if k==1),
                second_hit=hits[second], other_gains=other.count(1), other_losses=other.count(-1))
    return result


def summarize(rounds, price, legs):
    out = {}
    for rule in RULES:
        played = [r for r in rounds.values() if rule in r]
        out[rule] = {}
        for b in map(str,v75.BUDGETS):
            a = [r[rule][b] for r in played]
            base = [r['two'][b] for r in played]
            delta = [x['hits']-y['hits'] for x,y in zip(a,base)]
            out[rule][b] = dict(n=len(a), singles=dict(Counter(x['singles'] for x in a)),
                survived=sum(x['survived'] for x in a), cost_ore=sum(x['rows']*price for x in a),
                distribution=dict(Counter(x['hits'] for x in a)), total=sum(x['hits'] for x in a),
                full=sum(x['hits']==legs for x in a), near=sum(x['hits']>=legs-1 for x in a),
                matched_two=sum(x['hits'] for x in base), matched_full=sum(x['hits']==legs for x in base),
                matched_near=sum(x['hits']>=legs-1 for x in base),
                better=sum(d>0 for d in delta), worse=sum(d<0 for d in delta),
                second_saved=sum(x['second_hit'] and not y['second_hit'] for x,y in zip(a,base)),
                other_gains=sum(x['other_gains'] for x in a), other_losses=sum(x['other_losses'] for x in a))
    return out


def run(rows, predictions):
    active = defaultdict(list)
    for r in rows:
        if not r['scratched']:
            active[racekey(r)].append(r)
    results = {}
    for name,pool,legs in [('V75',v75,7),('V85',v85,8)]:
        cards = json.loads(pool.CARDS.read_text())
        previous = json.loads(Path(__file__).with_name('camaro_'+name.lower()+'_metrics_20261229.json').read_text())
        if legs==8:
            previous = previous['models']
        results[name] = {}
        for model in MODELS:
            idx = {(g['date'],g['track'],g['race']):(g,p) for g,p in predictions[model]}
            rounds = {}
            for card in cards:
                fields, outcomes = [], []
                key = card['date']+' '+card['track']
                for rid,winners in zip(card['races'],card['winners'],strict=True):
                    race = card['date'],card['track'],rid
                    g,p = idx[race]
                    rr = sorted(active[race],key=lambda r:r['number'])
                    if [r['number'] for r in rr if r['place']==1] != ([winners] if legs==7 else winners):
                        raise ValueError('Unmatched result')
                    y = np.array([int(r['place']==1) for r in rr])
                    np.testing.assert_array_equal(y/y.sum(),g['y'])
                    fields.append(p)
                    outcomes.append(y)
                item = evaluate(pool,fields,outcomes)
                for b,x in item['two'].items():
                    old = previous[model]['rounds'][key]['systems']['mass'][b]
                    if any(old[k]!=x[k] for k in ('rows','hits')):
                        raise ValueError('Reference result changed')
                rounds[key] = item
            results[name][model] = dict(summary=summarize(rounds,pool.PRICE,legs),
                                         rounds=rounds)
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('history')
    args = parser.parse_args()
    with open(args.history, encoding='utf-8') as stream:
        rows = [r for r in map(json.loads,stream) if '2026-01-01'<=r['date']<'2026-12-28']
    with threadpool_limits(limits=1):
        output = run(rows,forecasts(features(rows),12))
    print(json.dumps(output,allow_nan=False))
