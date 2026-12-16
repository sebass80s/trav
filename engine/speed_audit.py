"""Experimental same-track speed comparison; audit only, no change to frozen scores."""
import argparse
import json
import re
from datetime import date
from itertools import combinations
from statistics import median, mean

DOMESTIC = set('Hd Å J Ax Kr S F Mp E Vg Ro Ö Ti Bs År G Åm Vi L B Rä'.split())


def observations(horse, cutoff, distance, method):
    groups={}; seen=set()
    for h in horse['history']:
        if not h['date'] or h['discipline']!='sulky':continue
        age=(cutoff-date.fromisoformat(h['date'])).days
        if age<=0:raise ValueError('history on or after cutoff')
        if age>90 or h['track'] not in DOMESTIC or h['raw_condition']:continue
        if not h['finish'] or not h['finish'].isdigit():continue
        match=re.fullmatch(r'(\d{1,2}),(\d)(a?)', (h['raw_time'] or '').replace(' ',''))
        if not match or ('auto' if match[3] else 'volt')!=method:continue
        m=int(h['raw_distance'].split('/')[-1]);t=60+float(match[1]+'.'+match[2])
        if abs(m-distance)>100 or not 50<=t<=180:continue
        ident=(h['track'],h['date'],h['raw_date'])
        if ident in seen:raise ValueError('duplicate historical start')
        seen.add(ident);groups.setdefault((h['track'],m),[]).append(t)
    return groups


def race_audit(race, cutoff):
    if date.fromisoformat(race['date'])<cutoff:raise ValueError('race before cutoff')
    if race['method'] not in ('auto','volt'):raise ValueError('unsupported method')
    g={h['number']:observations(h,cutoff,race['distance'],race['method']) for h in race['entrants']}
    if len(g)!=len(race['entrants']):raise ValueError('duplicate entrant')
    eligible={n:x for n,x in g.items() if sum(map(len,x.values()))>=2}
    pairs={n:[] for n in g}; shared={n:set() for n in g}
    for (a,x),(b,y) in combinations(sorted(eligible.items()),2):
        common=x.keys() & y.keys()
        if not common:continue
        # Average signed within-group comparisons; never compare across tracks.
        z=mean(1 if median(x[k])<median(y[k])-1e-9 else 0 if median(x[k])>median(y[k])+1e-9 else .5 for k in sorted(common))
        pairs[a].append(z);pairs[b].append(1-z);shared[a].update(common);shared[b].update(common)
    rows=[]
    for n,x in sorted(g.items()):
        count=sum(map(len,x.values())); overlapping=sum(len(x[k]) for k in shared[n]);opponents=len(pairs[n])
        rows.append(dict(number=n,eligible_times=count,shared_times=overlapping,opponents=opponents,
                         experimental_speed=100*mean(pairs[n]) if opponents>=2 and overlapping>=2 else None))
    return dict(race=race['number'],entries=rows)


def audit(doc, cutoff, selected):
    cutoff=date.fromisoformat(cutoff);selected=set(selected)
    races=[race_audit(r,cutoff) for r in doc['races'] if r['number'] in selected]
    if not races or len(races)!=len(selected):raise ValueError('unknown or duplicate race selection')
    entries=[h for r in races for h in r['entries']]
    return dict(races=races,entrants=len(entries),eligible_times=sum(h['eligible_times'] for h in entries),at_least_two_times=sum(h['eligible_times']>=2 for h in entries),scored=sum(h['experimental_speed'] is not None for h in entries))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('parsed');p.add_argument('--as-of',required=True);p.add_argument('--races',nargs='+',type=int,required=True);a=p.parse_args()
    with open(a.parsed,encoding='utf-8') as f:doc=json.load(f)
    print(json.dumps(audit(doc,a.as_of,a.races),indent=2,allow_nan=False))
