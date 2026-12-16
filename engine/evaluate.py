"""Reusable frozen-snapshot comparison. No network, betting or probability calibration."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
from statistics import mean


def load_snapshot(path, expected_sha, race_column='race'):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected_sha:
        raise ValueError('snapshot checksum mismatch')
    rows = {}
    for r in csv.DictReader(raw.decode('utf-8-sig').splitlines()):
        key = (r[race_column], int(r['horse_number']))
        if not key[0] or key[1] < 1 or key in rows:
            raise ValueError('invalid or duplicate entrant')
        score, cov, lo, hi = (float(r[k]) for k in ('partial_score','coverage_pct','missing_lower','missing_upper'))
        if not all(math.isfinite(x) for x in (score,cov,lo,hi)) or not (0 <= cov <= 100 and -1e-8 <= lo <= score <= hi <= 100+1e-8):
            raise ValueError('invalid score or coverage')
        if not math.isclose(hi-lo,100-cov,abs_tol=1e-8) or not math.isclose(score,(lo+hi)/2,abs_tol=1e-8):
            raise ValueError('inconsistent missing-data bounds')
        rows[key] = (score,cov)
    if not rows:
        raise ValueError('empty snapshot')
    return rows


def validate_models(models):
    if not models:
        raise ValueError('no models')
    keys = set(next(iter(models.values())))
    if not keys or any(set(m)!=keys for m in models.values()):
        raise ValueError('different declared fields')
    return keys


def audit(models):
    keys = validate_models(models)
    common = [k for k in keys if all(m[k][1]>=60 for m in models.values())]
    return {'entrants':len(keys),'races':len({k[0] for k in keys}),
            'common_60':len(common), 'models':{name:{'mean_coverage':mean(v[1] for v in m.values()),
            'coverage_ge60':sum(v[1]>=60 for v in m.values()),'coverage_ge80':sum(v[1]>=80 for v in m.values()),
            'zero_coverage':sum(v[1]==0 for v in m.values())} for name,m in models.items()}}


def metrics(values, winners):
    rows=[]
    for race in sorted(winners):
        field={k[1]:v for k,v in values.items() if k[0]==race}
        win=winners[race]
        if win not in field or len(field)<2:
            continue
        x=field[win]; others=[v for n,v in field.items() if n!=win]
        eq=lambda y:math.isclose(x,y,abs_tol=1e-9,rel_tol=0)
        tied=sum(eq(y) for y in others); above=sum(y>x and not eq(y) for y in others)
        rows.append({'race':race,'field':len(field),'winner_percentile':(len(others)-above-.5*tied)/len(others),'top1_credit':1/(tied+1) if above==0 else 0})
    return {'races_evaluable':len(rows),'mean_winner_percentile':mean(r['winner_percentile'] for r in rows) if rows else None,'sum_top1_credit':sum(r['top1_credit'] for r in rows),'races':rows}


def evaluate(models, market, winners, scratches=()):
    keys=validate_models(models); scratches=set(scratches)
    if set(market)!=keys or any(not math.isfinite(v) or not 0<=v<=100 for v in market.values()):
        raise ValueError('invalid market snapshot')
    if not scratches<=keys or set(winners)!={k[0] for k in keys} or any((r,n) not in keys-scratches for r,n in winners.items()):
        raise ValueError('invalid outcomes/scratches')
    if 'market' in models:
        raise ValueError('reserved model name')
    active=keys-scratches; common={k for k in active if all(m[k][1]>=60 for m in models.values())}
    sources={name:{k:v[0] for k,v in m.items()} for name,m in models.items()};sources['market']=market
    return {label:{name:metrics({k:v[k] for k in field},winners) for name,v in sources.items()} for label,field in [('all_active',active),('common_60',common)]}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('manifest',type=Path);p.add_argument('--outcomes',type=Path);p.add_argument('--scratches',type=Path);a=p.parse_args()
    manifest=json.loads(a.manifest.read_text());root=a.manifest.parent
    models={name:load_snapshot(root/m['file'],m['sha256'],m.get('race_column','race')) for name,m in manifest['models'].items()}
    report=audit(models)
    if a.outcomes:
        ref=manifest['market'];raw=(root/ref['file']).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=ref['sha256']:raise ValueError('market checksum mismatch')
        market={}
        for r in csv.DictReader(raw.decode('utf-8-sig').splitlines()):
            k=(r[ref.get('race_column','race')],int(r['horse_number']))
            if k in market:raise ValueError('duplicate market row')
            market[k]=float(r[ref.get('column','market_share_rounded')])
        rows=list(csv.DictReader(a.outcomes.open()));w={r['race']:int(r['winner']) for r in rows}
        if len(w)!=len(rows):raise ValueError('duplicate winner / dead heat')
        scratches=[(r['race'],int(r['horse_number'])) for r in csv.DictReader(a.scratches.open())] if a.scratches else []
        report['evaluation']=evaluate(models,market,w,scratches)
    elif a.scratches: p.error('scratches require outcomes')
    print(json.dumps(report,indent=2,allow_nan=False))

if __name__=='__main__':main()
