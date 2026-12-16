"""Join roster with observed annual driver counts. No inferred missing counts."""
import csv, hashlib, sys
from pathlib import Path
from collections import Counter
EXPECTED = [12,15,11,15,12,12,15]

def join(rows, roster, counts):
    seen=set(); result=[]
    for r in rows:
        race,num=int(r['race']),int(r['horse_number'])
        if (race,num) in seen: raise ValueError('duplicate horse')
        seen.add((race,num))
        if race not in roster or not 1<=num<=len(roster[race]): raise ValueError('roster mismatch')
        driver=roster[race][num-1]
        n,k=counts.get(driver,(None,None))
        if n is not None and not 0<=k<=n or n==0: raise ValueError('invalid driver counts')
        result.append(dict(r,driver_code=driver,driver_annual_starts=n,driver_annual_wins=k,driver_observed_win_rate=k/n if n else None))
    expected={(race,num) for race,field in roster.items() for num in range(1,len(field)+1)}
    if seen!=expected: raise ValueError('incomplete roster')
    return result

def tests():
    a=[{'race':'1','horse_number':'1'},{'race':'1','horse_number':'2'}]
    r=join(a,{1:['a','b']},{'a':(10,2)})
    assert r[0]['driver_observed_win_rate']==.2 and r[1]['driver_observed_win_rate'] is None
    for rows,counts in [(a+a,{}),(a[:1],{}),(a,{'a':(1,2)}),(a,{'a':(0,0)})]:
        try:join(rows,{1:['a','b']},counts)
        except ValueError:pass
        else:raise AssertionError('invalid data accepted')

if __name__=='__main__':
    tests();root=Path(sys.argv[1]);roster={};counts={}
    for line in (root/'driver_roster.txt').read_text().splitlines():
        k,v=line.split(':');roster[int(k)]=v.split()
    if [len(roster[i]) for i in range(1,8)]!=EXPECTED:raise ValueError('unexpected field size')
    for line in (root/'driver_counts.txt').read_text().splitlines():
        d,n,k=line.split();counts[d]=(int(n),int(k))
    src=root/'pilot_combined.csv'
    rows=join(list(csv.DictReader(src.open())),roster,counts)
    out=root/'pilot_drivers.csv'
    with out.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    print('drivers',len(set(r['driver_code'] for r in rows)), 'known',len({r['driver_code'] for r in rows if r['driver_annual_starts'] is not None}))
    print('known per race',Counter(int(r['race']) for r in rows if r['driver_annual_starts'] is not None))
    print('total known',sum(r['driver_annual_starts'] is not None for r in rows))
    print('missing', sorted({r['driver_code'] for r in rows if r['driver_annual_starts'] is None}))
    print('source sha256',hashlib.sha256(src.read_bytes()).hexdigest());print('output sha256',hashlib.sha256(out.read_bytes()).hexdigest())
