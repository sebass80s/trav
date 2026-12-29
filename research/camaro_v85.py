"""V85 only. Full price, eight legs. Only aggregate outputs."""
import argparse
from collections import Counter, defaultdict
import json
from math import prod
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

from camaro_individual import features
from camaro_offset import forecasts
from camaro_opponents import comparison, forecast, opponents
from camaro_v75 import BUDGETS
from iris_rank_replay import racekey

PRICE = 50
CARDS = Path(__file__).with_name('camaro_v85_cards_20261229.json')
def rank(fields):
    if len(fields) != 8:
        raise ValueError('Eight legs required')
    ranked = []
    for p in fields:
        p = np.asarray(p)
        if len(p)<2 or not (p>0).all() or not np.isclose(p.sum(), 1):
            raise ValueError('Invalid scores')
        ids = np.argsort(-p)
        if np.any(np.abs(np.diff(p[ids])) <= 1e-12):
            raise ValueError('Ambiguous rank, review separately')
        ranked.append(ids)
    return ranked


def singles(sorted_scores):
    return sorted(range(8), key=lambda i: (-sorted_scores[i][0], i))[:2]


def construct(sorted_scores, fixed, budget, ordinal=False):
    """Keep the highest product at each feasible exact row count."""
    if len(sorted_scores)!=8 or len(set(fixed))!=2 or not set(fixed)<=set(range(8)):
        raise ValueError('Invalid card or singles')
    limit = budget*100//PRICE
    dp = {1:(1., ())}
    for i, p in enumerate(sorted_scores):
        weights = np.arange(len(p), 0, -1) if ordinal else np.asarray(p)
        prefix = np.cumsum(weights)/weights.sum()
        nxt = {}
        for rows, (utility, widths) in dp.items():
            options = [1] if i in fixed else range(2, min(len(p), limit//rows)+1)
            for k in options:
                count = rows*k
                if count <= limit:
                    candidate = (float(utility*prefix[k-1]), widths+(k,))
                    if count not in nxt or candidate[0] > nxt[count][0]:
                        nxt[count] = candidate
        dp = nxt
    if not dp:
        raise ValueError('Insufficient budget for fixed structure')
    return max(dp.items(), key=lambda item:(item[1][0], -item[0]))[1][1]



def grade(w, ranks, fixed, budget):
    # Number of distinct included winners per leg, including dead heats.
    hits = [sum(i<=k for i in rr) for rr,k in zip(ranks,w,strict=True)]
    best = [min(rr) for rr in ranks]
    limit = budget*100//PRICE
    if all(hits):
        cause = 'eight'
    elif prod(best)>limit:
        cause = 'rank_limit'
    elif any(not hits[i] for i in fixed):
        cause = 'single'
    elif prod(max(2,r) for i,r in enumerate(best) if i not in fixed)>limit:
        cause = 'minimum_width'
    else:
        cause = 'allocation'
    return dict(rows=prod(w), hits=sum(bool(n) for n in hits), cause=cause)


def simulate(fields, outcomes):
    order = rank(fields)
    scores = [p[ix] for p,ix in zip(fields,order,strict=True)]
    fixed = singles(scores)
    systems = {(kind,b):construct(scores,fixed,b,kind=='ordinal')
               for kind in ('mass','ordinal') for b in BUDGETS}
    ranks = [(np.flatnonzero(y[ix])+1).tolist() for y,ix in zip(outcomes,order,strict=True)]
    best = [min(rr) for rr in ranks]
    return dict(top1=best.count(1), top3=sum(r<=3 for r in best), deep=sum(r>=6 for r in best),
                first=best[fixed[0]]==1, second=best[fixed[1]]==1,
                min_rows=prod(best),
                systems={kind:{str(b):grade(systems[kind,b], ranks,fixed,b) for b in BUDGETS}
                         for kind in ('mass','ordinal')})


def aggregate(rounds):
    out = {k:sum(c[k] for c in rounds) for k in ('top1','top3','deep','first','second')}
    out.update(n=len(rounds), all_top3=sum(c['top3']==8 for c in rounds),
               both=sum(c['first'] and c['second'] for c in rounds))
    for kind in ('mass','ordinal'):
        out[kind] = {}
        for b in map(str,BUDGETS):
            items = [c['systems'][kind][b] for c in rounds]
            out[kind][b] = dict(total_hits=sum(i['hits'] for i in items),
                                cost_ore=sum(i['rows']*PRICE for i in items),
                                distribution=dict(Counter(i['hits'] for i in items)),
                                reasons=dict(Counter(i['cause'] for i in items)))
    return out


def replay(rows, predictions, cards):
    active = defaultdict(list)
    for r in rows:
        if not r['scratched']:
            active[racekey(r)].append(r)
    keys = [(c['date'],c['track'],rid) for c in cards for rid in c['races']]
    if len(set(keys))!=8*len(cards):
        raise ValueError('Duplicate or missing event')
    output, index = {}, {}
    for model, records in predictions.items():
        by_key = {(g['date'],g['track'],g['race']):(g,p) for g,p in records}
        index[model] = by_key
        rounds = {}
        for card in cards:
            fields, outcomes = [], []
            for rid, winners in zip(card['races'], card['winners'], strict=True):
                key = card['date'],card['track'],rid
                g,p = by_key[key]
                entrants = sorted(active[key], key=lambda r:r['number'])
                if [r['number'] for r in entrants if r['place']==1] != winners:
                    raise ValueError('Published result differs from archive')
                y = np.array([int(r['place']==1) for r in entrants])
                np.testing.assert_array_equal(y/y.sum(),g['y'])
                if len(p)!=len(entrants):
                    raise ValueError('Field changed')
                fields.append(p)
                outcomes.append(y)
            rounds[card['date']+' '+card['track']] = simulate(fields,outcomes)
        output[model] = dict(summary=aggregate(list(rounds.values())), rounds=rounds)
    analyses = {}
    for name, ids in [('v85',keys), ('all',[k for k in index['6p_soft'] if k[0]<'2026-12-01']),
                      ('december',[k for k in index['6p_soft'] if k[0]>='2026-12-01'])]:
        if ids:
            analyses[name] = comparison(*[[index[m][k] for k in ids] for m in ['6p_soft','opponents']])
    return dict(models=output, analyses=analyses)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('history')
    parser.add_argument('--december',action='store_true')
    args = parser.parse_args()
    stop = 12 if args.december else 11
    end = '2026-12-28' if args.december else '2026-12-01'
    with open(args.history, encoding='utf-8') as stream:
        rows = [r for r in map(json.loads, stream) if '2026-01-01'<=r['date']<end]
    with threadpool_limits(limits=1):
        games = features(rows)
        predictions = forecasts(games,stop)
        opponents(games,rows)
        predictions['opponents'] = forecast(games,stop)
        output = replay(rows,predictions,json.loads(CARDS.read_text()))
        print(json.dumps(output,allow_nan=False))
