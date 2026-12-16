"""Audit pilot data and quantify uncertainty in observed gallop proportions."""
import csv, math, sys, json
from collections import Counter
from pathlib import Path

def wilson(k,n,z=1.959963984540054):
    if n<=0 or not 0<=k<=n: raise ValueError('invalid counts')
    p=k/n; den=1+z*z/n
    center=(p+z*z/(2*n))/den
    half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return max(0,center-half),min(1,center+half)

def audit(rows):
    seen=set(); result=[]
    for r in rows:
        key=(int(r['race']),int(r['horse_number']))
        if key in seen: raise ValueError('duplicate horse')
        seen.add(key)
        n,k,t,p=map(lambda f:int(r[f]),('recent_starts','observed_gallops','comparable_times','known_prizes'))
        if not (0<=k<=n<=3 and 0<=t<=n and 0<=p<=n): raise ValueError('inconsistent counts')
        if bool(r['form'])!=(n>=2): raise ValueError('inconsistent form')
        for f in ('form','gait_reliability'):
            if r[f] and not 0<=float(r[f])<=100: raise ValueError('invalid score')
        if bool(r['gait_reliability'])!=(n>=2): raise ValueError('inconsistent gait')
        if n>=2 and not math.isclose(float(r['gait_reliability']),100*(1-k/n)): raise ValueError('inconsistent gait rate')
        if bool(r['median_km_seconds_over_minute'])!=(t>0): raise ValueError('inconsistent speed')
        if bool(r['median_first_prize_ksek'])!=(p>0): raise ValueError('inconsistent prize')
        a,b=wilson(k,n) if n else (None,None)
        result.append({'race':key[0],'horse_number':key[1],'n':n,'gallops':k,'gallop_lower':a,'gallop_upper':b,'form_available':n>=2,'comparable_times_ge2':t>=2,'prizes_ge2':p>=2})
    return result

def tests():
    assert math.isclose(wilson(0,3)[1],.5614970317550455)
    assert math.isclose(wilson(0,2)[1],.6576197724933469)
    assert math.isclose(wilson(3,3)[0],1-wilson(0,3)[1])
    for k,n in [(1,0),(4,3),(-1,3)]:
        try: wilson(k,n)
        except ValueError: pass
        else: raise AssertionError('bad counts accepted')

if __name__=='__main__':
    tests(); src=Path(sys.argv[1]); rows=audit(list(csv.DictReader(src.open())))
    if Counter(r['race'] for r in rows)!=dict(enumerate([12,15,11,15,12,12,15],1)): raise ValueError('unexpected field size')
    out=src.with_name('uncertainty.csv')
    with out.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    print('Horses:',len(rows),'starts:',sum(r['n'] for r in rows),'gallops:',sum(r['gallops'] for r in rows))
    print('n:',Counter(r['n'] for r in rows))
    print('Zero observed gallops with >=2 starts:',Counter(r['n'] for r in rows if r['n']>=2 and r['gallops']==0))
    print('Both form and >=2 comparable times:',sum(r['form_available'] and r['comparable_times_ge2'] for r in rows))
    print('All three available:',sum(r['form_available'] and r['comparable_times_ge2'] and r['prizes_ge2'] for r in rows))
