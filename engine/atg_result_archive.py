"""Merge normalized retrospective ATG outcomes locally, with explicit provenance.

Not a model calibration archive. Does not confer completeness or pre-race status.
Never commit output to a public repository.
"""
import argparse
import copy
import json
import re
from datetime import date
from pathlib import Path
from collections import Counter

def day(s):
    d=date.fromisoformat(s)
    if d.isoformat()!=s: raise ValueError("noncanonical date")
    return d

def combine(documents, split_date):
    split=day(split_date)
    races={}
    event_keys={}
    observations=0
    for doc in documents:
        if doc.get("kind")!="retrospective_result_only" or doc.get("source")!="ATG racinginfo":
            raise ValueError("not a retrospective ATG result document")
        if doc.get("pool_type") not in ("V64","V75","V85","V86"):
            raise ValueError("invalid pool")
        if not re.fullmatch(r"[a-f0-9]{64}",doc.get("source_digest","")):
            raise ValueError("missing source digest")
        if doc.get("source_digest_basis")!="canonical decoded JSON":
            raise ValueError("unknown digest basis")
        game_id=doc["source_game_id"]
        if not isinstance(game_id,str) or not game_id.startswith("atg:") or len(game_id)<=4:
            raise ValueError("missing game identity")
        for r in doc["races"]:
            observations+=1
            if day(r["date"])!=day(doc["event_date"]):
                raise ValueError("event date mismatch")
            rid=r["source_race_id"]
            if not isinstance(rid,str) or not rid.startswith("atg:") or len(rid)<=4:
                raise ValueError("missing race identity")
            key=(r["date"],r["track"],r["race"])
            if key in event_keys and event_keys[key]!=rid:
                raise ValueError("conflicting race identities")
            event_keys[key]=rid
            entries=r["entries"]
            numbers=[e["number"] for e in entries]
            scratches=r["scratches"]
            if (any(type(n) is not int or n<1 for n in numbers+scratches)
                or len(set(numbers+scratches))!=len(numbers+scratches)
                or len(entries)<2 or r["actual_starters"]!=len(entries)
                or r["printed"]!=len(entries)+len(scratches)
                or any(type(e["winner"]) is not bool for e in entries)
                or sum(e["winner"] for e in entries)!=1
                or len({e["horse_id"] for e in entries})!=len(entries)):
                raise ValueError("invalid normalized race")
            # Pool-specific market summaries do not define race identity.
            core=copy.deepcopy({k:v for k,v in r.items() if k!="market_audit"})
            core["entries"].sort(key=lambda e:e["number"])
            core["scratches"].sort()
            provenance=dict(game_id=game_id,pool=doc["pool_type"],digest=doc["source_digest"],
                            market_audit=copy.deepcopy(r["market_audit"]))
            if rid in races:
                if races[rid]["race"]!=core:
                    raise ValueError("conflicting observations of same race")
                if provenance not in races[rid]["sources"]:
                    races[rid]["sources"].append(provenance)
            else:
                races[rid]=dict(race=core,sources=[provenance])
    if not races: raise ValueError("empty result archive")
    ordered=sorted(races.values(),key=lambda x:(x["race"]["date"],x["race"]["track"],x["race"]["race"]))
    counts=Counter()
    for item in ordered:
        item["sources"].sort(key=lambda x:(x["pool"],x["game_id"],x["digest"]))
        item["partition"]="earlier" if day(item["race"]["date"])<split else "later"
        counts[item["partition"]]+=1
    return dict(kind="retrospective_result_archive",split_date=split.isoformat(),
                observations=observations,duplicates=observations-len(ordered),
                national_coverage_verified=False,pre_race_features_verified=False,
                eligible_for_calibration=False,races=ordered,
                summary=dict(unique_races=len(ordered),actual_starts=sum(x["race"]["actual_starters"] for x in ordered),
                    earlier_races=counts["earlier"],later_races=counts["later"],
                    dates=len({x["race"]["date"] for x in ordered})))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("inputs",nargs="+",type=Path)
    p.add_argument("--split-date",required=True)
    p.add_argument("--output",required=True,type=Path)
    a=p.parse_args()
    result=combine([json.loads(f.read_text(encoding="utf-8")) for f in a.inputs],a.split_date)
    with a.output.open("x",encoding="utf-8") as f:
        json.dump(result,f,ensure_ascii=False,indent=2,allow_nan=False)
    print(json.dumps(result["summary"]))
