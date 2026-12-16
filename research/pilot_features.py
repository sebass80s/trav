"""Descriptive pilot features from aligned, manually transcribed inputs.
Not a validated predictor; no odds, stakes or system construction.
"""
from datetime import date
from statistics import median
from pathlib import Path
import csv, math, sys

AS_OF = date(2026, 12, 16)

def read_groups(path):
    groups = {}
    for line in Path(path).read_text().splitlines():
        if line.strip():
            key, rows = line.split(':', 1)
            if int(key) in groups: raise ValueError('duplicate race')
            groups[int(key)] = [s.split() for s in rows.split(';')]
    return groups

def age_days(s, cutoff):
    if s.startswith('2025-'): return None  # day not available; outside recent period
    d,m=map(int,s.split('/'))
    days=(cutoff-date(cutoff.year,m,d)).days
    if days < 0: raise ValueError('future-dated performance')
    return days

def features(tokens, dates, speeds, cutoff=AS_OF):
    if not len(tokens)==len(dates)==len(speeds)==3: raise ValueError('misaligned inputs')
    recent=[]; times=[]
    for token, ds, speed in zip(tokens, dates, speeds):
        age=age_days(ds,cutoff)
        if token=='k' or token.endswith('m') or age is None or age>90:
            continue
        place=token.rstrip('g')
        if place not in ('d','0') and not place.isdigit(): raise ValueError('bad result')
        value={'1':100,'2':75,'3':60,'4':40,'5':25}.get(place,0)
        recent.append((age,value,'g' in token))
        if speed!='-':
            if 'g' in token or place=='d': raise ValueError('invalid comparable time')
            times.append(float(speed))
    n=len(recent)
    weights=[2**(-a/30) for a,_,_ in recent]
    form=min(100,max(0,sum(w*r[1] for w,r in zip(weights,recent))/sum(weights))) if n>=2 else None
    gait=100*(1-sum(r[2] for r in recent)/n) if n>=2 else None
    return {'recent_starts':n,'form':form,'gait_reliability':gait,
            'observed_gallops':sum(r[2] for r in recent),
            'comparable_times':len(times),'median_km_seconds_over_minute':median(times) if times else None}

def run(root):
    inputs=[read_groups(root/f) for f in ('form.txt','dates.txt','speed.txt')]
    if not all(set(x)==set(inputs[0]) for x in inputs): raise ValueError('race mismatch')
    results=[]
    for race in sorted(inputs[0]):
        rows=[x[race] for x in inputs]
        if not len(rows[0])==len(rows[1])==len(rows[2]): raise ValueError('horse mismatch')
        for number, triple in enumerate(zip(*rows),1):
            results.append({'race':race,'horse_number':number,**features(*triple)})
    return results

if __name__=='__main__':
    assert features(['1','dg','k'],['1/12','1/11','1/10'],['14.0','-','-'])['gait_reliability']==50
    assert features(['1','1','1'],['1/1','2/1','3/1'],['-']*3)['form'] is None
    assert math.isclose(features(['1','1','1'],['1/12','2/12','3/12'],['-']*3)['form'],100)
    try: features(['1']*3,['19/12']*3,['-']*3)
    except ValueError: pass
    else: raise AssertionError('future date accepted')
    root=Path(sys.argv[1]); rows=run(root)
    with (root/'features.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0]); writer.writeheader(); writer.writerows(rows)
    for race in range(1,8):
        rr=[r for r in rows if r['race']==race]
        print(race,len(rr),sum(r['form'] is not None for r in rr),sum(r['comparable_times']>=1 for r in rr),sum(r['comparable_times']>=2 for r in rr),sum(r['recent_starts'] for r in rr))
    print('TOTAL',len(rows),sum(r['form'] is not None for r in rows),sum(r['comparable_times']>=1 for r in rows),sum(r['comparable_times']>=2 for r in rows),sum(r['recent_starts'] for r in rows))
