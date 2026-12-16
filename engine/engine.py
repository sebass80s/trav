"""Reusable exploratory trav feature engine. Standard library; no network or market inputs."""
import argparse
import hashlib
import json
import math
from datetime import date, timedelta
from statistics import median

VERSION = '0.2c-research'
WEIGHTS = {'form':25,'speed':20,'opposition':20,'driver':10,'start':10,
           'distance':5,'gait_reliability':5,'stable':5}
POINTS = {1:100,2:75,3:60,4:40,5:25}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def day(value):
    d = date.fromisoformat(value)
    require(d.isoformat() == value, 'use YYYY-MM-DD dates')
    return d


def integer(v, minimum=0):
    require(type(v) is int and v >= minimum, 'invalid integer')
    return v


def number(v, minimum, maximum=math.inf):
    require(type(v) in (int,float) and math.isfinite(v) and minimum <= v <= maximum,
            'invalid numeric value')
    return v


def combine(features):
    require(set(features) <= set(WEIGHTS), 'unknown feature')
    seen = {k:number(v,0,100) for k,v in features.items() if v is not None}
    coverage = sum(WEIGHTS[k] for k in seen)
    low = sum(WEIGHTS[k]*v/100 for k,v in seen.items())
    return dict(coverage_pct=coverage, partial_score=low+(100-coverage)/2,
                missing_lower=low, missing_upper=low+100-coverage)


def percentiles(values):
    if len(values) < 3:
        return {}
    return {k:100*sum(.5 if v==u else float(v>u) for j,u in values.items() if j!=k)/(len(values)-1)
            for k,v in values.items()}


def distance_group(m):
    return 'sprint' if m<1800 else 'medium' if m<2400 else 'long'


def distance_contrast(m, mt, o, ot):
    if min(m,o)<2:
        return None
    return 50+50*((mt+2)/(m+4)-(ot+2)/(o+4))


def counts(obj, cutoff, minimum, stable=False):
    if obj is None:
        return None
    n,k=integer(obj['starts']),integer(obj['wins'])
    require(k<=n, 'wins exceed starts')
    require(bool(obj.get('source')), 'counts need source')
    first,last=day(obj['from']),day(obj['through'])
    require(first<=last<cutoff, 'counts outside pre-race cutoff')
    if stable and (first!=cutoff-timedelta(days=30) or last!=cutoff-timedelta(days=1)):
        return None
    if obj.get('complete') is not True or n<minimum:
        return None
    return k/n


def history_features(history, cutoff, nominal, method):
    recent=[]; times=[]; prizes=[]; gait=[]; dist=[]; seen=set()
    for h in history:
        d=day(h['date']); age=(cutoff-d).days
        require(age>0, 'history must precede cutoff day')
        ident=h['race_id']; require(isinstance(ident,str) and ident and ident not in seen,'duplicate or invalid historical race ID'); seen.add(ident)
        if age>90 or h['discipline']!='sulky' or h.get('scratched') is True:
            continue
        p=h['finish']; require(p=='d' or (type(p) is int and p>=0),'invalid finish')
        m=integer(h['distance'],1); require(h['method'] in ('auto','volt'),'invalid historical method')
        g=h.get('gallop'); require(g is None or type(g) is bool,'invalid gallop flag')
        if g is not None:gait.append(g)
        match=abs(m-nominal)<=100
        dist.append((match,p in (1,2,3)))
        recent.append((age,POINTS.get(p,0)))
        t=h.get('km_seconds'); prize=h.get('first_prize_sek')
        if t is not None:
            number(t,50,180)
            if match and h['method']==method and g is False and p!='d' and h.get('comparable_track') is True:
                times.append(t)
        if prize is not None:prizes.append(number(prize,1))
    w=[2**(-a/30) for a,_ in recent]
    form=min(100,max(0,sum(x*p for x,(_,p) in zip(w,recent))/sum(w))) if len(w)>=2 else None
    m=sum(a for a,b in dist);o=len(dist)-m;mt=sum(a and b for a,b in dist);ot=sum(not a and b for a,b in dist)
    return {'form':form,'gait_reliability':100*(1-sum(gait)/len(gait)) if len(gait)>=2 else None,
            'distance':distance_contrast(m,mt,o,ot),
            'speed_raw':-median(times) if len(times)>=2 else None,
            'opposition_raw':median(prizes) if len(prizes)>=2 else None,
            'recent_starts':len(recent),'known_gait':len(gait),'comparable_times':len(times),
            'known_prizes':len(prizes),'distance_matches':m,'distance_other':o}


def calculate(document):
    cutoff=day(document['as_of']); result=[]; race_ids=set()
    require(isinstance(document['races'],list) and document['races'],'empty races')
    for race in document['races']:
        rid=race['id']; require(isinstance(rid,str) and rid and rid not in race_ids,'duplicate or invalid race ID');race_ids.add(rid)
        require(day(race['date'])>=cutoff,'race precedes cutoff')
        nominal=integer(race['distance'],1); method=race['method']; require(method in ('auto','volt'),'invalid start method')
        staircase=race.get('staircase',False);require(type(staircase) is bool,'invalid staircase')
        field=[]; numbers=set(); horses=set()
        for h in race['entrants']:
            n=integer(h['number'],1); horse=h['horse_id']; require(n not in numbers and isinstance(horse,str) and horse and horse not in horses,'duplicate or invalid entrant');numbers.add(n);horses.add(horse)
            spot=integer(h['spot'],1); handicap=integer(h.get('handicap',0)); require(method!='auto' or handicap==0,'auto handicap unsupported')
            if h.get('scratched') is True:continue
            v=history_features(h['history'],cutoff,nominal,method)
            v['driver_raw']=counts(h.get('driver'),cutoff,20)
            v['stable_raw']=counts(h.get('stable'),cutoff,20,stable=True)
            ref=h.get('start_reference');v['start_raw']=None
            if ref is not None:
                expected=(method,distance_group(nominal),spot,handicap,staircase)
                actual=tuple(ref[k] for k in ('method','distance_group','spot','handicap','staircase'))
                require(actual==expected,'start reference does not match conditions')
                v['start_raw']=counts(ref,cutoff,50)
            field.append((n,horse,v))
        require(field,'empty active field')
        maps={k:percentiles({n:v[k+'_raw'] for n,_,v in field if v[k+'_raw'] is not None})
              for k in ('speed','opposition','driver','start','stable')}
        for n,horse,v in field:
            f={k:v[k] for k in ('form','distance','gait_reliability')}
            f.update({k:m.get(n) for k,m in maps.items()})
            result.append(dict(race_id=rid,horse_number=n,horse_id=horse,features=f,
                               **combine(f),evidence=v))
    return {'version':VERSION,'as_of':cutoff.isoformat(),'rows':result,
            'mean_coverage_pct':sum(r['coverage_pct'] for r in result)/len(result)}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input');args=p.parse_args()
    with open(args.input,'rb') as f:raw=f.read()
    result=calculate(json.loads(raw));result['input_sha256']=hashlib.sha256(raw).hexdigest()
    print(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False))


if __name__=='__main__':main()
