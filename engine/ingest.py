"""Normalize local, source-attributed CSV tables for the research engine."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from engine import calculate, day, require


def flag(s, optional=False):
    if s == '' and optional:
        return None
    require(s in ('true','false'), 'expected true/false')
    return s == 'true'


def load_table(root, spec, required):
    path = root / spec['file']
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == spec['sha256'], 'input checksum mismatch: '+str(path))
    reader = csv.DictReader(raw.decode('utf-8-sig').splitlines())
    require(reader.fieldnames and len(set(reader.fieldnames)) == len(reader.fieldnames) and set(required) <= set(reader.fieldnames), 'missing or duplicate columns: '+str(path))
    rows = list(reader)
    require(all(None not in r and None not in r.values() for r in rows), 'malformed CSV row')
    require(all(r['source'].strip() for r in rows), 'missing source')
    return rows


def normalize(manifest_path):
    path = Path(manifest_path)
    m = json.loads(path.read_text(encoding='utf-8'))
    cutoff = day(m['as_of'])
    require(m['history_scope'] in ('partial','complete_for_declared_window'), 'declare history scope')
    specs = m['tables']
    races = {}; entrants = {}; histories = set()
    for r in load_table(path.parent, specs['races'], ['race_id','date','distance','method','staircase','source']):
        rid = r['race_id']; require(rid and rid not in races, 'duplicate race')
        races[rid] = dict(id=rid,date=r['date'],distance=int(r['distance']),method=r['method'],staircase=flag(r['staircase']),source=r['source'],entrants=[])
    for r in load_table(path.parent, specs['entrants'], ['race_id','number','horse_id','spot','handicap','scratched','source']):
        k = (r['race_id'],int(r['number'])); require(k[0] in races and k not in entrants, 'duplicate/orphan entrant')
        h = dict(number=k[1],horse_id=r['horse_id'],spot=int(r['spot']),handicap=int(r['handicap']),scratched=flag(r['scratched']),source=r['source'],history=[])
        for f in ('driver','stable','start_reference'):
            if r.get(f): h[f] = json.loads(r[f])
        entrants[k] = h; races[k[0]]['entrants'].append(h)
    for r in load_table(path.parent, specs['history'], ['race_id','number','history_id','date','discipline','distance','method','finish','gallop','km_seconds','first_prize_sek','comparable_track','source']):
        k = (r['race_id'],int(r['number'])); hk = (*k,r['history_id'])
        require(k in entrants and r['history_id'] and hk not in histories, 'duplicate/orphan history')
        require(day(r['date']) < cutoff, 'future or same-day history')
        histories.add(hk)
        finish = r['finish'] if r['finish']=='d' else int(r['finish'])
        entrants[k]['history'].append(dict(race_id=r['history_id'],date=r['date'],discipline=r['discipline'],distance=int(r['distance']),method=r['method'],finish=finish,gallop=flag(r['gallop'],True),km_seconds=float(r['km_seconds']) if r['km_seconds'] else None,first_prize_sek=float(r['first_prize_sek']) if r['first_prize_sek'] else None,comparable_track=flag(r['comparable_track'],True),source=r['source']))
    doc = dict(as_of=cutoff.isoformat(),races=list(races.values()),provenance=dict(history_scope=m['history_scope'],tables=specs))
    calculate(doc)  # validate all active entrants before writing
    return doc


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('manifest');p.add_argument('output',type=Path);a=p.parse_args()
    doc=normalize(a.manifest)
    with a.output.open('x',encoding='utf-8') as f:json.dump(doc,f,indent=2,ensure_ascii=False,allow_nan=False)
    print(json.dumps({'races':len(doc['races']),'entrants':sum(len(r['entrants']) for r in doc['races']),'history_rows':sum(len(h['history']) for r in doc['races'] for h in r['entrants']),'history_scope':doc['provenance']['history_scope']},indent=2))

if __name__=='__main__':main()
