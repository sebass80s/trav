"""Private 2026 replay. No fitting on the scored month or same-day histories."""
import argparse
import json
from collections import Counter, defaultdict
from datetime import date
from itertools import groupby
from statistics import median

import numpy as np
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits

from camaro_capacity import Bridges, VARIANTS, band, prep_capacity
from camaro_capacity_replay import measures, means, intervals, reference
from camaro_capacity_shadow import coefficients
from camaro_longitudinal_research import _group_dates
from iris_rank_replay import fit, predict, racekey, clip

BASE = VARIANTS['converted']
WIDTH = len(VARIANTS['full'])
PROFILE = list(range(WIDTH, WIDTH+6))
RISK = [WIDTH+6, WIDTH+7]
MODELS = {'extended': VARIANTS['extended'], 'converted': BASE,
          'profile': BASE+PROFILE, 'risk': BASE+RISK, 'both': BASE+PROFILE+RISK}


def speed(history, day, target, offsets):
    times = []
    for past, src, km, gait, driver, method in history:
        if gait is not False or km is None or not 0 < day-past <= 120:
            continue
        if target is not None and src == target:
            times.append(km)
        elif (src, target) in offsets:
            times.append(km + offsets[src, target])
    n = len(times)
    if n < 2:
        return None, [0.]*5
    ordered = sorted(times)
    w = n/(n+3)
    mid = median(times)
    repeat = sum(t <= ordered[0]+.5 for t in times)/n
    trend = median(times[-6:-3])-median(times[-3:]) if n >= 6 else 0.
    return ordered[1], [min(3., median(abs(t-mid) for t in times))*w,
                        w*repeat, clip(trend, 3)*w, float(n >= 6), w]


def rate(history):
    known = [r[3] for r in history if r[3] is not None]
    return [(sum(known)+2)/(len(known)+10), min(len(known), 10)/10]


def gait_features(r, method, h, minimum):
    driver = r.get('driver')
    observed = bool(h and driver and h[-1][4])
    changed = float(observed and driver != h[-1][4])
    same = [p for p in h if method and p[5] == method]
    spot = [float(method == m and min(12, r['spot']) == i)
            for m in ('auto', 'volt') for i in range(1, 13)]
    return (rate(h) + rate(h[-4:]) + rate(same) +
            [float(method == 'auto'), float(method == 'volt'),
             min(4, (r['distance_m']-minimum)/20), changed, float(observed)] + spot)


def features(rows):
    rows = sorted(rows, key=lambda r: (*racekey(r), r['number']))
    games, _ = prep_capacity(rows)
    history, ambiguous, bridges = defaultdict(list), set(), Bridges()
    pos = 0
    for stamp, starters in sorted(_group_dates(rows).items()):
        day = date.fromisoformat(stamp).toordinal()
        for name, count in Counter(r['horse_name_raw'] for r in starters).items():
            if count > 1 and name not in ambiguous:
                ambiguous.add(name)
                history.pop(name, None)
                bridges.remove(name)
        offsets, pending = bridges.offsets(), []
        for key, group in groupby(starters, racekey):
            race = list(group)
            if len(race) < 2 or not any(r['place'] == 1 for r in race):
                continue
            g = games[pos]
            pos += 1
            if (g['date'], g['track'], g['race']) != key:
                raise ValueError('Misaligned race')
            method = g['method']
            minimum = min(r['distance_m'] for r in race)
            profiles, context = [], []
            for r in race:
                name = r['horse_name_raw']
                target = band(method, r['distance_m'])
                h = history[name]
                profiles.append(speed(h, day, target, offsets))
                context.append(gait_features(r, method, h, minimum))
                if name not in ambiguous:
                    pending.append((name, (day, target, r['km_seconds'], r['gallop'],
                                           r.get('driver'), method)))
            available = [t for t, _ in profiles if t is not None]
            centre = median(available) if len(available) > 1 else None
            profile = [[clip(centre-t, 4)*v[-1] if centre is not None and t is not None else 0.]
                       + v for t, v in profiles]
            g['x'] = np.column_stack((g['x'], profile))
            g['context'] = np.asarray(context)
            g['status'] = np.array([r['gallop'] for r in race], dtype=float)
            g['month'] = int(stamp[5:7])
        for name, record in pending:
            history[name].append(record)
            if record[3] is False and record[2] is not None:
                bridges.add(name, record[1], record[2])
    if pos != len(games):
        raise ValueError('Incomplete replay')
    return games


