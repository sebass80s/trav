"""Offline single-track prospective experiment from a local PDF and field manifest.

No network, no automatic wagering. Source declarations are not independent proof.
"""
import argparse
import hashlib
import json
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
from engine import calculate, day, require
from historical_sources import decode, encode
from ingest import normalize
from pdf_atg_backtest import match_label
from premiere import construct, timestamp, LEGS
from program_adapter import export
from program_index import checked_card, read_checked

STOCKHOLM=ZoneInfo("Europe/Stockholm")

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def market_summary(entries, scores, quantum):
    if all("market_bp" not in e for e in entries):
        return None
    require(all(type(e.get("market_bp")) is int and 0<=e["market_bp"]<=10000
                and e["market_bp"]%quantum==0 for e in entries),"incomplete or invalid market shares")
    active=[e for e in entries if not e["scratched"]]
    total=sum(e["market_bp"] for e in entries)
    live=sum(e["market_bp"] for e in active)
    require(abs(total-10000)<=len(entries)*quantum/2 or abs(live-10000)<=len(active)*quantum/2,
            "market shares inconsistent with rounding")
    require(live>0,"empty active market mass")
    leader=max(e["market_bp"] for e in active)
    model_top=max(scores[e["number"]]["partial_score"] for e in active)
    return dict(active_sum_bp=live,market_leaders=sorted(e["number"] for e in active if e["market_bp"]==leader),
                model_leaders=sorted(e["number"] for e in active if scores[e["number"]]["partial_score"]==model_top),
                same_top=any(e["market_bp"]==leader and scores[e["number"]]["partial_score"]==model_top for e in active),
                aligned_timestamp_independently_verified=False)

def prepare(doc, root, now=None):
    now=now or datetime.now(timezone.utc)
    require(now.tzinfo is not None,"timezone required")
    require(doc["kind"]=="single_track_premiere_manifest","wrong manifest kind")
    pool=doc["pool"]
    legs=doc["legs"]
    require(pool in LEGS and len(legs)==LEGS[pool],"wrong leg count")
    require(doc.get("active_field_confirmed") is True,"field confirmation required")
    capture=timestamp(doc["captured_at"])
    first=timestamp(doc["first_start_at"])
    received=timestamp(doc["program"]["retrieved_at"])
    require(received<=capture<=now<first,"invalid prospective time order")
    d=day(doc["date"])
    cutoff=day(doc["as_of"])
    require(first.astimezone(STOCKHOLM).date()==d and cutoff<d
            and cutoff<=capture.astimezone(STOCKHOLM).date(),"invalid event or cutoff")
    track=doc["track"]
    require(isinstance(track,str) and track.strip(),"missing track")
    nums=[leg["race"] for leg in legs]
    require(all(type(n) is int and n>0 for n in nums) and len(set(nums))==len(nums),"invalid race selection")
    require([leg["leg"] for leg in legs]==list(range(1,len(legs)+1)),"invalid leg order")
    spec=doc["program"]
    for k in ("source","permission_reference"):
        require(isinstance(spec.get(k),str) and spec[k].strip(),"missing program provenance")
    raw=read_checked(Path(root)/spec["file"],spec["sha256"])
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"source.pdf"
        path.write_bytes(raw)
        card=checked_card(path,spec["sha256"])
        cards={r["number"]:r for r in card["races"]}
        require(set(nums)<=set(cards),"race missing from program")
        for n in nums:
            r=cards[n]
            require((r["date"],r["track"],r["discipline"])==(doc["date"],track,"sulky"),"program event mismatch")
        out=Path(tmp)/"normalized"
        export(path,out,doc["as_of"],nums)
        model_input=normalize(out/"manifest.json")
        scored=calculate(model_input)
    rows={(r["race_id"],r["horse_number"]):r for r in scored["rows"]}
    require(len(rows)==len(scored["rows"]),"duplicate score")
    expected=set()
    quantum=doc.get("market_rounding_bp",1)
    require(type(quantum) is int and quantum in (1,10,100),"invalid market rounding precision")
    rank_legs=[]
    markets=[]
    for leg in legs:
        p=cards[leg["race"]]
        rid=f'{track}:{doc["date"]}:{leg["race"]}'
        require((leg["distance"],leg["method"])==(p["distance"],p["method"]),"race conditions differ")
        horses={h["number"]:h for h in p["entrants"]}
        entries=leg["entries"]
        supplied={e["number"]:e for e in entries}
        require(len(horses)==len(p["entrants"]) and len(supplied)==len(entries)
                and set(horses)==set(supplied),"declared field mismatch")
        require(all(type(e["scratched"]) is bool for e in entries),"unknown scratch state")
        for n,e in supplied.items():
            require(match_label(horses[n]["name"],e) in ("exact","program_asterisk","country_confirmed"),"field label mismatch")
        expected.update((rid,n) for n in horses)
        values={n:rows[(rid,n)] for n in horses}
        active=[dict(number=n,score=values[n]["partial_score"],coverage=values[n]["coverage_pct"])
                for n,e in supplied.items() if not e["scratched"]]
        rank_legs.append(dict(leg=leg["leg"],race_id=rid,entries=active))
        market=market_summary(entries,values,quantum)
        if market is not None:
            markets.append(dict(leg=leg["leg"],**market))
    require(expected==set(rows),"score field mismatch")
    if markets:
        require(len(markets)==len(legs) and isinstance(doc.get("market_source"),str)
                and doc["market_source"].strip(),"market provenance or leg missing")
        require(timestamp(doc["market_captured_at"])<=capture and received<=timestamp(doc["market_captured_at"]),
                "invalid market capture time")
    rank=dict(kind="experimental_rank_input",pool=pool,budget_sek=doc["budget_sek"],
        row_price_sek=doc["row_price_sek"],participants=doc.get("participants",1),captured_at=doc["captured_at"],first_start_at=doc["first_start_at"],
        field_source=doc["field_source"],price_source=doc["price_source"],model_version=scored["version"],
        score_source="normalized input SHA256 "+sha(encode(model_input)),active_field_confirmed=True,legs=rank_legs)
    system=construct(rank)
    return dict(kind="private_prospective_experiment",created_at=now.isoformat(),
                manifest_sha256=sha(encode(doc)),field_manifest=doc,program_sha256=sha(raw),program_received_at=spec["retrieved_at"],
                score_sha256=sha(encode(scored)),model_input=model_input,score_snapshot=scored,rank_input=rank,
                system=system,market_source=doc.get("market_source"),market_comparison=markets,
                market_captured_at=doc.get("market_captured_at"),market_blended=False,validated_for_play=False)

def save(manifest,output):
    path=Path(output).resolve()
    require(path.suffix==".json" and not any((p/".git").exists() for p in path.parents),
            "choose private output outside git")
    raw=Path(manifest).read_bytes()
    doc=decode(raw)
    result=prepare(doc,Path(manifest).parent)
    payload=encode(result)
    with path.open("xb") as f:f.write(payload)
    return dict(file_sha256=sha(payload),rows=result["system"]["rows"],cost_ore=result["system"]["cost_ore"],
                validated_for_play=False)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args()
    print(json.dumps(save(a.manifest,a.output),sort_keys=True))
