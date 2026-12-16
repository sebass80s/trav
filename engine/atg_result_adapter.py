"""Normalize finished ATG results into an explicitly retrospective dataset.

Do not use embedded horse/driver/trainer statistics as pre-race inputs.
No nationwide completeness, cross-provider identity or slot verification.
"""
import hashlib
import json

def identifier(value):
    if type(value) is int and value>0:
        return "atg:"+str(value)
    if isinstance(value,str) and value.strip() and value==value.strip():
        return "atg:"+value
    raise ValueError("invalid source identifier")

def market_audit(starts, scratches, pool):
    def share(s):
        return (s.get("pools",{}).get(pool) or {}).get("betDistribution")
    active=[s for s in starts if s["number"] not in scratches]
    def total(rows):
        values=[share(s) for s in rows]
        return sum(values) if all(type(v) is int and 0<=v<=10000 for v in values) else None
    a,f=total(active),total(starts)
    # Allow only rounding at the supplied integer precision, not an arbitrary deficit.
    def near(v,n):
        return v is not None and abs(v-10000)<=n*.5+1e-8
    if near(a,len(active)):
        status="active_total_consistent"
    elif near(f,len(starts)) and a is not None and a>0:
        status="full_total_consistent"
    else:
        status="unexplained_or_missing"
    return dict(active_sum=a,full_sum=f,scratched_sum=total([s for s in starts if s["number"] in scratches]),
                status=status,timestamp_verified=False,eligible_for_aligned_market=False)

def normalize(game, selected, event_date, track):
    pool=game.get("type")
    if game.get("status")!="results" or pool not in ("V64","V75","V85","V86"):
        raise ValueError("unsupported game")
    selected=list(selected)
    if not selected or len(set(selected))!=len(selected):
        raise ValueError("invalid race selection")
    races=game["races"]
    matching=[r for r in races if r["date"]==event_date and r["track"]["name"]==track]
    lookup={r["number"]:r for r in matching}
    if len(lookup)!=len(matching) or not set(selected)<=set(lookup):
        raise ValueError("unexpected race set")
    output=[]
    for n in selected:
        r=lookup[n]
        if r["date"]!=event_date or r["track"]["name"]!=track or r["status"]!="results":
            raise ValueError("event mismatch")
        starts=r["starts"]
        nums=[s["number"] for s in starts]
        scratch=r["result"].get("scratchings",[])
        if (not isinstance(scratch,list) or any(type(v) is not int or v<1 for v in nums+scratch)
            or len(set(nums))!=len(nums) or len(set(scratch))!=len(scratch) or not set(scratch)<=set(nums)):
            raise ValueError("invalid field")
        entries=[]
        for s in starts:
            if s["number"] in scratch:
                continue
            res=s["result"]
            if not isinstance(res,dict) or not res:
                raise ValueError("missing outcome")
            if res.get("startNumber",s["number"])!=s["number"]:
                raise ValueError("result number mismatch")
            h=s["horse"]
            entries.append(dict(number=s["number"],horse_id=identifier(h["id"]),
                driver_id=identifier(s["driver"]["id"]),trainer_id=identifier(h["trainer"]["id"]),
                place=res.get("place"),winner=res.get("place")==1,
                raw_post_position=s.get("postPosition"),raw_distance=s.get("distance"),
                raw_km_time=res.get("kmTime"),raw_final_odds=res.get("finalOdds"),
                galloped=res.get("galloped"),disqualified=res.get("disqualified")))
        if len(entries)<2 or len({e["horse_id"] for e in entries})!=len(entries) or sum(e["winner"] for e in entries)!=1:
            raise ValueError("invalid actual field or winner")
        output.append(dict(race=n,source_race_id=identifier(r["id"]),date=event_date,track=track,
            raw_sport=r.get("sport"),raw_method=r.get("startMethod"),raw_distance=r.get("distance"),
            printed=len(starts),scratches=sorted(scratch),actual_starters=len(entries),
            entries=entries,market_audit=market_audit(starts,set(scratch),pool)))
    return dict(kind="retrospective_result_only",source="ATG racinginfo",event_date=event_date,
        pool_type=pool,source_game_id=identifier(game["id"]),source_digest=hashlib.sha256(json.dumps(game,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()).hexdigest(),
        source_digest_basis="canonical decoded JSON",national_coverage_verified=False,
        cross_provider_identity_verified=False,actual_slots_verified=False,races=output)
