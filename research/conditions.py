"""Descriptive distance exposure and current starting conditions, no predictive scoring."""
import csv, sys, hashlib
from pathlib import Path
from pilot_features import read_groups, age_days, AS_OF
FIELD=[12,15,11,15,12,12,15]
BASE={1:2140,2:2140,3:2140,4:2140,5:1640,6:2140,7:2140}
VOLT_BASE={2:9,4:6,7:5}

def exposure(tokens, dates, distances, nominal):
    if not len(tokens)==len(dates)==len(distances)==3: raise ValueError('unaligned rows')
    matching=[]; other=[]
    for t,d,m in zip(tokens,dates,distances):
        a=age_days(d,AS_OF); m=int(m)
        if not 1000<=m<=4500: raise ValueError('distance out of range')
        if a is None or a>90 or t=='k' or t.endswith('m'): continue
        p=t.rstrip('g'); (matching if abs(m-nominal)<=100 else other).append(p)
    top=lambda v:sum(p in ('1','2','3') for p in v)
    return dict(distance_matches=len(matching),distance_other=len(other),distance_top3=top(matching),other_top3=top(other),distance_top3_rate=top(matching)/len(matching) if matching else None)

def conditions(race,num):
    if race not in BASE or not 1<=num<=FIELD[race-1]:raise ValueError('invalid number')
    extra=20 if race in VOLT_BASE and num>VOLT_BASE[race] else 0
    return dict(start_method='volt' if race in VOLT_BASE else 'auto',start_distance=BASE[race]+extra,start_spot=num-VOLT_BASE[race] if extra else num,handicap_m=extra,staircase=race in (3,6))

def run(root):
    forms,dates,dist=[read_groups(root/f) for f in ('form.txt','dates.txt','distances.txt')]
    if set(forms)!=set(dates) or set(forms)!=set(dist) or set(forms)!=set(BASE):raise ValueError('race mismatch')
    rows=[]
    for r in sorted(BASE):
        if not len(forms[r])==len(dates[r])==len(dist[r])==FIELD[r-1]:raise ValueError('field mismatch')
        for n,args in enumerate(zip(forms[r],dates[r],dist[r]),1):
            rows.append(dict(race=r,horse_number=n,**conditions(r,n),**exposure(*args,BASE[r])))
    return rows

def tests():
    assert conditions(2,10)['start_spot']==1 and conditions(2,10)['handicap_m']==20
    assert conditions(4,6)['handicap_m']==0 and conditions(7,15)['start_spot']==10
    assert conditions(3,9)['staircase'] and conditions(5,12)['start_distance']==1640
    v=exposure(['1','dg','3m'],['1/12','1/11','1/10'],['2140','1640','2140'],2140)
    assert v['distance_matches']==1 and v['distance_other']==1 and v['distance_top3']==1 and v['other_top3']==0
    assert exposure(['1','2','3'],['1/12','2/12','3/12'],['2040','2240','2241'],2140)['distance_matches']==2
    assert exposure(['1','2','3'],['1/1','2/1','3/1'],['2140']*3,2140)['distance_matches']==0

if __name__=='__main__':
    tests();root=Path(sys.argv[1]);rows=run(root);out=root/'conditions.csv'
    with out.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    print('Horses',len(rows),'matches',sum(r['distance_matches'] for r in rows),'other',sum(r['distance_other'] for r in rows))
    print('SHA256',hashlib.sha256(out.read_bytes()).hexdigest())
