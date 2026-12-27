"""Camaro Speed v0.1: offline, exploratory speed reference; never changes Camaro scores."""
import argparse
import json
import math
from collections import defaultdict
from datetime import date
from pathlib import Path
from statistics import median
from engine import percentiles

TARGET_DAYS = 90
REFERENCE_DAYS = 365
MIN_PEERS = 20
MIN_RACES = 5
MIN_TIMES = 2
MIN_FIELD = 3

def require(ok, message):
    if not ok:
        raise ValueError(message)

def day(x):
    d = date.fromisoformat(x)
    require(d.isoformat() == x, "ISO date required")
    return d

def string(x):
    require(isinstance(x, str) and x.strip() == x and bool(x), "nonempty canonical label required")
    return x

def positive(x):
    require(type(x) is int and x > 0, "positive integer required")
    return x

def race_params(row):
    require(row["method"] in ("auto", "volt"), "invalid method")
    return string(row["track"]), positive(row["distance"]), row["method"], string(row["condition"])

def normalize_observations(rows, cutoff):
    """Validate identities, race keys and dates; exclude unavailable/future rows."""
    seen, races, accepted = set(), {}, []
    excluded = defaultdict(int)
    for r in rows:
        hid, rid = string(r["horse_id"]), string(r["race_id"])
        d, available = day(r["date"]), day(r["available_on"])
        require(available >= d, "availability precedes outcome")
        require(r["identity_verified"] is True, "verified stable horse ID required")
        string(r["source"])
        string(r["availability_source"])
        string(r["condition_source"])
        key = race_params(r)
        require(r["discipline"] in ("sulky", "monte"), "invalid discipline")
        require(type(r["gallop"]) is bool or r["gallop"] is None, "invalid gallop state")
        require(type(r["scratched"]) is bool and type(r["disqualified"]) is bool, "invalid outcome state")
        require((rid, hid) not in seen, "duplicate horse/race")
        seen.add((rid,hid))
        # Actual distance can differ between entrants in a handicap race.
        meta = (d, key[0], key[2], key[3], r["discipline"])
        require(races.setdefault(rid, meta) == meta, "conflicting race metadata")
        t = r["km_seconds"]
        require(t is None or (type(t) in (float,int) and math.isfinite(t) and 50 <= t <= 180), "invalid km time")
        if d >= cutoff or available >= cutoff:
            reason = "not_available_before_cutoff"
        elif (cutoff-d).days > REFERENCE_DAYS:
            reason = "too_old"
        elif r["discipline"] != "sulky" or r["scratched"] or r["disqualified"] or r["gallop"] is not False or t is None:
            reason = "ineligible_performance"
        elif key[3] == "unknown":
            reason = "unknown_track_condition"
        else:
            accepted.append(dict(horse_id=hid,race_id=rid,date=d,key=key,time=t))
            continue
        excluded[reason] += 1
    return accepted, dict(excluded)

def audit(doc):
    require(doc["kind"] == "camaro-speed-v1", "unknown input kind")
    cutoff = day(doc["cutoff"])
    rows, excluded = normalize_observations(doc["observations"], cutoff)
    groups, horses = defaultdict(list), defaultdict(list)
    for r in rows:
        groups[r["key"]].append(r)
        horses[r["horse_id"]].append(r)
    fields, seen_races = [], set()
    for race in doc["targets"]:
        rid = string(race["race_id"])
        require(rid not in seen_races, "duplicate target race")
        seen_races.add(rid)
        require(day(race["date"]) >= cutoff, "target precedes cutoff")
        require(race["method"] in ("auto","volt"), "invalid target method")
        entrants, ids, nums = [], set(), set()
        for h in race["entrants"]:
            hid, number = string(h["horse_id"]), positive(h["number"])
            require(h["identity_verified"] is True and hid not in ids and number not in nums, "invalid target identity")
            require(h["scratched"] is False, "supply only active entrants")
            ids.add(hid); nums.add(number)
            distance = positive(h["distance"])
            samples, eligible, counts = [], 0, []
            for t in horses[hid]:
                if (cutoff-t["date"]).days > TARGET_DAYS or abs(t["key"][1]-distance)>100 or t["key"][2]!=race["method"]:
                    continue
                eligible += 1
                peers = defaultdict(list)
                race_ids = set()
                for p in groups[t["key"]]:
                    # Neither the target horse nor its own historical race enters its reference.
                    if p["horse_id"] == hid or p["race_id"] == t["race_id"]:
                        continue
                    peers[p["horse_id"]].append(p["time"])
                    race_ids.add(p["race_id"])
                if len(peers)<MIN_PEERS or len(race_ids)<MIN_RACES:
                    continue
                values = [median(v) for v in peers.values()]
                samples.append(100*sum(0.5 if abs(t["time"]-v)<1e-9 else float(t["time"]<v) for v in values)/len(values))
                counts.append(len(values))
            entrants.append(dict(number=number,eligible_times=eligible,matched_times=len(samples),
                reference_speed=median(samples) if len(samples)>=MIN_TIMES else None,
                min_reference_horses=min(counts) if counts else None,experimental_speed=None))
        require(len(entrants)>=2, "target field too small")
        known={e["number"]:e["reference_speed"] for e in entrants if e["reference_speed"] is not None}
        ranked=percentiles(known) if len(known)>=MIN_FIELD else {}
        for e in entrants:e["experimental_speed"]=ranked.get(e["number"])
        fields.append(dict(race_id=rid,entrants=entrants))
    require(fields,"empty targets")
    entries=[e for r in fields for e in r["entrants"]]
    scored=sum(e["experimental_speed"] is not None for e in entries)
    return dict(kind="camaro-speed-research-v1",cutoff=doc["cutoff"],fields=fields,
        observations_eligible=len(rows),observations_excluded=excluded,groups=len(groups),
        entrants=len(entries),scored=scored,coverage_pct=100*scored/len(entries),
        coverage_gate_met=100*scored>=80*len(entries),production_enabled=False,
        provenance_independently_verified=False)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args()
    output=a.output.resolve()
    require(output.suffix==".json" and not any((d/".git").exists() for d in output.parents),"output must be private outside git")
    with a.input.open(encoding="utf-8") as f:doc=json.load(f)
    result=audit(doc)
    with output.open("x",encoding="utf-8") as f:json.dump(result,f,indent=2,allow_nan=False)
    print(json.dumps({k:v for k,v in result.items() if k!="fields"},sort_keys=True))

if __name__=="__main__":main()
