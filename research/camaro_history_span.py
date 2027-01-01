"""Measure history span with identical frozen weights, paired races and date blocks."""
from collections import defaultdict
import json
import sys
import numpy as np
from threadpoolctl import threadpool_limits
from camaro_round import SIX, params, IDX, predict, metrics, features, rows
from camaro_windows import paired
from iris_rank_replay import racekey


def check(year, records):
    seen=set()
    for r in records:
        k=(*racekey(r),r['number'])
        if not r['date'].startswith(str(year)+'-') or k in seen:
            raise ValueError('Wrong year or duplicate starter')
        seen.add(k)
    if not seen:
        raise ValueError('Empty year')


def audit(a,b):
    weights=np.asarray(params('camaro_6m_frozen_20261229.json',SIX)['coefficients'])
    groups=defaultdict(list)
    for x,y in zip(a,b,strict=True):
        if racekey(x)!=racekey(y) or not np.array_equal(x['y'],y['y']):
            raise ValueError('Race misalignment')
        if not '2026-12-01'<=x['date']<'2026-12-28':
            continue
        def stat(g):
            p=predict(g,weights,IDX)
            return metrics(p,g['y'])+[int((g['x'][:,0]==0).sum()),len(p)]
        row=(x['date'],stat(x),stat(y))
        groups['all'].append(row)
        groups['more_history' if (y['x'][:,0]>x['x'][:,0]).any() else 'other'].append(row)
    result={}
    for tag,group in groups.items():
        dates,old,new=zip(*group)
        u,v=np.array(old),np.array(new)
        result[tag]=dict(races=len(group),starts=int(u[:,5].sum()),
            zero_history=[int(z[:,4].sum()) for z in [u,v]],
            means=[z[:,:4].mean(0).tolist() for z in [u,v]],
            paired_ci=paired(v[:,:4]-u[:,:4],dates))
    if result['all']['races']!=460:
        raise ValueError('Unexpected evaluation sample')
    return result


if __name__=='__main__':
    early,late=map(rows,sys.argv[1:])
    check(2025,early)
    check(2026,late)
    with threadpool_limits(limits=1):
        a=features(late)
        b=[g for g in features(early+late) if g['date'].startswith('2026-')]
        print(json.dumps(audit(a,b),indent=2))
