"""Retrospective system replay from fixed, catalogued program files.
No outcomes or market inputs. Final scratches are an explicitly retrospective
field restriction, not necessarily known at the date-only score cutoff.
"""
import hashlib,json,tempfile,urllib.request
from pathlib import Path
from datetime import date,timedelta
from parse_program import parse
from program_adapter import export
from ingest import normalize
from engine import calculate
from spik_replay import compare
from premiere import construct

CASES=[
 ("2025-02-08","Solvalla","V75",5,"609666","9613fccc982fa4fc8d34668e2fc0384031d31ca47d7eabba552db07f36436979","0.50",{1:[12],5:[10,11]}),
 ("2025-10-11","Solvalla","V75",7,"610248","f356a52662d3ce5295de3e45b32b3c98866c591de807269604476bf57af87a37","0.50",{1:[10]}),
 ("2026-11-14","Eskilstuna","V85",5,"616788","00c782a53ffff00d34b84c4c9dc1926aaf83d19c21d6b95d7da8ec1236a43f50","0.50",{1:[7],8:[8,10]}),
 ("2026-12-19","Halmstad","V75",5,"616862","b63078465a6ac6804343001365aafe5c59bd904b669ba121942de59c28645103","0.60",{1:[1],2:[14],4:[15],7:[11]}),
 ("2026-11-21","Jägersro","V85",5,"616803","1733c235dff99bb6f45aac9748f573e648549ccf01d3e13bfa478f66ab411f49","0.50",{1:[12,11,3,1],4:[8,12],6:[10],8:[8]}),
 ("2026-11-28","Solvalla","V75",5,"616818","dab6016fde49b9b5249f277733dedaaa7e5da77bae34bb685173ac95ebdb1ffd","0.60",{4:[13,8],5:[3,2],6:[11,8],7:[12,3]}),
 ("2026-12-05","Åby","V75",5,"616835","3be927e970559c1f19f85ae04bb737445682d70b677cb1a443a38fc9ba83ebdd","0.60",{1:[10],3:[12],4:[6],5:[6,12],6:[9,7,10],7:[10]}),
 ("2026-12-12","Östersund","V75",5,"616849","849bd44c91da30a736362b0450bce7ec63943809e00c677606d14adacaf4cfa7","0.60",{1:[12,6,1],4:[1],5:[12],6:[3]}),
 ("2026-05-23","Gävle","V85",5,"616347",None,"0.50",{1:[4],3:[2],5:[4],7:[12]}),
 ("2026-06-06","Mantorp","V85",5,"616383",None,"0.50",{2:[11],4:[4],6:[13],7:[5,12]}),
 ("2026-06-27","Bergsåker","V85",5,"616433",None,"0.50",{1:[8,10],4:[12],7:[9]}),
 ("2026-11-07","Bergsåker","V85",5,"616775",None,"0.50",{2:[7],4:[7],6:[10],7:[5,8,9],8:[15]})
]

def run(case,root):
    day,track,pool,start,pid,expected,price,scratches=case
    numbers=list(range(start,start+(8 if pool=="V85" else 7)))
    cutoff="2026-12-16" if pid=="616862" else (date.fromisoformat(day)-timedelta(days=1)).isoformat()
    with urllib.request.urlopen("https://cdn.travsport.se/startlists/trot/sport/"+pid+".pdf",timeout=20) as res:
        raw=res.read(5_000_001)
    digest=hashlib.sha256(raw).hexdigest()
    if len(raw)>5_000_000 or (expected and digest!=expected):
        raise ValueError("PDF identity failed")
    pdf=root/(pid+".pdf");pdf.write_bytes(raw)
    card=parse(pdf)
    races=[r for r in card["races"] if r["number"] in numbers]
    if [r["number"] for r in races]!=numbers or any((r["date"],r["track"],r["discipline"])!=(day,track,"sulky") for r in races):
        raise ValueError("race mapping failed")
    out=root/pid
    export(pdf,out,cutoff,numbers)
    score=calculate(normalize(out/"manifest.json"))
    legs=[]
    for i,r in enumerate(races,1):
        rid=f"{track}:{day}:{r['number']}"
        rows=[s for s in score["rows"] if s["race_id"]==rid]
        if {s["horse_number"] for s in rows}!={h["number"] for h in r["entrants"]}:
            raise ValueError("field mismatch")
        if not set(scratches.get(i,[]))<={s["horse_number"] for s in rows}:
            raise ValueError("scratch not printed")
        legs.append(dict(leg=i,race_id=rid,entries=[dict(number=s["horse_number"],score=s["partial_score"],coverage=s["coverage_pct"]) for s in rows]))
    for mode in ("printed","final_scratch_conditioned"):
        selected=[dict(leg=l["leg"],race_id=l["race_id"],entries=[e for e in l["entries"] if mode=="printed" or e["number"] not in scratches.get(l["leg"],[])]) for l in legs]
        # These dates are analytical scenarios, not actual capture timestamps.
        doc=dict(kind="experimental_rank_input",pool=pool,budget_sek="200.00",participants=2,row_price_sek=price,
                 captured_at=cutoff+"T00:00:00+01:00",first_start_at=day+"T15:00:00+01:00",
                 field_source="retrospective printed field or final scratch restriction",price_source="historical standard row price",
                 model_version=score["version"],score_source="retrospective PDF reconstruction; not independently timestamped",
                 active_field_confirmed=False,hypothetical_field=True,legs=selected)
        result=compare(doc)
        def brief(x):
            return dict(rows=x["rows"],cost_ore=x["cost_ore"],selection=[l["numbers"] for l in x["selection"]],
                        forced_singles=x.get("forced_singles"),single_blockers=[l.get("single_blockers",[]) for l in x["selection"]])
        print("AB_REPLAY",json.dumps(dict(day=day,track=track,pool=pool,mode=mode,sha256=digest,prior_hash=bool(expected),
            mean_coverage=score["mean_coverage_pct"],a=brief(result["baseline"]),b=brief(result["experiment"]),c=brief(construct(doc,require_single=True))),sort_keys=True),flush=True)

if __name__=="__main__":
    with tempfile.TemporaryDirectory() as tmp:
        for case in CASES:
            try: run(case,Path(tmp))
            except Exception as exc:
                print("AB_SKIPPED",case[0],type(exc).__name__,str(exc)[:160],flush=True)
