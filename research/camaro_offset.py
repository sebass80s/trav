"""Chronological research replay. Only aggregate outputs may leave private storage."""
import argparse
from collections import defaultdict
import json

import numpy as np
from scipy.optimize import minimize_scalar
from scipy.special import softmax
from threadpoolctl import threadpool_limits

from camaro_capacity_replay import reference
from camaro_capacity_shadow import coefficients
from camaro_individual import BASE, PROFILE, VARIANTS, features
from camaro_windows import paired, split
from iris_rank_replay import fit, metrics, predict, racekey

MODELS = {'6p_soft': (6, BASE+PROFILE), 'converted': (2, BASE),
          'extended': (2, VARIANTS['extended'])}


def mask20(method, distances):
    delta = np.asarray(distances) - min(distances)
    if method == 'volt' and set(delta) == {0, 20}:
        return delta == 20
    return np.zeros(len(delta), dtype=bool)


def prepare(games, rows):
    fields = defaultdict(list)
    for r in rows:
        if not r['scratched']:
            fields[racekey(r)].append(r)
    for g in games:
        rr = sorted(fields[g['date'], g['track'], g['race']], key=lambda r: r['number'])
        places = [r['place'] for r in rr]
        y = np.array([int(p == 1) for p in places])
        np.testing.assert_array_equal(y/y.sum(), g['y'])
        g['places'] = places
        g['back'] = mask20(g['method'], [r['distance_m'] for r in rr])


def forecasts(games, stop):
    by_model = defaultdict(list)
    for m in range(7, stop+1):
        for key, (width, idx) in MODELS.items():
            train, test = split(games, m, width)
            if m == 12 and key in ('converted', 'extended'):
                beta = coefficients() if key == 'converted' else reference()
            else:
                beta = fit(train, idx)
            by_model[key].extend((g, predict(g, beta, idx)) for g in test)
    return by_model


def adjust(p, back, offset=0., power=1.):
    if power <= 0:
        raise ValueError('Nonpositive exponent')
    if power == 1 and (offset == 0 or not back.any()):
        return p
    return softmax(power*(np.log(p)+offset*back))


def calibrate(records, month):
    past = [(g, p) for g, p in records if month-2 <= g['month'] < month]
    if {g['month'] for g, _ in past} != {month-2, month-1}:
        raise ValueError('Incomplete prior predictions')
    selected = [(g, p) for g, p in past if g['back'].any()]
    if not selected:
        raise ValueError('No eligible races')
    mass = np.array([p[g['back']].sum() for g, p in selected])
    actual = sum(g['y'][g['back']].sum() for g, p in selected)

    def loss(delta):
        return np.log1p(mass*np.expm1(delta)).sum()-actual*delta+2.5*delta**2

    def minimum(fn, bounds):
        result = minimize_scalar(fn, bounds=bounds, method='bounded')
        if not result.success:
            raise RuntimeError(result.message)
        return float(result.x)

    delta = minimum(loss, (-5, 5))

    def power(d):
        # log scores <= 0, padded with -inf for variable field sizes.
        z = np.full((len(past), max(len(p) for g, p in past)), -np.inf)
        observed = 0.
        for i, (g, p) in enumerate(past):
            row = np.log(adjust(p, g['back'], d))
            z[i, :len(p)] = row
            observed += row @ g['y']
        return minimum(lambda b: np.log(np.exp(b*z).sum(axis=1)).sum()-b*observed, (.25, 4.))

    return dict(n=len(past), eligible=len(selected), offset=delta,
                power=power(0.), joint_power=power(delta))


def replay(records, month):
    params = calibrate(records, month)
    out = []
    for g, p in records:
        if g['month'] != month:
            continue
        back = g['back']
        d = params['offset']
        out.append((g, dict(base=p, offset=adjust(p, back, d),
                            temp=adjust(p, back, power=params['power']),
                            both=adjust(p, back, d, params['joint_power']))))
    if not out:
        raise ValueError('Missing target month')
    return params, out


