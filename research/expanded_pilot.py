"""Independent exploratory extension of the frozen pilot. Never modifies original data.
Requires verified manual source inputs. No probability calibration or betting actions.
"""
import csv, json, math, sys, hashlib
from datetime import date
from pathlib import Path
from statistics import median
from collections import defaultdict, Counter
from pilot_features import AS_OF, read_groups, age_days
from official_extension import run as audit_extension, candidate
from partial_model import W, calculate, percentiles, score
POINTS={'1':100,'2':75,'3':60,'4':40,'5':25}

def distance_contrast(m,mt,o,ot):
    if not (0<=mt<=m and 0<=ot<=o):raise ValueError('bad counts')
    if min(m,o)<2:return None
    # Beta(2,2) smoothing; arbitrary research choice, not a calibrated effect.
    return 50+50*((mt+2)/(m+4)-(ot+2)/(o+4))

def summarize(recent):
    n=len(recent); w=[2**(-r[0]/30) for r in recent]
    form=min(100,max(0,sum(x*POINTS.get(r[1],0) for x,r in zip(w,recent))/sum(w))) if n>=2 else None
    gait=100*(1-sum(r[2] for r in recent)/n) if n>=2 else None
    times=[r[3] for r in recent if r[3] is not None]
    return dict(recent_starts=n,form=form,gait_reliability=gait,observed_gallops=sum(r[2] for r in recent),comparable_times=len(times),median_km_seconds_over_minute=median(times) if times else None)

def run(root):
    key=lambda r:(int(r['race']),int(r['horse_number']))
    def load(f):return {key(r):r for r in csv.DictReader((root/f).open())}
    audit={key(r):r for r in audit_extension(root)}; cond=load('conditions.csv'); drivers=load('pilot_drivers.csv')
    if set(cond)!=set(drivers) or set(audit)!=set(cond):raise ValueError('key mismatch')
    groups=[read_groups(root/f) for f in ('form.txt','dates.txt','speed.txt','distances.txt')]
    extra=defaultdict(list)
    for r in csv.DictReader((root/'official_extra_recent.csv').open()):extra[key(r)].append(r)
    ref=json.loads((root/'auto_reference.json').read_text()); updated=[]; info={}; refs=defaultdict(dict)
    for k,c in cond.items():
        race,num=k; nominal=int(c['start_distance'])-int(c['handicap_m']);method=c['start_method']; recent=[]; dist=[]
        for p,d,t,m in zip(*(g[race][num-1] for g in groups)):
            age=age_days(d,AS_OF)
            if age is None or age>90 or p=='k' or p.endswith('m'):continue
            place=p.rstrip('g'); recent.append((age,place,'g' in p,float(t) if t!='-' else None));dist.append((abs(int(m)-nominal)<=100,place in ('1','2','3')))
        for r in extra[k]:
            age=(AS_OF-date.fromisoformat(r['date'])).days; p=r['finish'];t=r['time'];match=abs(int(r['distance'])-nominal)<=100
            time=float(t.rstrip('a')) if match and candidate(t,p,r['excluded'],method) else None
            recent.append((age,p,'g' in t,time));dist.append((match,p in ('1','2','3')))
        v=summarize(recent); m=sum(a for a,b in dist);o=len(dist)-m;mt=sum(a and b for a,b in dist);ot=sum(not a and b for a,b in dist)
        if m!=audit[k]['distance_after'] or v['comparable_times']!=audit[k]['times_after']:raise ValueError('audit mismatch')
        ds=distance_contrast(m,mt,o,ot)
        if method=='auto':
            cat='staircase' if c['staircase']=='True' else ('sprint' if nominal<1800 else 'medium');spot=int(c['start_spot']);vals=ref[cat]
            if not 1<=spot<=len(vals):raise ValueError('bad reference spot')
            refs[race][num]=float(vals[spot-1])
        info[k]=dict(distance_matches=m,distance_other=o,distance_top3=mt,other_top3=ot,distance_contrast=ds,reference_auto_win_pct=refs[race].get(num))
        updated.append(dict(drivers[k],**{f:'' if x is None else str(x) for f,x in v.items()}))
    start_scores={r:percentiles(v) for r,v in refs.items()}; results=[]
    for row in calculate(updated):
        k=key(row);race,num=k;f={x:row[x] for x in W if row[x] is not None};a=info[k]
        if num in start_scores.get(race,{}):f['start']=start_scores[race][num]
        if a['distance_contrast'] is not None:f['distance']=a['distance_contrast']
        results.append(dict(race=race,horse_number=num,**{x:f.get(x) for x in W},**score(f),**a))
    return results,updated

def tests():
    assert distance_contrast(1,1,2,0) is None
    assert distance_contrast(2,2,2,0)>50 and distance_contrast(2,0,2,2)<50
    assert distance_contrast(2,1,2,1)==50
    assert summarize([(1,'1',False,13.0),(2,'1',True,14.0)])['gait_reliability']==50
    assert summarize([])['form'] is None
if __name__=='__main__':
    tests();root=Path(sys.argv[1]);rows,updated=run(root);out=root/'expanded_model.csv'
    with out.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    print('starts',sum(int(r['recent_starts']) for r in updated),'gallops',sum(int(r['observed_gallops']) for r in updated))
    print('observed',{k:sum(r[k] is not None for r in rows) for k in W})
    print('coverage',dict(sorted(Counter(r['coverage_pct'] for r in rows).items())),'mean',sum(r['coverage_pct'] for r in rows)/len(rows))
    for r in range(1,8):
        a=[x for x in rows if x['race']==r];print(r,len(a),sum(x['coverage_pct'] for x in a)/len(a),sum(x['coverage_pct']>=60 for x in a),sum(x['coverage_pct']>=80 for x in a))
    print('SHA256',hashlib.sha256(out.read_bytes()).hexdigest())
