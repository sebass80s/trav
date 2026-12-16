"""Join frozen PDF-only scores to historical outcomes, without recalculating.

Research reconstruction only: PDF availability at analytical cutoff unverified.
Never use retrospective ATG statistics to compute the PDF scores.
"""
from statistics import mean
import unicodedata
import re
from collections import Counter
from evaluate import metrics
from atg_result_adapter import normalize

def label(s):
    return " ".join(unicodedata.normalize("NFC",s).casefold().split())

def match_label(pdf,horse):
    """Strict source-specific matching, never fuzzy matching or identity inference."""
    a,b=label(pdf),label(horse["name"])
    if a==b: return "exact"
    if a.removesuffix("*").rstrip()==b: return "program_asterisk"
    m=re.fullmatch(r"(.+?)\s*\(([a-z]{2})\)",a)
    if m:
        stem=m[1].removesuffix("*").rstrip()
        country=horse.get("nationality")
        if stem==b:
            if not isinstance(country,str): return "nationality_missing_or_unknown"
            if country.casefold()!=m[2]: return "nationality_mismatch"
            return "country_confirmed"
    return "unmatched"

def compare(program, scored, game, selected, day, track, alternatives=None):
    selected=list(selected)
    actual=normalize(game,selected,day,track)
    results={r["race"]:r for r in actual["races"]}
    cards={r["number"]:r for r in program["races"]}
    raw={r["number"]:r for r in game["races"] if r["date"]==day and r["track"]["name"]==track}
    score_rows=scored["rows"]
    scores={(r["race_id"],r["horse_number"]):r["partial_score"] for r in score_rows}
    if len(scores)!=len(score_rows): raise ValueError("duplicate score")
    expected=set()
    active={}
    winners={}
    mismatches=[]
    label_counts=Counter()
    for n in selected:
        p=cards[n];r=results[n];g=raw[n]
        if p["date"]!=day or p["track"]!=track or p["discipline"]!="sulky":
            raise ValueError("program event mismatch")
        if g.get("sport")!="trot" or g["track"].get("countryCode")!="SE":
            raise ValueError("outcome discipline or country mismatch")
        rid=f"{track}:{day}:{n}"
        horses={h["number"]:h for h in p["entrants"]}
        starters={s["number"]:s for s in g["starts"]}
        if set(horses)!=set(starters): raise ValueError("different field numbers")
        keys={(rid,k) for k in horses}
        expected.update(keys)
        if not keys<=set(scores): raise ValueError("missing scores")
        statuses=[match_label(h["name"],starters[k]["horse"]) for k,h in horses.items()]
        label_counts.update(statuses)
        mismatch=sum(s not in ("exact","program_asterisk","country_confirmed") for s in statuses)
        if mismatch:
            mismatches.append(dict(race=n,labels=mismatch))
            continue
        if p["distance"]!=g["distance"] or p["method"]!=dict(auto="auto",volte="volt").get(g["startMethod"]):
            raise ValueError("race conditions mismatch")
        for e in r["entries"]:
            active[(rid,e["number"])]=scores[(rid,e["number"])]
            if e["winner"]: winners[rid]=e["number"]
    if expected!=set(scores): raise ValueError("unexpected score field")
    if mismatches:
        return dict(status="label_mismatch",mismatches=mismatches,label_counts=dict(label_counts),eligible_for_calibration=False)
    m=metrics(active,winners)
    if m["races_evaluable"]!=len(selected): raise ValueError("unevaluable race")
    report=dict(status="retrospective_only",races=m["races_evaluable"],
        label_counts=dict(label_counts),actual_starts=len(active),mean_winner_percentile=m["mean_winner_percentile"],
        top1_credit=m["sum_top1_credit"],mean_coverage=mean(r["coverage_pct"] for r in score_rows),
        eligible_for_calibration=False,market_timestamp_verified=False)
    if alternatives is not None:
        report["rank_diagnostics"]={}
        for name,values in alternatives.items():
            if set(values)!=expected: raise ValueError("variant field mismatch")
            v=metrics({k:values[k] for k in active},winners)
            if v["races_evaluable"]!=len(selected): raise ValueError("variant race mismatch")
            report["rank_diagnostics"][name]=dict(mean_winner_percentile=v["mean_winner_percentile"],top1_credit=v["sum_top1_credit"])
    return report
