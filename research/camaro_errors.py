"""Aggregate diagnostics only. History and per-entry data stay private."""
import argparse
from collections import Counter, defaultdict
from itertools import groupby
import json

import numpy as np
from threadpoolctl import threadpool_limits

from camaro_individual import PROFILE, features
from camaro_longitudinal_research import ALL_NAMES, _group_dates
from camaro_windows import fold
from iris_rank_replay import racekey

PRIMARY = '6p_soft'
MODELS = [PRIMARY, '2c_soft', 'extended']


def prior_counts(rows):
    counts, blocked, result = Counter(), set(), {}
    for _, rr in sorted(_group_dates(rows).items()):
        today = Counter(r['horse_name_raw'] for r in rr)
        blocked.update(k for k, v in today.items() if v > 1)
        for key, race in groupby(sorted(rr, key=lambda r: (*racekey(r), r['number'])), racekey):
            result[key] = [-1 if r['horse_name_raw'] in blocked else counts[r['horse_name_raw']]
                           for r in race]
        counts.update(today)
    return result


def ranks(p):
    # Rows are entrants, columns are 1, 2-3, 4-5, 6+. Average across ties.
    diff = p[None, :] - p[:, None]
    above = (diff > 1e-12).sum(axis=1)
    tied = (np.abs(diff) <= 1e-12).sum(axis=1)
    cumulative = np.clip((np.array([1, 3, 5])-above[:, None])/tied[:, None], 0, 1)
    return np.diff(np.column_stack((np.zeros(len(p)), cumulative, np.ones(len(p)))), axis=1)


def direction(delta, threshold):
    return 'up' if delta >= threshold-1e-10 else 'down' if delta <= -threshold+1e-10 else 'flat'


def tags(g, i, count):
    x = g['x'][i]
    n = int(g['support'][i, 1])
    weight = x[PROFILE[5]]
    if g['method'] == 'volt':
        handicap = g['x'][:, ALL_NAMES.index('volt_handicap')]
        yield 'volt_back' if handicap[i] else ('volt_front' if handicap.max() else 'volt_level')
    yield 'blocked' if count < 0 else 'prior0' if not count else 'prior1_3' if count < 4 else 'prior4plus'
    if n >= 3:
        # In speed(), repeat is the fraction within 0.5 of best times n/(n+3).
        repeats = round(x[PROFILE[2]]*(n+3))
        yield 'isolated' if repeats == 1 else 'repeated'
    else:
        yield 'few_times'
    yield 'speed_'+(direction(x[PROFILE[3]]/weight, .5) if n >= 6 else 'unknown')
    change = x[ALL_NAMES.index('finish_trend')]
    yield 'finish_'+(direction(change, .2) if count >= 6 else 'unknown')


def breakdown(games, scores, counts):
    # Aggregate by calendar date before resampling.
    buckets = defaultdict(lambda: defaultdict(lambda: np.zeros(7)))
    for g, p in zip(games, scores, strict=True):
        day = g['date']
        c = counts[day, g['track'], g['race']]
        y, size = g['y'], len(p)
        if len(c) != size or len(y) != size or not np.isclose(p.sum(), 1):
            raise ValueError('Field mismatch')
        r = ranks(p)
        method = g['method'] or 'unknown'
        common = ['all', method, 'small' if size <= 8 else 'medium' if size <= 12 else 'large',
                  'month_'+day[5:7], 'score_'+str(min(9, int(10*p.max())))]
        if g['track'] != 'SOLVALLA':
            common.append('outside')
        if method == 'volt':
            common.append('mixed' if g['x'][:, ALL_NAMES.index('volt_handicap')].max() else 'level')
        if p.max() >= .6:
            common.append('high')
        if 'mixed' in common:
            steps = g['x'][:, ALL_NAMES.index('volt_handicap')]
            back = steps > 0
            # One observation per race. Within this group shares sum to one per field.
            selected = np.dot(r[:, 0], back)
            labels = ['all', day[5:7], 'only20' if steps.max() == 1 else 'longer',
                      'large' if size > 12 else 'regular']
            if g['track'] != 'SOLVALLA':
                labels.append('outside')
            for label in labels:
                buckets['back_share/'+label][day] += np.r_[1., p[back].sum(), y[back].sum(),
                                                           y[back]@r[back]]
            if selected == 1:
                common.append('back_pick')
            elif selected == 0:
                common.append('front_pick')
        for i in range(size):
            row = np.r_[1., p[i], y[i], y[i]*r[i]]
            for tag in tags(g, i, c[i]):
                buckets['entry/'+tag][day] += row
                if r[i, 0]:
                    buckets['leader/'+tag][day] += row*r[i, 0]
            if r[i, 0]:
                gait = g['status'][i]
                tag = 'unknown' if np.isnan(gait) else 'gallop' if gait else 'clean'
                buckets['after/'+tag][day] += row*r[i, 0]
        race = np.r_[1., p.max(), y@r[:, 0], y@r]
        for tag in common:
            buckets['race/'+tag][day] += race
    return summarize(buckets)


def summarize(buckets):
    days = sorted(buckets['race/all'])
    rng = np.random.default_rng(20261229)
    draws = rng.multinomial(len(days), np.full(len(days), 1/len(days)), 3000)
    out = {}
    for key, byday in sorted(buckets.items()):
        a = np.array([byday.get(day, np.zeros(7)) for day in days])
        n, score, actual, *dist = a.sum(axis=0)
        boot = draws @ a[:, :3]
        valid = boot[boot[:, 0]>0]
        ci = np.quantile((valid[:, 2]-valid[:, 1])/valid[:, 0], [.025, .975])
        out[key] = dict(n=float(n), score=float(score/n), actual=float(actual/n),
                        residual_ci=ci.tolist(), winners_by_rank=dist)
    return out


def evaluate(rows, folds):
    counts = prior_counts(rows)
    out = {}
    for name, blocks in [('development', folds[:3]), ('december', folds[3:])]:
        if not blocks:
            continue
        games = [g for te, _, _ in blocks for g in te]
        out[name] = {}
        for model in MODELS:
            scores = [p for _, sc, _ in blocks for p in sc[model]]
            out[name][model] = breakdown(games, scores, counts)
    return out


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('history')
    parser.add_argument('--december', action='store_true')
    args = parser.parse_args()
    end = '2026-12-28' if args.december else '2026-12-01'
    with open(args.history, encoding='utf-8') as stream:
        rows = [r for r in map(json.loads, stream) if '2026-01-01' <= r['date'] < end]
    with threadpool_limits(limits=1):
        games = features(rows)
        folds = [fold(games, m) for m in range(9, 13 if args.december else 12)]
        print(json.dumps(evaluate(rows, folds), allow_nan=False, indent=2))