def risk_matrix(games):
    context = np.vstack([g['context'] for g in games])
    extra = np.vstack([g['x'][:, BASE[-3:]+PROFILE] for g in games])
    return context, np.column_stack((context, extra)), np.concatenate([g['status'] for g in games])


def monthly_risk(train, test):
    if max(g['date'] for g in train) >= min(g['date'] for g in test):
        raise ValueError('Time overlap')
    c, x, y = risk_matrix(train)
    ct, xt, yt = risk_matrix(test)
    known = np.isfinite(y)
    result = {'population': np.full(len(yt), y[known].mean()), 'individual': ct[:, 0]}
    for key, a, b in [('context', c, ct), ('with_speed', x, xt)]:
        model = LogisticRegression(C=1., max_iter=500, tol=1e-8)
        model.fit(a[known], y[known])
        if max(model.n_iter_) >= 500:
            raise RuntimeError('No convergence')
        result[key] = model.predict_proba(b)[:, 1]
    cuts = np.cumsum([len(g['y']) for g in test])[:-1]
    for g, p in zip(test, np.split(result['with_speed'], cuts), strict=True):
        g['x'] = np.column_stack((g['x'], p, p*g['x'][:, PROFILE[0]]))
    return np.column_stack([yt, *result.values()])


def gait_report(data, dates):
    mask = np.isfinite(data[:, 0])
    y = data[mask, 0]
    p = data[mask, 1:]
    loss = (p-y[:, None])**2
    ll = -np.where(y[:, None], np.log(p), np.log1p(-p))
    names = ['population', 'individual', 'context', 'with_speed']
    days, inv, counts = np.unique(np.array(dates)[mask], return_inverse=True, return_counts=True)
    draws = np.random.default_rng(20261229).integers(len(days), size=(3000, len(days)))
    sums = np.zeros((len(days), len(names)))
    np.add.at(sums, inv, loss-loss[:, 1:2])
    ci = np.quantile(sums[draws].sum(axis=1)/counts[draws].sum(axis=1)[:, None],
                     [.025, .975], axis=0)
    return dict(known=len(y), unknown=len(data)-len(y), gallops=int(y.sum()),
                metrics={k: dict(brier=float(loss[:, i].mean()), logloss=float(ll[:, i].mean()),
                                 delta_brier_vs_individual=ci[:, i].tolist())
                         for i, k in enumerate(names)})


def report(blocks):
    games = sum([b[0] for b in blocks], [])
    values = {k: np.vstack([b[1][k] for b in blocks]) for k in MODELS}
    paired = intervals({**values, 'extended': values['converted']}, games)
    dates = [g['date'] for g in games for _ in g['y']]
    x = np.vstack([g['x'] for g in games])
    subsets = {}
    for key, mask in [('outside_solvalla', [g['track'] != 'SOLVALLA' for g in games]),
                      ('auto', [g['method']=='auto' for g in games]),
                      ('volt', [g['method']=='volt' for g in games])]:
        if any(mask):
            subsets[key] = dict(n=sum(mask), metrics=means(values, mask))
    return dict(races=len(games), starts=len(x), profile=int(sum(x[:, PROFILE[-1]] > 0)),
                trend=int(sum(x[:, PROFILE[-2]] > 0)), metrics=means(values),
                paired_vs_converted={k: paired[k] for k in ('profile','risk','both')},
                subsets=subsets, gait=gait_report(np.vstack([b[2] for b in blocks]), dates))


def run(games, stop):
    blocks = []
    for m in range(7, stop+1):
        train = [g for g in games if m-2 <= g['month'] < m]
        test = [g for g in games if g['month'] == m]
        risk = monthly_risk(train, test)
        if m < 9:
            continue
        frozen = {'extended': reference(), 'converted': coefficients()} if m == 12 else {}
        predictions = {}
        for k, idx in MODELS.items():
            b = frozen[k] if k in frozen else fit(train, idx)
            predictions[k] = [predict(g, b, idx) for g in test]
        blocks.append((test, measures(predictions, test), risk))
    return dict(development=report(blocks[:3]),
                months={str(m): report([block]) for m, block in enumerate(blocks, 9)})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('history')
    parser.add_argument('--december', action='store_true')
    args = parser.parse_args()
    end = '2026-12-28' if args.december else '2026-12-01'
    with open(args.history, encoding='utf-8') as stream:
        rows = [r for r in map(json.loads, stream) if '2026-01-01' <= r['date'] < end]
    with threadpool_limits(limits=1):
        print(json.dumps(run(features(rows), 12 if args.december else 11), allow_nan=False, indent=2))
