"""Offline payout accounting for the previously specified singles replay."""
import argparse
import csv
from collections import defaultdict, Counter
from itertools import product
import json
from math import prod
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

from camaro_singles import MODELS, plans, v75, v85, forecasts, features, racekey

EXCLUDED = '2026-11-21'


def row_counts(widths, correct):
    counts = [1]
    for width, n in zip(widths, correct, strict=True):
        if not 0 <= n <= width or width < 1:
            raise ValueError('Invalid number of winning options')
        updated = [0]*(len(counts)+1)
        for hits, count in enumerate(counts):
            updated[hits] += (width-n)*count
            updated[hits+1] += n*count
        counts = updated
    if sum(counts) != prod(widths):
        raise ValueError('Inconsistent row count')
    return counts


def settle(widths, selected, price, dividends):
    counts = row_counts(widths, [sum(leg) for leg in selected])
    check = Counter(map(sum, product(*selected)))
    if any(v != check[i] for i,v in enumerate(counts)):
        raise ValueError('Exhaustive enumeration mismatch')
    cost = sum(counts)*price
    out = dict(rows=sum(counts), cost_ore=cost, best=max(check))
    for k in range(5,len(counts)):
        rate = dividends[str(k)]
        if type(rate) is not int or rate < 0:
            raise ValueError('Invalid dividend')
        out[f'rows_{k}'] = counts[k]
        out[f'sek_{k}'] = counts[k]*rate
    gross = sum(out[f'sek_{k}'] for k in range(5,len(counts)))
    out.update(gross_sek=gross, net_ore=gross*100-cost)
    return out


def ledger(rows, predictions):
    dividends = json.loads(Path(__file__).with_name('camaro_payouts_20261229.json').read_text())
    reference = json.loads(Path(__file__).with_name('camaro_singles_metrics_20261229.json').read_text())
    active = defaultdict(list)
    for r in rows:
        if not r['scratched']:
            active[racekey(r)].append(r)
    result = []
    for name,pool in [('V75',v75),('V85',v85)]:
        cards = json.loads(pool.CARDS.read_text())
        for model in MODELS:
            idx = {(g['date'],g['track'],g['race']):(g,p) for g,p in predictions[model]}
            for card in cards:
                keys = [(card['date'],card['track'],rid) for rid in card['races']]
                fields = [idx[key][1] for key in keys]
                order, _, systems = plans(pool,fields)
                payout = dividends[card['date']]
                if (payout['pool'],payout['track']) != (name.lower(),card['track']):
                    raise ValueError('Wrong event')
                won = []
                for key, winners, ids in zip(keys,card['winners'],order,strict=True):
                    rr = sorted(active[key],key=lambda r:r['number'])
                    if len(rr)!=len(ids) or [r['number'] for r in rr if r['place']==1] != (
                            [winners] if name=='V75' else winners):
                        raise ValueError('Wrong field or result')
                    y = np.array([int(r['place']==1) for r in rr])
                    np.testing.assert_array_equal(y/y.sum(),idx[key][0]['y'])
                    won.append(y[ids].tolist())
                for rule, budgets in systems.items():
                    for b,w in budgets.items():
                        selected = [leg[:k] for leg,k in zip(won,w,strict=True)]
                        x = settle(w,selected,pool.PRICE,payout['sek'])
                        if x['cost_ore'] > int(b)*100:
                            raise ValueError('Budget overrun')
                        result.append(dict(pool=name, model=model, rule=rule, cap=int(b),
                                           date=card['date'], track=card['track'], **x))
    for (pool, model, rule, cap), group in grouped(result).items():
        old = reference[pool][model]['summary'][rule][str(cap)]
        if (len(group)!=old['n'] or sum(x['cost_ore'] for x in group)!=old['cost_ore']
                or Counter(str(x['best']) for x in group)!=old['distribution']):
            raise ValueError('Changed singles replay')
    if len(result)!=1485:
        raise ValueError('Incomplete replay')
    return result


def grouped(records):
    groups = defaultdict(list)
    for x in records:
        groups[x['pool'], x['model'], x['rule'], x['cap']].append(x)
    return groups


def summary(records):
    for (pool, model, rule, cap), group in grouped(records).items():
        for variant in (['all','exclude_card','exclude_eight'] if pool=='V85' else ['all']):
            selected = [x for x in group if variant!='exclude_card' or x['date']!=EXCLUDED]
            cost = sum(x['cost_ore'] for x in selected)
            gross = sum(x['gross_sek'] for x in selected)
            if variant=='exclude_eight':
                gross -= sum(x['sek_8'] for x in selected if x['date']==EXCLUDED)
            net = 100*gross-cost
            out = dict(pool=pool,model=model,rule=rule,cap=cap,scenario=variant,
                       rounds=len(selected),cost_ore=cost,gross_sek=gross,net_ore=net,
                       roi_pct=round(100*net/cost,3) if cost else None)
            for k in range(5,9):
                for prefix in ('rows_','sek_'):
                    key = prefix+str(k)
                    out[key] = sum(x.get(key,0) for x in selected
                                   if not (variant=='exclude_eight' and k==8 and x['date']==EXCLUDED))
            yield out


def save(records, path):
    with open(path,'x',encoding='utf-8',newline='') as stream:
        writer = csv.DictWriter(stream,fieldnames=list(dict.fromkeys(k for x in records for k in x)),
                                lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('history')
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    with open(args.history, encoding='utf-8') as stream:
        rows = [r for r in map(json.loads,stream) if '2026-01-01'<=r['date']<'2026-12-28']
    with threadpool_limits(limits=1):
        records = ledger(rows,forecasts(features(rows),12))
    args.output.mkdir(exist_ok=True)
    save(records,args.output/'ledger.csv')
    save(list(summary(records)),args.output/'summary.csv')
