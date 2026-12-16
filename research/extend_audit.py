"""Descriptive audit of the extra two displayed profile rows per horse, V75-1."""
from datetime import date
import csv, sys
from pathlib import Path
from pilot_features import AS_OF

def additional(rows, prior):
    seen=set(); result=[]
    for r in rows:
        h=int(r['horse_number']); d=r['date']; key=(h,d)
        if key in seen: raise ValueError('duplicate profile row')
        seen.add(key)
        if h not in prior:raise ValueError('unknown horse')
        day=date.fromisoformat(d); age=(AS_OF-day).days
        if age<0:raise ValueError('future row')
        if age>90 or r['finish']=='scratch':continue
        dist=int(r['distance']);time=r['time'];p=r['finish']
        match=abs(dist-2140)<=100
        # Candidate only: profile does not preserve all track condition marks.
        comp=match and time.endswith('a') and 'g' not in time and p!='d'
        if comp:float(time[:-1])
        result.append(dict(horse_number=h,match=match,other=not match,top3=p in ('1','2','3'),candidate_time=comp))
    return result

def main(root):
    base={int(r['horse_number']):r for r in csv.DictReader((root/'conditions.csv').open()) if r['race']=='1'}
    speed={int(r['horse_number']):int(r['comparable_times']) for r in csv.DictReader((root/'features.csv').open()) if r['race']=='1'}
    rows=list(csv.DictReader((root/'profile_extra.csv').open()));extras=additional(rows,base)
    out=[]
    for h in sorted(base):
        x=[r for r in extras if r['horse_number']==h]; a=base[h]
        nm=int(a['distance_matches'])+sum(r['match'] for r in x); no=int(a['distance_other'])+sum(r['other'] for r in x)
        nc=speed[h]+sum(r['candidate_time'] for r in x)
        out.append(dict(horse_number=h,extra_recent=len(x),distance_matches_before=a['distance_matches'],distance_matches_after=nm,distance_other_before=a['distance_other'],distance_other_after=no,comparable_times_before=speed[h],candidate_times_after=nc))
    with (root/'profile_extension_audit.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=out[0]);w.writeheader();w.writerows(out)
    print('Extra older displayed rows:',len(rows),'eligible extra recent:',len(extras))
    print('Candidates >=2 times',sum(r['comparable_times_before']>=2 for r in out),sum(r['candidate_times_after']>=2 for r in out))
    print('>=2 matches and >=2 others',sum(int(r['distance_matches_before'])>=2 and int(r['distance_other_before'])>=2 for r in out),sum(r['distance_matches_after']>=2 and r['distance_other_after']>=2 for r in out))
    print('>=2 target',sum(int(r['distance_matches_before'])>=2 for r in out),sum(r['distance_matches_after']>=2 for r in out))
if __name__=='__main__':
    assert additional([{'horse_number':'1','date':'2026-12-01','distance':'2140','finish':'2','time':'14.1ag'}],{1:{}})[0]['candidate_time']==False
    assert additional([{'horse_number':'1','date':'2026-12-01','distance':'2140','finish':'2','time':'14.1a'}],{1:{}})[0]['candidate_time']==True
    main(Path(sys.argv[1]))
