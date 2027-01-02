"""Start-method replay. Use only declared method for future selections."""
import json
from pathlib import Path
import sys
import numpy as np
from threadpoolctl import threadpool_limits
from camaro_winter import events, rows, check, features, forecast, racekey, metrics, paired


def combine(method,common,special=None):
    a,b=common['base'],common['cat']
    if method in ('auto','volt'):
        if special is None:
            raise ValueError('Missing specialist')
        sa,sb=special['base'],special['cat']
    else:
        sa=sb=a
    return dict(base=a,cat=b,switch=b if method=='volt' else a,
                local_base=sa,local_cat=sb,local_switch=sb if method=='volt' else sa)


def specialists(games,year):
    result={}
    for method in ('auto','volt'):
        group=[g for g in games if g['method']==method]
        for batch in forecast(group,year).values():
            for g,p in batch:
                key=racekey(g)
                if key in result:
                    raise ValueError('Duplicate')
                result[key]=(method,g['y'],p)
    return result


def join(common,local):
    remaining=dict(local)
    data=[]
    for batch in common.values():
        for g,p in batch:
            s=None
            if g['method'] in ('auto','volt'):
                method,y,s=remaining.pop(racekey(g))
                if method!=g['method']:
                    raise ValueError('Wrong method')
                np.testing.assert_array_equal(g['y'],y)
            data.append((g,combine(g['method'],p,s)))
    if remaining:
        raise ValueError('Extra races')
    return data


def report(data,interval=True):
    dates=[g['date'] for g,p in data]
    z={k:np.array([metrics(p[k],g['y']) for g,p in data]) for k in data[0][1]}
    result={}
    for k,v in z.items():
        ref={'local_base':'base','local_cat':'cat','local_switch':'switch'}.get(k,'base')
        result[k]=dict(means=v.mean(0).tolist(),top1=float(v[:,0].sum()),ref=ref,
                       changed=sum(int(p[k].argmax()!=p[ref].argmax()) for g,p in data))
        if interval and k!=ref:
            result[k]['ci']=paired(v-z[ref],dates)
    return dict(n=len(data),models=result)


def analyze(common,local,year):
    data=join(common,local)
    if any(not g['date'].startswith(str(year)) for g,p in data):
        raise ValueError('Unexpected year')
    out=dict(total=report(data))
    ref=json.loads(Path(__file__).with_name('camaro_winter_metrics_20270102.json').read_text())[str(year)]
    for key,sub in [('dev',[r for r in data if r[0]['month']<12]),('dec',[r for r in data if r[0]['month']==12])]:
        out[key]=report(sub,False)
        for i,k in enumerate(('base','cat')):
            np.testing.assert_allclose(out[key]['models'][k]['means'],ref[key]['means'][i],atol=1e-10,rtol=0)
    for m in ('auto','volt'):
        out[m]=report([r for r in data if r[0]['method']==m])
    out['monthly']={str(m):report([r for r in data if r[0]['month']==m],False) for m in range(7,13)}
    if year==2026:
        cards=json.loads(Path(__file__).with_name('camaro_v75_cards_20261229.json').read_text())
        keys={(c['date'],c['track'],n) for c in cards for n in c['races']}
        subset=[r for r in data if racekey(r[0]) in keys]
        if len(subset)!=56:
            raise ValueError('V75 mismatch')
        out['v75']=report(subset,False)
    return out


if __name__=='__main__':
    if 'from camaro_heat_days import reviewed_heat' not in Path(__file__).with_name('camaro_individual.py').read_text():
        raise ValueError('Apply reviewed heat patch in an isolated research copy first')
    events()
    a,b=map(rows,sys.argv[1:])
    check(2025,a)
    check(2026,b)
    with threadpool_limits(limits=1,user_api='blas'):
        games=features(a+b)
        print(json.dumps({str(y):analyze(forecast(games,y),specialists(games,y),y)
                          for y in (2025,2026)},indent=2))
