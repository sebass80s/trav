"""Private coverage audit. Read Finnish Veikkaus programme text in race order."""
from collections import Counter
import json
import re
import sys
from camaro_capacity_shadow import verify
from camaro_shadow import load


def name_key(name):
    return re.sub(r'[\W_]', '', name.upper().split('*')[0].split(' (')[0])


def extract(text, year):
    lines=[re.sub(r'^L\d+@P[\d-]+: *','',s).strip() for s in text.splitlines() if s.strip()]
    index={}
    for i,line in enumerate(lines[:-1]):
        m=re.search(r'Yht:.*?\b'+str(year)+r':\s*(\d+)\s+(\d+)-',line)
        if not m or '*' not in lines[i+1]:
            continue
        key=name_key(lines[i+1])
        if key in index:
            raise ValueError('Ambiguous programme name')
        starts,wins=map(int,m.groups())
        if not key or wins>starts:
            raise ValueError('Bad annual record')
        index[key]=(starts,wins)
    return index


def audit(doc,text):
    verify(doc)
    year=int(doc['card']['date'][:4])
    if not doc['card']['date'].endswith('-12-31') or not doc['history_through'].startswith(str(year)):
        raise ValueError('Designed for full calendar-year archives at year end')
    index=extract(text,year)
    entries=[e for r in doc['races'] for e in r['field']]
    keys=Counter(name_key(e['name']) for e in entries)
    if len(keys)!=len(entries) or keys.keys()-index.keys():
        raise ValueError('Incomplete or ambiguous match, check manually')
    out=[]
    for e in entries:
        n,w=index[name_key(e['name'])]
        out.append(dict(name=e['name'],archive=e['starts'],programme=n,wins=w,gap=n-e['starts']))
    return out


if __name__=='__main__':
    with open(sys.argv[2]) as source:
        print(json.dumps(audit(load(sys.argv[1]),source.read()),ensure_ascii=False))
