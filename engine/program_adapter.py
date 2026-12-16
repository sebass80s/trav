"""Convert parsed program to engine CSV contract, always partial history.
No external data, no actual scratch confirmation, no comparable-track assumptions.
"""
import argparse,csv,hashlib,json,re
from datetime import date
from pathlib import Path
from parse_program import parse
from ingest import normalize
from engine import calculate

# Swedish track codes encountered in the pilot. Unlisted prizes stay unknown.
DOMESTIC=set('Hd Å J Ax Kr S F Mp E Vg Ro Ö Ti Bs År G Åm Vi L B Rä'.split())

def convert_history(h, cutoff, source):
    if h['date'] is None or h['discipline']!='sulky' or h['finish'] is None or h['raw_time'] is None:return None
    if date.fromisoformat(h['date'])>=cutoff:raise ValueError('history not before cutoff')
    raw=h['raw_time'].replace(' ','')
    numeric=re.fullmatch(r'(\d{1,2}),(\d)(a?)(g?)',raw)
    # Unknown or nonnumeric times can still convey a/g notation, but unknown
    # start method is not supported by the existing engine contract.
    if numeric:
        method='auto' if numeric[3] else 'volt'
        sec=60+float(numeric[1]+'.'+numeric[2]); gallop='true' if numeric[4] else 'false'
    elif 'a' in raw:
        method='auto';sec='';gallop='true' if 'g' in raw else ''
    elif 'g' in raw:
        method='volt';sec='';gallop='true'
    else:
        return None
    prize=h['raw_first_prize'];prize=int(prize[:-1])*1000 if h['track'] in DOMESTIC and re.fullmatch(r"\d+'",prize) else ''
    return dict(history_id=h['track']+':'+h['date']+':'+h['raw_date'].split('-')[-1],date=h['date'],discipline='sulky',distance=int(h['raw_distance'].split('/')[-1]),method=method,finish=h['finish'],gallop=gallop,km_seconds=sec,first_prize_sek=prize,comparable_track='false' if h['raw_condition'] else '',source=source)

def export(pdf, out, cutoff, selected):
    d=parse(pdf);out=Path(out);cutoff=date.fromisoformat(cutoff)
    races=[];entrants=[];hist=[];excluded=0
    wanted=set(selected)
    if not wanted or not wanted<={r['number'] for r in d['races']}:raise ValueError('unknown or empty selection')
    for r in d['races']:
        if r['number'] not in wanted:continue
        if r['discipline']!='sulky':raise ValueError('selected race is not ordinary sulky')
        rid=f"{r['track']}:{r['date']}:{r['number']}";source='PDF SHA256 '+d['pdf_sha256']+f" page/race {r['number']}"
        races.append(dict(race_id=rid,date=r['date'],distance=r['distance'],method=r['method'],staircase=str(r['staircase']).lower(),source=source))
        for h in r['entrants']:
            k=dict(race_id=rid,number=h['number']);entrants.append(dict(**k,horse_id=f"{rid}:{h['number']}",spot=h['spot'],handicap=h['distance']-r['distance'],scratched='false',source=source))
            for row in h['history']:
                x=convert_history(row,cutoff,source)
                if x is None:excluded+=1;continue
                hist.append(dict(**k,**x))
    out.mkdir(parents=True,exist_ok=False)
    specs={}
    for name,rows in [('races',races),('entrants',entrants),('history',hist)]:
        if not rows:raise ValueError('empty '+name)
        path=out/(name+'.csv')
        with path.open('x',encoding='utf-8',newline='') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
        specs[name]=dict(file=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    m=dict(as_of=cutoff.isoformat(),history_scope='partial',tables=specs)
    path=out/'manifest.json';path.write_text(json.dumps(m,indent=2),encoding='utf-8')
    result=calculate(normalize(path))
    return dict(races=len(races),entrants=len(entrants),normalized_history=len(hist),excluded_history=excluded,recent_rows=sum(r['evidence']['recent_starts'] for r in result['rows']),mean_coverage_pct=result['mean_coverage_pct'],source_warnings=[{'race':r['number'],'warnings':r['warnings']} for r in d['races'] if r['number'] in wanted and r['warnings']])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('pdf');p.add_argument('out');p.add_argument('--as-of',required=True);p.add_argument('--races',type=int,nargs='+',required=True);a=p.parse_args();print(json.dumps(export(a.pdf,a.out,a.as_of,a.races),indent=2))
