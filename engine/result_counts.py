"""Build research count features from normalized, complete race results.

Offline only. Completeness and identity declarations require external verification.
Do not infer denominators from selected horses' last-five histories.
"""
from collections import Counter
from datetime import timedelta
from engine import day, integer, require, distance_group

SCOPE = "swedish_sulky_results"


def build(doc, as_of):
    cutoff = day(as_of)
    require(doc["scope"] == SCOPE, "incompatible scope")
    require(doc["complete"] is True, "incomplete source")
    require(isinstance(doc["source"], str) and doc["source"].strip(), "missing source")
    first, last = day(doc["from"]), day(doc["through"])
    require(first <= cutoff-timedelta(days=365) and last == cutoff-timedelta(days=1),
            "source must cover entire prior 365 days and end before cutoff")
    # Coverage dates must come from an independently checked calendar, including
    # dates on which no racing occurred. This is a declaration, not proof.
    days = doc["covered_dates"]
    require(isinstance(days, list) and len(days) == len(set(days)), "duplicate coverage dates")
    require({day(d) for d in days} == {first+timedelta(days=i)
            for i in range((last-first).days+1)}, "missing calendar dates")
    counts = {k: Counter() for k in ("driver", "stable", "start_reference")}
    wins = {k: Counter() for k in counts}
    seen = set()
    for r in doc["races"]:
        rid = r["id"]
        require(isinstance(rid, str) and rid and rid not in seen, "duplicate race")
        seen.add(rid)
        d = day(r["date"])
        require(first <= d <= last, "race outside source period")
        require(r["discipline"] == "sulky", "unsupported discipline")
        method = r["method"]
        require(method in ("auto", "volt"), "unsupported start method")
        dist = integer(r["distance"], 1)
        stairs = r["staircase"]
        require(type(stairs) is bool, "invalid staircase")
        field = r["entries"]
        require(len(field) == integer(r["declared_actual_starters"], 2), "incomplete field")
        numbers, horses, slots = set(), set(), set()
        winners = 0
        for h in field:
            n = integer(h["number"], 1)
            spot = integer(h["actual_spot"], 1)
            handicap = integer(h["handicap"])
            require(method != "auto" or handicap == 0, "invalid auto handicap")
            require(n not in numbers and (spot, handicap) not in slots, "duplicate start")
            numbers.add(n)
            slots.add((spot, handicap))
            for key in ("horse_id", "driver_id", "trainer_id"):
                require(isinstance(h[key], str) and h[key].strip(), "missing stable identity")
            require(h["horse_id"] not in horses, "duplicate horse")
            horses.add(h["horse_id"])
            require(type(h["winner"]) is bool, "unknown outcome")
            winners += int(h["winner"])
            if d < cutoff-timedelta(days=365):
                continue
            keys = {"driver": h["driver_id"],
                    "start_reference": (method, distance_group(dist), spot, handicap, stairs)}
            if d >= cutoff-timedelta(days=30):
                keys["stable"] = h["trainer_id"]
            for kind, k in keys.items():
                counts[kind][k] += 1
                wins[kind][k] += int(h["winner"])
        require(winners == 1, "dead heat or missing winner; manual review required")
    require(bool(seen), "no races")
    rows = {}
    for kind, data in counts.items():
        window = 30 if kind == "stable" else 365
        def item(k, n):
            row = dict(starts=n, wins=wins[kind][k], source=doc["source"],
                       complete=True, through=last.isoformat(),
                       **{"from": (cutoff-timedelta(days=window)).isoformat()})
            if kind == "start_reference":
                row.update(dict(zip(("method","distance_group","spot","handicap","staircase"),k)))
            else:
                row["identity"] = k
            return row
        rows[kind] = [item(k,n) for k,n in sorted(data.items())]
    return dict(as_of=cutoff.isoformat(), scope=SCOPE,
                source_completeness_independently_verified=False,
                rows=rows)


def attach(target, reference):
    """Attach only exact stable IDs and matching actual/projected slots.

    Caller must independently verify provenance, source coverage and target slots.
    Original declared slots alone do not qualify.
    """
    import copy
    require(target["as_of"] == reference["as_of"], "cutoff mismatch")
    require(reference["scope"] == SCOPE, "incompatible scope")
    out = copy.deepcopy(target)
    rows = reference["rows"]
    keys = ("method","distance_group","spot","handicap","staircase")
    maps = {kind: {r["identity"]:r for r in rows[kind]} for kind in ("driver","stable")}
    maps["start_reference"] = {tuple(r[k] for k in keys):r for r in rows["start_reference"]}
    require(all(len(maps[k]) == len(rows[k]) for k in maps), "duplicate reference key")
    for r in out["races"]:
        for h in r["entrants"]:
            for kind, field in (("driver","driver_id"),("stable","trainer_id")):
                h.pop(kind,None)
                if h.get(field) in maps[kind]:
                    h[kind] = {k:v for k,v in maps[kind][h[field]].items() if k != "identity"}
            h.pop("start_reference",None)
            if h.get("slot_basis") == "verified_actual_or_projected":
                key = (r["method"],distance_group(r["distance"]),h["spot"],
                       h.get("handicap",0),r.get("staircase",False))
                if key in maps["start_reference"]:
                    h["start_reference"] = maps["start_reference"][key]
    return out


if __name__ == "__main__":
    import argparse,json
    from pathlib import Path
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("results",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--as-of",required=True)
    a=p.parse_args()
    result=build(json.loads(a.results.read_text(encoding="utf-8")),a.as_of)
    with a.output.open("x",encoding="utf-8") as f:
        json.dump(result,f,ensure_ascii=False,indent=2,allow_nan=False)
    print(json.dumps({k:len(v) for k,v in result["rows"].items()}))
