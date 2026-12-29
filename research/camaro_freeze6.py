"""Reproduce the 6p_soft and diagnostic gait parameters on complete months."""
import json
import sys
import numpy as np
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits
from camaro_individual import BASE, PROFILE, features, fit, risk_matrix
from camaro_capacity import ALL_NAMES, FEATURES

IDX = BASE + PROFILE
NAMES = [ALL_NAMES[i] if i<len(ALL_NAMES) else FEATURES[i-len(ALL_NAMES)] for i in BASE] + [
    'second_best','mad','repeat','trend','trend_known','support']


def freeze(games):
    train = [g for g in games if '2026-06-01' <= g['date'] < '2026-12-01']
    context, _, y = risk_matrix([g for g in train if g['date'] >= '2026-10-01'])
    known = np.isfinite(y)
    if len(train) != 4243:
        raise ValueError('Wrong archive')
    risk = LogisticRegression(C=1.,max_iter=500,tol=1e-8).fit(context[known],y[known])
    return dict(variant='6p_soft',train_start='2026-06-01',train_end_exclusive='2026-12-01',
                races=len(train),features=NAMES,coefficients=fit(train,IDX).tolist(),
                gait=dict(start='2026-10-01',known=int(known.sum()),intercept=float(risk.intercept_[0]),
                          weights=risk.coef_[0].tolist()))


if __name__ == '__main__':
    with open(sys.argv[1]) as f:
        rows=[r for r in map(json.loads,f) if '2026-01-01'<=r['date']<'2026-12-01']
    with threadpool_limits(limits=1):
        print(json.dumps(freeze(features(rows)),indent=2))
