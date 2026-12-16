"""Fixed, descriptive rank diagnostics, not model selection.

Compute alternatives from PDF-only feature scores before joining any outcomes.
Missing values remain neutral; no fitting or weight changes.
"""
import math
from engine import WEIGHTS,combine

def variants(scored):
    out={name:{} for name in ("uniform","baseline",*[f"only_{k}" for k in WEIGHTS],*[f"without_{k}" for k in WEIGHTS])}
    for r in scored["rows"]:
        key=(r["race_id"],r["horse_number"])
        if key in out["baseline"]:
            raise ValueError("duplicate score")
        f=r["features"]
        if set(f)!=set(WEIGHTS):
            raise ValueError("unexpected features")
        base=combine(f)["partial_score"]
        if not math.isclose(base,r["partial_score"],abs_tol=1e-9,rel_tol=0):
            raise ValueError("inconsistent frozen score")
        out["uniform"][key]=50
        out["baseline"][key]=base
        for k in WEIGHTS:
            out["only_"+k][key]=50 if f[k] is None else f[k]
            out["without_"+k][key]=combine({**f,k:None})["partial_score"]
    if not out["baseline"]:
        raise ValueError("empty score field")
    return out

def aggregate(reports):
    if not reports: raise ValueError("empty reports")
    names=set(reports[0]["rank_diagnostics"])
    if any(set(r["rank_diagnostics"])!=names for r in reports):
        raise ValueError("different variant sets")
    races=sum(r["races"] for r in reports)
    if races<1: raise ValueError("empty race field")
    return {name:dict(
        mean_winner_percentile=sum(r["races"]*r["rank_diagnostics"][name]["mean_winner_percentile"] for r in reports)/races,
        top1_credit=sum(r["rank_diagnostics"][name]["top1_credit"] for r in reports))
        for name in sorted(names)}
