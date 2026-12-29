"""Aggregate-only comparison, see CAMARO_CAPACITY_PLAN_20261229.md."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.special import logit, softmax
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from threadpoolctl import threadpool_limits

from camaro_capacity import VARIANTS, REF, ALL_NAMES, prep_capacity
from iris_rank_replay import fit, predict, metrics

SEED = 20261229
NAMES = ["top1", "top3", "logloss", "brier", "rank", "mrr"]
FROZEN = "df6d8051a70ff0f1611e889be4aa27f4a6ead2b9c38ffca5a117aeeb933c6024"


def reference():
    raw = Path(__file__).with_name("camaro_longitudinal_frozen.json").read_bytes()
    model = json.loads(raw)
    if hashlib.sha256(raw).hexdigest() != FROZEN or model["features"] != ALL_NAMES:
        raise ValueError("Frozen reference changed")
    return np.array(model["coefficients"])


def trees(train, test, idx):
    # Duplicate fractional winner labels as weighted positive and negative
    # examples. Each start contributes total weight 1, each race one positive.
    x = np.vstack([g["x"][:, idx] for g in train])
    y = np.concatenate([g["y"] for g in train])
    ids = np.r_[np.flatnonzero(y > 0), np.flatnonzero(y < 1)]
    weights = np.r_[y[y > 0], 1 - y[y < 1]]
    labels = np.r_[np.ones(sum(y > 0)), np.zeros(sum(y < 1))]
    xx = np.vstack([g["x"][:, idx] for g in test])
    cuts = np.cumsum([len(g["y"]) for g in test])[:-1]
    models = {
        "hist": HistGradientBoostingClassifier(
            learning_rate=.06, max_iter=100, max_leaf_nodes=9, min_samples_leaf=50,
            l2_regularization=5, early_stopping=False, random_state=SEED),
        "forest": RandomForestClassifier(
            n_estimators=180, min_samples_leaf=30, max_features="sqrt",
            n_jobs=3, random_state=SEED),
    }
    out = {}
    for key, model in models.items():
        model.fit(x[ids], labels, sample_weight=weights)
        logits = logit(np.clip(model.predict_proba(xx)[:, 1], 1e-6, 1-1e-6))
        out[key] = [softmax(z) for z in np.split(logits, cuts)]
    return out


def predictions(train, test, frozen=None):
    if max(g["date"] for g in train) >= min(g["date"] for g in test):
        raise ValueError("Time overlap")
    pred = {"uniform": [np.ones(len(g["y"]))/len(g["y"]) for g in test]}
    for key, idx in VARIANTS.items():
        b = frozen if key == "extended" and frozen is not None else fit(train, idx)
        pred[key] = [predict(g, b, idx) for g in test]
        if key in ("extended", "full"):
            tree = trees(train, test, idx)
            tree["blend"] = [(a+b)/2 for a, b in zip(pred[key], tree["hist"], strict=True)]
            pred.update({key+"_"+k: v for k, v in tree.items()})
    return pred


def measure(p, y):
    if p.shape != y.shape or not np.isclose(p.sum(), 1.) or not np.all(p > 0):
        raise ValueError("Invalid field scores")
    rank = mrr = 0.
    for j in np.flatnonzero(y):
        above = np.sum(p > p[j] + 1e-12)
        ties = np.sum(np.abs(p - p[j]) <= 1e-12)
        spots = above + np.arange(1, ties+1)
        rank += y[j] * spots.mean()
        mrr += y[j] * (1/spots).mean()
    return metrics(p, y) + [rank, mrr]


def measures(pred, games):
    return {k: np.array([measure(p, g["y"]) for p, g in zip(pp, games, strict=True)])
            for k, pp in pred.items()}


def means(values, mask=slice(None)):
    return {k: dict(zip(NAMES, v[mask].mean(axis=0).tolist())) for k, v in values.items()}


def intervals(values, games):
    days, inv, counts = np.unique([g["date"] for g in games], return_inverse=True,
                                  return_counts=True)
    draws = np.random.default_rng(SEED).integers(len(days), size=(3000, len(days)))
    out = {}
    for k, v in values.items():
        diff = v - values["extended"]
        sums = np.zeros((len(days), len(NAMES)))
        np.add.at(sums, inv, diff)
        boot = sums[draws].sum(axis=1) / counts[draws].sum(axis=1)[:, None]
        limits = np.quantile(boot, [.025, .975], axis=0).T.tolist()
        out[k] = dict(ci95=dict(zip(NAMES, limits)),
                      improved=int(sum(diff[:, 0] > 1e-12)),
                      worsened=int(sum(diff[:, 0] < -1e-12)))
    return out


def report(values, games):
    support = np.vstack([g["support"] for g in games])
    masks = {
        "auto": [g["method"] == "auto" for g in games],
        "volt": [g["method"] == "volt" for g in games],
        "outside_solvalla": [g["track"] != "SOLVALLA" for g in games],
    }
    subsets = {k: dict(n=sum(m), metrics=means(values, m)) for k, m in masks.items() if any(m)}
    return dict(races=len(games), dates=len({g["date"] for g in games}),
                tracks=len({g["track"] for g in games}), starts=len(support),
                dead_heats=sum(int(sum(g["y"] > 0) > 1) for g in games),
                two_or_more=dict(zip(["direct","converted","relative"],
                                     (support >= 2).sum(axis=0).tolist())),
                metrics=means(values), paired=intervals(values, games), subsets=subsets)


def eligible(summary, folds):
    ref = summary["extended"]
    return sorted([k for k, m in summary.items()
                   if k != "uniform" and m["top1"] > ref["top1"]
                   and m["top3"] >= ref["top3"] and m["logloss"] < ref["logloss"]
                   and sum(f["metrics"][k]["top1"] > f["metrics"]["extended"]["top1"]
                           for f in folds) >= 2],
                  key=lambda k: (summary[k]["logloss"], k))


def replay(games, december=False):
    folds, dev, scores = [], [], []
    def period(start, stop):
        return [g for g in games if start <= g["date"] < stop]

    with threadpool_limits(limits=1):
        for month in (9, 10, 11):
            a, b, c = [f"2026-{m:02d}-01" for m in (month-2, month, month+1)]
            train, test = period(a, b), period(b, c)
            values = measures(predictions(train, test), test)
            folds.append(dict(test_start=b, train=len(train), test=len(test), metrics=means(values)))
            dev.extend(test)
            scores.append(values)
        pooled = {k: np.vstack([s[k] for s in scores]) for k in scores[0]}
        candidates = eligible(means(pooled), folds)
        out = dict(folds=folds, development=report(pooled, dev), eligible=candidates,
                   selected=candidates[0] if candidates else None)
        if december:
            train = period("2026-10-01", "2026-12-01")
            test = period("2026-12-01", "2026-12-28")
            if len(train) != 1294 or len(test) != 460:
                raise ValueError("Unexpected diagnostic cohort")
            pred = predictions(train, test, reference())
            out["december"] = report(measures(pred, test), test)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jsonl")
    parser.add_argument("--december", action="store_true", help="Include previously seen diagnostic")
    args = parser.parse_args()
    stop = "2026-12-28" if args.december else "2026-12-01"
    with open(args.jsonl, encoding="utf-8") as stream:
        rows = [r for r in map(json.loads, stream) if "2026-01-01" <= r["date"] < stop]
    games, ambiguous = prep_capacity(rows)
    print(json.dumps(dict(ambiguous_names=ambiguous, **replay(games, args.december)),
                     indent=2, allow_nan=False))
