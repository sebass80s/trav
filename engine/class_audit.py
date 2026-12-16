"""Class exposure diagnostics using published first prize as an imperfect proxy."""
import argparse,json,re
from datetime import date
from itertools import combinations
from statistics import median
from speed_audit import DOMESTIC


def audit(doc, as_of, purses):
    cutoff=date.fromisoformat(as_of); rows=[]; conflicts=[]; comparisons=0; shared_races=0
    selected=[r for r in doc['races'] if str(r['number']) in purses]
    if len(selected)!=len(purses) or not selected:raise ValueError('invalid race selection')
    for race in selected:
        target=purses[str(race['number'])]
        if type(target) is not int or target<=0:raise ValueError('invalid current purse')
        if date.fromisoformat(race['date'])<cutoff:raise ValueError('race before cutoff')
        meetings={}; horse_rows=[]
        for h in race['entrants']:
            prizes=[]; at_level=0; top3=0; lower_top3=0; unknown=0; recent=0; seen=set()
            for s in h['history']:
                if not s['date'] or s['discipline']!='sulky' or s['finish'] is None:continue
                age=(cutoff-date.fromisoformat(s['date'])).days
                if age<=0:raise ValueError('history on or after cutoff')
                if age>90:continue
                key=(s['track'],s['date'],s['raw_date'].split('-')[-1]);finish=s['finish']
                if key in seen:raise ValueError('duplicate historical start')
                seen.add(key);recent+=1
                raw=s['raw_first_prize'] or ''
                if s['track'] not in DOMESTIC or not re.fullmatch(r"\d+'",raw) or int(raw[:-1])==0:
                    unknown+=1;continue
                p=int(raw[:-1])*1000;prizes.append(p)
                meetings.setdefault(key,[]).append((h['number'],finish,p))
                if p>=target:at_level+=1;top3+=finish in ('1','2','3')
                else:lower_top3+=finish in ('1','2','3')
            horse_rows.append(dict(race=race['number'],number=h['number'],recent=recent,known_prizes=len(prizes),unknown_prizes=unknown,median_prize=median(prizes) if prizes else None,at_level=at_level,top3_at_level=top3,top3_below=lower_top3))
        for key, group in meetings.items():
            if len(group)<2:continue
            if len({v[2] for v in group})!=1:conflicts.append(dict(race=race['number'],historical_key=key));continue
            shared_races+=1;comparisons+=sum(1 for _ in combinations(group,2))
        rows.extend(horse_rows)
    return dict(entrants=len(rows),recent=sum(r['recent'] for r in rows),known_prizes=sum(r['known_prizes'] for r in rows),at_least_two_prizes=sum(r['known_prizes']>=2 for r in rows),experienced_at_level=sum(r['at_level']>0 for r in rows),top3_at_level=sum(r['top3_at_level']>0 for r in rows),top3_below=sum(r['top3_below']>0 for r in rows),shared_historical_races=shared_races,pairwise_meetings=comparisons,conflicts=conflicts,rows=rows)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('parsed');p.add_argument('--as-of',required=True);p.add_argument('--purses',required=True,help='JSON mapping race number to published first prize SEK');a=p.parse_args()
    with open(a.parsed,encoding='utf-8') as f:doc=json.load(f)
    print(json.dumps(audit(doc,a.as_of,json.loads(a.purses)),indent=2,allow_nan=False))
