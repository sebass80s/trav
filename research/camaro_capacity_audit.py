"""Post-selection diagnostics. No parameter output, no changes to selection."""
import argparse
import json

import numpy as np
from threadpoolctl import threadpool_limits

from camaro_capacity import REF, VARIANTS, prep_capacity
from camaro_capacity_replay import means, measures, reference
from camaro_capacity_shadow import coefficients
from iris_rank_replay import fit, predict


def audit(games):
    idx = VARIANTS["converted"]
    # Remove either the two time columns or the separate support column.
    # The time columns still include reliability shrinkage.
    variants = {"support_only": REF + idx[-1:], "times": idx[:-1], "converted": idx}
    out = []
    for month in (9, 10, 11):
        a, b, c = [f"2026-{m:02d}-01" for m in (month-2, month, month+1)]
        train = [g for g in games if a <= g["date"] < b]
        test = [g for g in games if b <= g["date"] < c]
        scores = {}
        for key, columns in variants.items():
            beta = fit(train, columns)
            scores[key] = [predict(g, beta, columns) for g in test]
        out.append(measures(scores, test))
    pooled = {k: np.vstack([v[k] for v in out]) for k in variants}
    train = [g for g in games if "2026-10-01" <= g["date"] < "2026-12-01"]
    if len(train) != 1294:
        raise ValueError("Unexpected training cohort")
    np.testing.assert_allclose(fit(train, idx), coefficients(), atol=1e-6, rtol=1e-6)
    test = [g for g in games if "2026-12-01" <= g["date"] < "2026-12-28"]
    if len(test) != 460:
        raise ValueError("Unexpected diagnostic cohort")
    reference_weights = reference()
    frozen = {"extended": [predict(g, reference_weights, REF) for g in test]}
    beta = coefficients()
    frozen["converted"] = [predict(g, beta, idx) for g in test]
    return dict(exploratory_dev=means(pooled), frozen_december=means(measures(frozen, test)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jsonl")
    args = parser.parse_args()
    with open(args.jsonl, encoding="utf-8") as stream:
        rows = [r for r in map(json.loads, stream) if "2026-01-01" <= r["date"] < "2026-12-28"]
    with threadpool_limits(limits=1):
        print(json.dumps(audit(prep_capacity(rows)[0]), indent=2, allow_nan=False))
