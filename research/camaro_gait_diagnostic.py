"""Exploratory context ablations and calibration. No ranking changes."""
import json
import sys
import numpy as np
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits

from camaro_individual import features, risk_matrix


def diagnostic(games):
    data = []
    # Column groups in gait_features. Remove each from the context model.
    groups = {'context': [], 'no_change': [9,10], 'no_spot': range(11,35),
              'no_handicap': [8], 'no_recent': [2,3], 'no_method_history': [4,5]}
    for month in (9,10,11,12):
        x, _, y = risk_matrix([g for g in games if month-2 <= g['month'] < month])
        t, _, z = risk_matrix([g for g in games if g['month'] == month])
        known = np.isfinite(y)
        scores = []
        for exclude in groups.values():
            cols = np.delete(np.arange(x.shape[1]), list(exclude))
            model = LogisticRegression(C=1., max_iter=500, tol=1e-8)
            model.fit(x[known][:, cols], y[known])
            scores.append(model.predict_proba(t[:, cols])[:,1])
        data.append(np.column_stack([z,*scores])[np.isfinite(z)])
    output = {}
    for period, a in [('development', np.vstack(data[:3])), ('december', data[3])]:
        losses = ((a[:,1:]-a[:,0:1])**2).mean(axis=0)
        bins = []
        for lo, hi in [(0,.1),(.1,.2),(.2,.3),(.3,.4),(.4,1)]:
            b = a[(a[:,1] >= lo) & (a[:,1] < hi)]
            if len(b):
                bins.append(dict(lower=lo, upper=hi, n=len(b), observed=float(b[:,0].mean()),
                                 predicted=float(b[:,1].mean())))
        output[period] = dict(brier=dict(zip(groups, losses.tolist())), calibration=bins)
    return output


if __name__ == '__main__':
    with open(sys.argv[1], encoding='utf-8') as stream:
        rows = [r for r in map(json.loads, stream) if '2026-01-01' <= r['date'] < '2026-12-28']
    with threadpool_limits(limits=1):
        print(json.dumps(diagnostic(features(rows)), indent=2, allow_nan=False))