def top_two(p):
    ids = np.argsort(-p)
    if np.any(np.abs(np.diff(p[ids[:3]])) <= 1e-12):
        return None
    return ids[:2]


def pairs(records):
    groups = defaultdict(list)
    for g, scores in records:
        p = scores['base']
        ids = top_two(p)
        if ids is None:
            continue
        a, b = ids
        gap = p[a]-p[b]
        labels = ['all', 'small' if gap < .05 else 'medium' if gap < .15 else 'large']
        if g['back'].any():
            labels.append('back_front' if g['back'][a] and not g['back'][b] else
                          'front_back' if g['back'][b] and not g['back'][a] else 'same')
        labels.append('gallop' if g['status'][a] == 1 else 'clean' if g['status'][a] == 0 else 'unknown')
        u, v = g['places'][a], g['places'][b]
        known = all(isinstance(t, int) and t > 0 for t in (u,v)) and u != v
        for key in labels:
            groups[key].append([p[a], p[b], g['y'][a], g['y'][b], known, known and v < u])
    out = {}
    for key, rows in groups.items():
        out[key] = dict(n=len(rows), **dict(zip(['first_score_sum','second_score_sum',
                        'first_wins','second_wins','both_placed_distinct','second_ahead'],
                        np.sum(rows, axis=0).tolist())))
    return dict(excluded_ties=len(records)-len(groups['all']), groups=out)


def summary(records, affected=False):
    data = [(g, s) for g, s in records if not affected or g['back'].any()]
    dates = [g['date'] for g, s in data]
    result = {}
    for k in ('base','offset','temp','both'):
        v = np.array([metrics(s[k], g['y']) for g, s in data])
        if k == 'base':
            base = v
        leaders = np.array([[s[k].max(), hit] for (g,s), hit in zip(data, v[:,0])])
        high = leaders[leaders[:,0] >= .6]
        residual = np.array([s[k][g['back']].sum()-g['y'][g['back']].sum()
                             for g,s in data if g['back'].any()])
        bins = np.minimum(9, (leaders[:,0]*10).astype(int))
        ece = sum(abs(np.sum(leaders[bins==b,0]-leaders[bins==b,1])) for b in range(10))/len(data)
        diff = v-base
        changes = sum(not np.array_equal(np.flatnonzero(s[k] >= max(s[k])-1e-12),
                                           np.flatnonzero(s['base'] >= max(s['base'])-1e-12))
                      for g,s in data)
        result[k] = dict(zip(['top1','top3','logloss','brier'], v.mean(axis=0).tolist()))
        result[k].update(changed=changes, gained=int(sum(diff[:,0]>0)), lost=int(sum(diff[:,0]<0)),
                         delta_hits=float(diff[:,0].sum()), ci=paired(diff,dates),
                         high_n=len(high), high_score=float(high[:,0].mean()) if len(high) else None,
                         high_hits=float(high[:,1].sum()), ece=float(ece),
                         back_excess=float(residual.mean()))
    return dict(n=len(data), methods=result)


def report(by_model, stop):
    output = {}
    for key, records in by_model.items():
        months, dev = {}, []
        for m in range(9, stop+1):
            params, test = replay(records, m)
            if m < 12:
                dev.extend(test)
            months[str(m)] = dict(params=params, all=summary(test), only20=summary(test, True),
                                  pairs=pairs(test))
        output[key] = dict(months=months, development=dict(all=summary(dev),
                           only20=summary(dev, True), pairs=pairs(dev)))
    return output


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('history')
    parser.add_argument('--december', action='store_true')
    args = parser.parse_args()
    stop = 12 if args.december else 11
    end = '2026-12-28' if args.december else '2026-12-01'
    with open(args.history, encoding='utf-8') as stream:
        rows = [r for r in map(json.loads, stream) if '2026-01-01' <= r['date'] < end]
    with threadpool_limits(limits=1):
        games = features(rows)
        prepare(games, rows)
        print(json.dumps(report(forecasts(games, stop), stop), allow_nan=False, indent=2))
