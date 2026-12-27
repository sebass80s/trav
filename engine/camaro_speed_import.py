"""Build private Camaro Speed input from authorized whole-day result XLSX + matching PDF.
No network. Identity and condition metadata are explicit declarations, not inferred.
"""
import argparse
import hashlib
import json
import tempfile
from pathlib import Path
from camaro_speed import require, day, string, normalize_observations
from parse_program import parse as parse_program
from result_xlsx import parse as parse_xlsx, audit_against_program

def checked(root,spec):
    for k in ("source","permission_reference"):string(spec[k])
    path=root/spec["file"]
    raw=path.read_bytes()
    require(len(raw)<=10_000_000 and hashlib.sha256(raw).hexdigest()==spec["sha256"],"source checksum or size mismatch")
    return raw

def build_day(program,results,spec):
    numbers=spec["races"]
    require(numbers and len(set(numbers))==len(numbers),"invalid selected races")
    require(spec["date"]==results["date"] and spec["track"]==results["track"],"event mismatch")
    available=day(spec["available_on"])
    require(available>=day(spec["date"]),"invalid availability")
    for k in ("availability_source","identity_source"):string(spec[k])
    require(audit_against_program(results,program,numbers)["all_labels_match"],"field mismatch")
    cards={r["number"]:r for r in program["races"]}
    identities=spec["identities"]
    rows=[]
    for r in results["races"]:
        n=r["number"]
        if n not in numbers:continue
        p=cards[n]
        cond=spec["conditions"].get(str(n),{"code":"unknown","source":"not documented"})
        for e in r["entries"]:
            if e["scratched"]:continue
            i=identities.get(str(n)+":"+str(e["number"]))
            require(i is not None and i["verified"] is True,"missing verified horse identity")
            require(i["label"]==e["horse_label"],"identity label mismatch")
            rows.append(dict(horse_id=string(i["id"]),race_id=f'{spec["date"]}:{spec["track"]}:{n}',
                date=spec["date"],available_on=spec["available_on"],identity_verified=True,
                source=spec["results"]["sha256"]+" / "+spec["program"]["sha256"]+" / "+spec["identity_source"],
                availability_source=spec["availability_source"],condition_source=string(cond["source"]),
                track=spec["track"],distance=e["distance"],method=p["method"],condition=string(cond["code"]),
                discipline=p["discipline"],scratched=False,disqualified=e["place"]=="d",
                gallop=e["gallop"],km_seconds=e["km_seconds"]))
    return rows

def build(manifest,output):
    output=output.resolve()
    require(output.suffix==".json" and not any((d/".git").exists() for d in output.parents),"output must be private outside git")
    root=manifest.resolve().parent
    with manifest.open(encoding="utf-8") as f: spec=json.load(f)
    require(spec["kind"]=="camaro-speed-import-v1","wrong manifest kind")
    rows=[]
    for event in spec["events"]:
        with tempfile.TemporaryDirectory() as tmp:
            pdf=Path(tmp)/"source.pdf";xlsx=Path(tmp)/"source.xlsx"
            pdf.write_bytes(checked(root,event["program"]));xlsx.write_bytes(checked(root,event["results"]))
            rows.extend(build_day(parse_program(pdf),parse_xlsx(xlsx,event["track"],event["date"]),event))
    doc=dict(kind="camaro-speed-v1",cutoff=spec["cutoff"],targets=spec["targets"],observations=rows)
    eligible,excluded=normalize_observations(rows,day(spec["cutoff"]))
    with output.open("x",encoding="utf-8") as f:json.dump(doc,f,indent=2,ensure_ascii=False,allow_nan=False)
    return dict(observations=len(rows),eligible=len(eligible),excluded=excluded,production_enabled=False)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("manifest",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args();print(json.dumps(build(a.manifest,a.output),sort_keys=True))
