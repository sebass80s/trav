"""Outcome-blind feature evaluation for a frozen Halmstad pilot snapshot.
Scores individual feature discrimination, not race probabilities or returns.
"""
import argparse, csv, hashlib, json, math
from collections import defaultdict
from pathlib import Path

FEATURES = {
    'form': ('form', 1, 'recent_starts', 2),
    'gait': ('gait_reliability', 1, 'recent_starts', 2),
    'speed': ('median_km_seconds_over_minute', -1, 'comparable_times', 2),
    'purse_exposure': ('median_first_prize_ksek', 1, 'known_prizes', 2),
}

def evaluate(rows, winners):
    groups=defaultdict(list); seen=set()
    for r in rows:
        race,num=int(r['race']),int(r['horse_number'])
        if (race,num) in seen: raise ValueError('duplicate horse')
        seen.add((race,num));groups[race].append(r)
    if set(groups)!=set(winners): raise ValueError('winner race mismatch')
    if any((race,num) not in seen for race,num in winners.items()): raise ValueError('winner not present')
    result={}
    for feature,(column,direction,ncol,min_n) in FEATURES.items():
        records=[]
        for race,rr in sorted(groups.items()):
            v={int(r['horse_number']):direction*float(r[column]) for r in rr if r[column] and int(r[ncol])>=min_n}
            if any(not math.isfinite(x) for x in v.values()): raise ValueError('invalid feature')
            winner=winners[race]; other=[x for k,x in v.items() if k!=winner]
            percentile=None
            if winner in v and other:
                x=v[winner]
                percentile=sum(0.5 if math.isclose(x,y,abs_tol=1e-9,rel_tol=0) else float(x>y) for y in other)/len(other)
            records.append({'race':race,'field_size':len(rr),'observed':len(v),'winner_observed':winner in v,'winner_pairwise_percentile':percentile})
        usable=[x['winner_pairwise_percentile'] for x in records if x['winner_pairwise_percentile'] is not None]
        result[feature]={'races_evaluable':len(usable),'mean_winner_percentile':sum(usable)/len(usable) if usable else None,'races':records}
    return result

def tests():
    def row(n,f,s):return {'race':'1','horse_number':str(n),'form':str(f),'recent_starts':'3','gait_reliability':'100','median_km_seconds_over_minute':str(s),'comparable_times':'2','median_first_prize_ksek':'50','known_prizes':'2'}
    a=[row(1,80,13),row(2,80,14),row(3,50,12)]
    r=evaluate(a,{1:1}); assert r['form']['mean_winner_percentile']==.75 and r['speed']['mean_winner_percentile']==.5
    assert r['gait']['mean_winner_percentile']==.5
    a[0]['form']='';assert evaluate(a,{1:1})['form']['races_evaluable']==0
    for w in ({1:4},{2:1},{}):
        try:evaluate(a,w)
        except ValueError:pass
        else:raise AssertionError('bad winners accepted')
    try:evaluate(a+[a[0]],{1:1})
    except ValueError:pass
    else:raise AssertionError('duplicate accepted')

if __name__=='__main__':
    tests()
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('snapshot',type=Path,nargs='?');p.add_argument('outcomes',type=Path,nargs='?');p.add_argument('--sha256');a=p.parse_args()
    if a.snapshot is None and a.outcomes is None:print('Synthetic evaluator checks passed');raise SystemExit(0)
    if not (a.snapshot and a.outcomes and a.sha256):p.error('snapshot, outcomes and pre-race SHA256 required')
    if hashlib.sha256(a.snapshot.read_bytes()).hexdigest()!=a.sha256:raise ValueError('snapshot checksum mismatch')
    raw=list(csv.DictReader(a.outcomes.open()));w={int(r['race']):int(r['winner']) for r in raw}
    if len(w)!=len(raw):raise ValueError('duplicate winner records or dead heat; manual review required')
    print(json.dumps(evaluate(list(csv.DictReader(a.snapshot.open())),w),indent=2))
