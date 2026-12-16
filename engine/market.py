"""Frozen rounded market shares, verified before conditioning on starters."""
import csv
import hashlib
import math
from pathlib import Path


def load_market(path, sha256, keys, race_column='race', share_column='market_share_rounded'):
    raw=Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=sha256:
        raise ValueError('market checksum mismatch')
    shares={}
    for r in csv.DictReader(raw.decode('utf-8-sig').splitlines()):
        key=(r[race_column],int(r['horse_number']))
        v=float(r[share_column])
        if key in shares or not math.isfinite(v) or not 0<=v<=100 or not v.is_integer():
            raise ValueError('invalid or duplicate rounded market share')
        shares[key]=v
    if set(shares)!=set(keys):
        raise ValueError('market field mismatch')
    for race in {r for r,n in shares}:
        field=[v for (r,n),v in shares.items() if r==race]
        if abs(sum(field)-100)>len(field)*.5+1e-8:
            raise ValueError('market share total inconsistent with rounding')
    return shares


def condition(shares, active):
    active=set(active)
    if not active or not active<=set(shares):
        raise ValueError('invalid active field')
    # Apply the same zero floor as the original rounded-share comparator.
    adjusted={k:max(shares[k],.25) for k in sorted(active)}
    total=sum(adjusted.values())
    return {k:v/total for k,v in adjusted.items()}
