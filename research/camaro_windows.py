"""Research-only window and agreement replay on private 2026 history."""
import argparse
import json
from collections import defaultdict

import numpy as np
from scipy.special import logit, softmax
from sklearn.ensemble import HistGradientBoostingClassifier
from threadpoolctl import threadpool_limits

from camaro_capacity_replay import SEED, means, measures, reference
from camaro_capacity_shadow import coefficients
from camaro_individual import BASE, PROFILE, features, VARIANTS
from iris_rank_replay import fit, predict

WINDOWS = (2, 4, 6)
SETS = {'c': BASE, 'p': BASE+PROFILE}
TARGET = '6p_blend'
REF = '2c_soft'


def boost(train, test, idx):
    x = np.vstack([g['x'][:, idx] for g in train])
    y = np.concatenate([g['y'] for g in train])
    ids = np.r_[np.flatnonzero(y > 0), np.flatnonzero(y < 1)]
    w = np.r_[y[y > 0], 1-y[y < 1]]
    labels = np.r_[np.ones(sum(y > 0)), np.zeros(sum(y < 1))]
    model = HistGradientBoostingClassifier(
        learning_rate=.06, max_iter=100, max_leaf_nodes=9, min_samples_leaf=50,
        l2_regularization=5, early_stopping=False, random_state=SEED)
    model.fit(x[ids], labels, sample_weight=w)
    xx = np.vstack([g['x'][:, idx] for g in test])
    z = logit(np.clip(model.predict_proba(xx)[:, 1], 1e-6, 1-1e-6))
    cuts = np.cumsum([len(g['y']) for g in test])[:-1]
    return [softmax(a) for a in np.split(z, cuts)]


def split(games, m, width):
    train = [g for g in games if m-width <= g['month'] < m]
    test = [g for g in games if g['month'] == m]
    if (len({g['month'] for g in train}) != width or not test or
            max(g['date'] for g in train) >= min(g['date'] for g in test)):
        raise ValueError('Incomplete or overlapping windows')
    return train, test


def fold(games, m):
    scores, counts = {}, {}
    for width in WINDOWS:
        tr, te = split(games, m, width)
        counts[str(width)] = len(tr)
        for label, idx in SETS.items():
            key = str(width)+label
            beta = coefficients() if m == 12 and key == '2c' else fit(tr, idx)
            a = [predict(g, beta, idx) for g in te]
            b = boost(tr, te, idx)
            scores[key+'_soft'] = a
            scores[key+'_hist'] = b
            scores[key+'_blend'] = [(p+q)/2 for p, q in zip(a, b, strict=True)]
        if width == 2:
            idx = VARIANTS["extended"]
            beta = reference() if m == 12 else fit(tr, idx)
            scores['extended'] = [predict(g, beta, idx) for g in te]
    return te, scores, counts


def unique(p):
    ix = np.flatnonzero(p >= p.max()-1e-12)
    return int(ix[0]) if len(ix) == 1 else None


def paired(delta, dates):
    days, inv, counts = np.unique(dates, return_inverse=True, return_counts=True)
    sums = np.zeros((len(days), delta.shape[1]))
    np.add.at(sums, inv, delta)
    draws = np.random.default_rng(SEED).integers(len(days), size=(3000, len(days)))
    boot = sums[draws].sum(axis=1)/counts[draws].sum(axis=1)[:, None]
    return np.quantile(boot, [.025, .975], axis=0).T.tolist()


def agreement(games, scores, key):
    groups, cards = defaultdict(list), defaultdict(list)
    for g, a, b, p in zip(games, *(scores[key+'_'+s] for s in ('soft','hist','blend')), strict=True):
        day = (g['date'], g['track'])
        field = cards[day]
        i, j, k = map(unique, (a, b, p))
        agree = i is not None and i == j
        label = 'tie' if None in (i, j, k) else ('agree' if agree else 'disagree')
        top = p >= p.max()-1e-12
        groups[label].append([g['y'][top].mean(), p.max(), len(p)])
        field.append(None if k is None else (agree, float(p[k]), -g['race'], float(g['y'][k])))
    summary = {k: dict(n=len(v), top1=float(np.mean(v, axis=0)[0]),
                       score=float(np.mean(v, axis=0)[1]), size=float(np.mean(v, axis=0)[2]))
               for k, v in groups.items()}
    picks, dates = [], []
    eligible = 0
    for (date, track), field in cards.items():
        if len(field) < 7:
            continue
        eligible += 1
        choices = [c for c in field if c is not None]
        if not choices:
            continue
        default = max(choices, key=lambda x: x[1:3])
        consensus = max(choices, key=lambda x: x[:3])
        picks.append([default[3], consensus[3], default[2] != consensus[2],
                      not consensus[0]])
        dates.append(date)
    result = dict(groups=summary, eligible=eligible, cards=len(picks))
    if picks:
        a, b, changed, fallback = np.array(picks).T
        result.update(score_hits=float(sum(a)), agree_hits=float(sum(b)),
                      changes=int(sum(changed)), fallback=int(sum(fallback)),
                      gains=int(sum(b>a)), losses=int(sum(a>b)),
                      delta_ci=paired((b-a)[:, None], dates)[0])
    return result


def summarize(folds):
    games = [g for te, _, _ in folds for g in te]
    scores = {k: [p for _, sc, _ in folds for p in sc[k]] for k in folds[0][1]}
    values = measures(scores, games)
    dates = [g['date'] for g in games]
    mask = [g['track'] != 'SOLVALLA' for g in games]
    contrasts = {}
    for a, b in [(TARGET, REF), (TARGET, '2p_blend'), (TARGET, '6c_blend'),
                 (TARGET, '6p_soft'), ('6c_soft', REF)]:
        diff = values[a]-values[b]
        contrasts[a+' vs '+b] = dict(ci95=paired(diff[:, :4], dates),
                                     gains=int(sum(diff[:, 0]>0)), losses=int(sum(diff[:, 0]<0)))
    return dict(n=len(games), dates=len(set(dates)), train=[x[2] for x in folds],
                metrics=means(values), outside_n=sum(mask), outside=means(values, mask),
                contrasts=contrasts, agreement={str(w)+s: agreement(games, scores, str(w)+s)
                                               for w in WINDOWS for s in SETS})


def report(folds):
    return dict(development=summarize(folds[:3]),
                monthly={str(i): summarize([f]) for i, f in enumerate(folds, 9)})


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
        output = report([fold(games, m) for m in range(9, 13 if args.december else 12)])
    print(json.dumps(output, allow_nan=False, indent=2))
