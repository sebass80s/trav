"""Private preflight only. Never rewrite a horse name on approximate similarity."""
import json
import re
import sys
import unicodedata
from collections import defaultdict


def key(name):
    name=re.sub(r'\s*\([A-Z]{2,3}\)$','',name.upper().strip())
    return ''.join(ch for ch in unicodedata.normalize('NFKD',name) if ch.isalnum())


def signatures(s):
    return {s}|{s[:i]+s[i+1:] for i in range(len(s))}


def one(a,b):
    if abs(len(a)-len(b))>1:
        return False
    if a==b:
        return False
    if len(a)!=len(b):
        small,large=sorted((a,b),key=len)
        return small in signatures(large)
    diff=[i for i in range(len(a)) if a[i]!=b[i]]
    if len(diff)==1:
        return True
    i=diff[0]
    return diff==[i,i+1] and a[i:i+2]==b[i:i+2][::-1]


def near(keys):
    index=defaultdict(list)
    candidates=set()
    for k in sorted(set(keys)):
        for sig in signatures(k):
            for old in index[sig]:
                if one(old,k):
                    candidates.add((old,k))
            index[sig].append(k)
    return sorted(candidates)


def audit(rows, entrants=()):
    hist=defaultdict(list)
    dates=defaultdict(list)
    bykey=defaultdict(set)
    ids=defaultdict(set)
    for r in rows:
        if r['scratched']:
            continue
        name=r['horse_name_raw']
        hist[name].append(r)
        dates[name,r['date']].append(r)
        bykey[key(name)].add(name)
        if r.get('horse_id') is not None:
            ids[r['horse_id']].add(name)
    blocked={}
    doubles=[]
    for (n,d),runs in sorted(dates.items()):
        if len(runs)<2:
            continue
        blocked.setdefault(n,d)
        same_track=len({r['track'] for r in runs})==1
        distinct=len({r['race'] for r in runs})==len(runs)
        trainer=len({r.get('trainer') for r in runs})==1 and bool(runs[0].get('trainer'))
        doubles.append(dict(name=n,date=d,possible_heats=len(runs)==2 and same_track and distinct and trainer))
    pairs=[]
    for x,y in near(bykey):
        for a in sorted(bykey[x]):
            for b in sorted(bykey[y]):
                def common(fields):
                    return bool({tuple(r[k] for k in fields) for r in hist[a] if all(r.get(k) for k in fields)}
                               &{tuple(r[k] for k in fields) for r in hist[b] if all(r.get(k) for k in fields)})
                pairs.append(dict(names=[a,b],same_trainer=common(['trainer']),
                                  same_day=common(['date']),same_race=common(['date','track','race'])))
    checks=[]
    for n in entrants:
        k=key(n)
        matches=sorted(bykey.get(k,()))
        state=('ambiguous' if len(matches)>1 else 'exact' if n in hist else
               'review_format' if matches else 'missing')
        checks.append(dict(name=n,state=state,candidates=matches,
            blocked=[a for a in matches if a in blocked],
            similar=sorted(a for z in bykey if one(k,z) for a in bykey[z]) if not matches else []))
    return dict(active=sum(map(len,hist.values())),names=len(hist),ids=len(ids),
        id_variants=[sorted(v) for v in ids.values() if len(v)>1],
        collisions=[sorted(v) for v in bykey.values() if len(v)>1],pairs=pairs,doubles=doubles,
        blocked_names=len(blocked),later_starts=sum(r['date']>d for n,d in blocked.items() for r in hist[n]),
        checks=checks)


if __name__=='__main__':
    entrants=[]
    if len(sys.argv)>2:
        with open(sys.argv[2]) as source:
            entrants=json.load(source)
    with open(sys.argv[1]) as source:
        print(json.dumps(audit(map(json.loads,source),entrants),ensure_ascii=False,indent=2))
