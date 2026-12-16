"""Audit historical ATG result structure, not pre-race features.

No network, no identity linkage or market timestamps inferred.
"""
def audit(game, expected, event_date, track):
    if game.get("status") != "results" or game.get("type") != "V64":
        raise ValueError("not a finished V64 game")
    races = game["races"]
    numbers = [r["number"] for r in races]
    if len(set(numbers)) != len(numbers) or not set(expected)<=set(numbers):
        raise ValueError("unexpected race set")
    summary=[]
    for r in races:
        n=r["number"]
        if r["date"]!=event_date or r["track"]["name"]!=track or r["status"]!="results":
            raise ValueError("event mismatch")
        if n not in expected:
            continue
        starts=r["starts"]
        nums=[s["number"] for s in starts]
        scratch=r["result"]["scratchings"] if "scratchings" in r["result"] else []
        if not isinstance(scratch,list) or any(type(i) is not int for i in scratch):
            raise ValueError("unknown scratch format")
        if len(set(nums))!=len(nums) or len(set(scratch))!=len(scratch) or not set(scratch)<=set(nums):
            raise ValueError("invalid field")
        active=[s for s in starts if s["number"] not in scratch]
        if any(not isinstance(s.get("result"),dict) or not s["result"] for s in active):
            raise ValueError("missing outcome")
        winners=[s["number"] for s in active if s["result"].get("place")==1]
        if len(winners)!=1:
            raise ValueError("missing winner or dead heat")
        def valid_id(x):
            return (type(x) is int and x>0) or (isinstance(x,str) and bool(x.strip()))
        horses=[s.get("horse",{}).get("id") for s in active]
        drivers=[s.get("driver",{}).get("id") for s in active]
        trainers=[(s.get("horse",{}).get("trainer") or {}).get("id") for s in active]
        market=[(s.get("pools",{}).get("V64") or {}).get("betDistribution") for s in active]
        market_ok=all(type(v) is int and 0<=v<=10000 for v in market)
        target=expected[n]
        summary.append(dict(race=n,printed=len(starts),actual=len(active),
            field_count_match=len(starts)==target[0],
            scratches_match=set(scratch)==set(target[1]),winner_match=winners==[target[2]],
            horse_ids=sum(map(valid_id,horses)),driver_ids=sum(map(valid_id,drivers)),
            trainer_ids=sum(map(valid_id,trainers)),
            distinct_horse_ids=len(set(horses))==len(horses) and all(map(valid_id,horses)),
            market_values=sum(type(v) is int for v in market),
            market_raw_sum=sum(market) if market_ok else None))
    return dict(races=summary,match=all(r["field_count_match"] and r["scratches_match"] and r["winner_match"] for r in summary),
                market_timestamp_verified=False,national_coverage_verified=False)
