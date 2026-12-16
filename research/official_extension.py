"""Coverage audit of official additional recent performance rows. No scoring."""
import csv,re,sys,hashlib
from datetime import date
from pathlib import Path
from pilot_features import AS_OF,read_groups

def candidate(time,finish,excluded,method):
    if excluded or finish=='d':return False
    return re.fullmatch(r'\d{1,2}\.\d'+('a' if method=='auto' else ''),time) is not None

def run(root):
    key=lambda r:(int(r['race']),int(r['horse_number']))
    cond={key(r):r for r in csv.DictReader((root/'conditions.csv').open())}
    feat={key(r):r for r in csv.DictReader((root/'features.csv').open())}
    dates=read_groups(root/'dates.txt'); base_dates={k:{date(AS_OF.year,int(d.split('/')[1]),int(d.split('/')[0])) for d in dates[k[0]][k[1]-1] if '/' in d} for k in cond}
    extra={k:[] for k in cond}; seen=set()
    for r in csv.DictReader((root/'official_extra_recent.csv').open()):
        k=key(r);d=date.fromisoformat(r['date']);age=(AS_OF-d).days
        if k not in cond or not 0<=age<=90 or d in base_dates[k] or (k,d) in seen:raise ValueError(('invalid/duplicate row',k,d))
        seen.add((k,d));extra[k].append(r)
    results=[]
    for k,c in cond.items():
        f=feat[k];m,o,t=map(int,(c['distance_matches'],c['distance_other'],f['comparable_times']));b=int(c['start_distance'])-int(c['handicap_m']);add=extra[k];dm=sum(abs(int(r['distance'])-b)<=100 for r in add);do=len(add)-dm;dt=sum(abs(int(r['distance'])-b)<=100 and candidate(r['time'],r['finish'],r['excluded'],c['start_method']) for r in add)
        results.append(dict(race=k[0],horse_number=k[1],extra_recent=len(add),distance_before=m,distance_after=m+dm,other_before=o,other_after=o+do,times_before=t,times_after=t+dt))
    return results

def summary(rr):
    return [len(rr),sum(r['extra_recent'] for r in rr),sum(r['distance_before']>=2 for r in rr),sum(r['distance_after']>=2 for r in rr),sum(r['times_before']>=2 for r in rr),sum(r['times_after']>=2 for r in rr),sum(min(r['distance_after'],r['other_after'])>=2 for r in rr)]
if __name__=='__main__':
    assert candidate('14.5a','1','','auto') and not candidate('14.5a','1','wet','auto')
    assert not candidate('ua','0','','auto') and not candidate('14.5ag','1','','auto')
    assert candidate('14.5','2','','volt') and not candidate('14.5a','2','','volt')
    root=Path(sys.argv[1]);rows=run(root);out=root/'official_extension_audit.csv'
    with out.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    for i in range(1,8):print(i,summary([r for r in rows if r['race']==i]))
    print('TOTAL',summary(rows));print('SHA256',hashlib.sha256(out.read_bytes()).hexdigest())
