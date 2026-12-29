"""Private retrospective V75 replay. Public output contains aggregates only."""
import argparse
from collections import Counter, defaultdict
import json
from math import prod
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

from camaro_individual import features
from camaro_offset import forecasts
from iris_rank_replay import racekey

PRICE = 60  # öre, Swedish relaunch 2026
BUDGETS = (100, 200, 400)
CARDS = Path(__file__).with_name('camaro_v75_cards_20261229.json')


def rank(fields):
    if len(fields) != 7:
        raise ValueError('Seven legs required')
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
    return sorted(range(7), key=lambda i: (-sorted_scores[i][0], i))[:2]


def construct(sorted_scores, fixed, budget, ordinal=False):
    """Keep the highest product at each feasible exact row count."""
    if len(sorted_scores)!=7 or len(set(fixed))!=2 or not set(fixed)<=set(range(7)):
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


def grade(widths, ranks, fixed, budget):
    covered = [r<=k for r,k in zip(ranks, widths, strict=True)]
    limit = budget*100//PRICE
    if all(covered):
        cause = 'seven'
    elif prod(ranks)>limit:
        cause = 'rank_limit'
    elif any(ranks[i]!=1 for i in fixed):
        cause = 'single'
    elif prod(max(2,r) for i,r in enumerate(ranks) if i not in fixed)>limit:
        cause = 'minimum_width'
    else:
        cause = 'allocation'
    # Each included winner supplies one correct option, all others miss.
    counts = [1]
    for width, hit in zip(widths, covered, strict=True):
        new = [0]*(len(counts)+1)
        for i, count in enumerate(counts):
            new[i] += count*(width-int(hit))
            new[i+1] += count*int(hit)
        counts = new
    return dict(prize_rows=counts[5:], rows=prod(widths), cost_ore=PRICE*prod(widths), hits=sum(covered),
                missed_singles=sum(not covered[i] for i in fixed), cause=cause)


def simulate(fields, outcomes):
    order = rank(fields)
    scores = [p[ix] for p,ix in zip(fields,order,strict=True)]
    fixed = singles(scores)
    systems = {(kind,str(b)): construct(scores, fixed, b, kind=='ordinal')
               for kind in ('mass','ordinal') for b in BUDGETS}
    # First use of winners. A dead heat or unresolved result stops this fixture.
    if any(np.count_nonzero(y)!=1 for y in outcomes):
        raise ValueError('Requires one winner per race')
    ranks = [int(np.argmax(y[ix]))+1 for y,ix in zip(outcomes,order,strict=True)]
    return dict(top1=ranks.count(1), top3=sum(r<=3 for r in ranks),
                first=ranks[fixed[0]]==1, second=ranks[fixed[1]]==1,
                min_prefix_rows=prod(ranks),
                systems={kind:{b:grade(w,ranks,fixed,int(b)) for (k,b),w in systems.items()
                               if k==kind} for kind in ('mass','ordinal')})


def aggregate(cards):
    out = dict(rounds=len(cards), top1=sum(c['top1'] for c in cards),
               top3=sum(c['top3'] for c in cards), all_top3=sum(c['top3']==7 for c in cards),
               first=sum(c['first'] for c in cards), second=sum(c['second'] for c in cards),
               both=sum(c['first'] and c['second'] for c in cards))
    for kind in ('mass','ordinal'):
        out[kind] = {}
        for b in map(str,BUDGETS):
            items = [c['systems'][kind][b] for c in cards]
            out[kind][b] = dict(total_hits=sum(i['hits'] for i in items),
                                cost_ore=sum(i['cost_ore'] for i in items),
                                prize_rows=[sum(i['prize_rows'][j] for i in items) for j in range(3)],
                                distribution=dict(Counter(i['hits'] for i in items)),
                                reasons=dict(Counter(i['cause'] for i in items)))
    return out


def replay(rows, predictions, cards):
    active = defaultdict(list)
    for r in rows:
        if not r['scratched']:
            active[racekey(r)].append(r)
    keys = [(c['date'],c['track'],rid) for c in cards for rid in c['races']]
    if len(set(keys))!=7*len(cards):
        raise ValueError('Duplicate or missing event')
    result = {}
    for model, records in predictions.items():
        by_key = {(g['date'],g['track'],g['race']):(g,p) for g,p in records}
        rounds = {}
        for card in cards:
            fields, outcomes = [], []
            for rid, winner in zip(card['races'], card['winners'], strict=True):
                key = card['date'],card['track'],rid
                g,p = by_key[key]
                entrants = sorted(active[key], key=lambda r:r['number'])
                if [r['number'] for r in entrants if r['place']==1] != [winner]:
                    raise ValueError('Published result differs from archive')
                y = np.array([int(r['place']==1) for r in entrants])
                np.testing.assert_array_equal(y,g['y'])
                if len(p)!=len(entrants):
                    raise ValueError('Field changed')
                fields.append(p)
                outcomes.append(y)
            rounds[card['date']+' '+card['track']] = simulate(fields,outcomes)
        result[model] = dict(summary=aggregate(list(rounds.values())), rounds=rounds)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('history')
    args = parser.parse_args()
    with open(args.history, encoding='utf-8') as stream:
        rows = [r for r in map(json.loads, stream) if '2026-01-01'<=r['date']<'2026-12-28']
    with threadpool_limits(limits=1):
        output = replay(rows, forecasts(features(rows),12), json.loads(CARDS.read_text()))
        print(json.dumps(output,indent=2,allow_nan=False))
