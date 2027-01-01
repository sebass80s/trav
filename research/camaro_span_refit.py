"""Exploratory month-forward refits. 2025 is feature history only."""
import sys
import json
import numpy as np
from threadpoolctl import threadpool_limits
from camaro_history_span import check, features, rows, paired, metrics, predict, IDX, racekey
from iris_rank_replay import fit


def compare(a,b):
    for x,y in zip(a,b,strict=True):
        if racekey(x)!=racekey(y) or not np.array_equal(x['y'],y['y']):
            raise ValueError('Mismatched races')
    if not all(g['date'].startswith('2026-') for g in a):
        raise ValueError('Training and test must remain in 2026')
    out={}
    blocks=[]
    for m in range(7,13):
        def replay(games):
            train=[g for g in games if m-6<=g['month']<m]
            test=[g for g in games if g['month']==m]
            if len({g['month'] for g in train})!=6 or max(g['date'] for g in train)>=min(g['date'] for g in test):
                raise ValueError('Invalid chronological split')
            beta=fit(train,IDX)
            return np.array([metrics(predict(g,beta,IDX),g['y']) for g in test])
        x,y=replay(a),replay(b)
        blocks.append((x,y,[g['date'] for g in a if g['month']==m]))
        out[str(m)]=dict(n=len(x),means=[z.mean(0).tolist() for z in (x,y)])
    x,y,dates=[np.concatenate(z) for z in zip(*blocks[:-1])]
    out['jul_nov']=dict(n=len(x),means=[z.mean(0).tolist() for z in (x,y)],paired_ci=paired(y-x,dates))
    return out


if __name__=='__main__':
    h,k=map(rows,sys.argv[1:])
    check(2025,h)
    check(2026,k)
    with threadpool_limits(limits=1):
        print(json.dumps(compare(features(k),[g for g in features(h+k) if g['date'].startswith('2026-')]),indent=2))
