"""Private importer for Svensk Travsport's official Excel result exports.
No network access, no market columns, no verified horse IDs inferred from names.
Requires openpyxl. Run on files exported with permission.
"""
import argparse, collections, datetime as dt, hashlib, json, re, unicodedata
from pathlib import Path
import openpyxl

MONTHS="januari februari mars april maj juni juli augusti september oktober november december".split()
WEEKDAYS="måndag tisdag onsdag torsdag fredag lördag söndag".split()
def norm(s):return unicodedata.normalize("NFC",str(s or "")).strip()
def date_track(path):
    name=norm(path.stem)
    m=re.fullmatch(r"Resultlista\s*-\s*(.+?)\s+("+"|".join(WEEKDAYS)+r")\s+(\d{1,2})\s+("+"|".join(MONTHS)+r")\s+(\d{4})",name,re.I)
    if not m:raise ValueError(f"Unrecognized export filename: {path.name}")
    track,weekday,day,month,year=m.groups()
    d=dt.date(int(year),MONTHS.index(month.lower())+1,int(day))
    if WEEKDAYS[d.weekday()]!=weekday.lower():raise ValueError("Weekday/date mismatch")
    return d.isoformat(),track.upper()
def parse_time(value):
    t=norm(value).lower().replace(" ","")
    numeric=re.fullmatch(r"(\d{1,2}),(\d)(a?)(g?)",t)
    if numeric:
        sec=60+float(numeric[1]+"."+numeric[2])
        return sec,"auto" if numeric[3] else "volt",bool(numeric[4])
    code=re.fullmatch(r"(?:\d{1,2}|kubu|kub|dist|u|avs)(a?)(g?)",t)
    if code:
        # Without a numeric time, no missing g is assumed to denote clean running.
        return None,"auto" if code[1] else None,True if code[2] else None
    return None,None,None
def parse_result(path, skip_races=()):
    day,track=date_track(path)
    sha=hashlib.sha256(path.read_bytes()).hexdigest()
    workbook=openpyxl.load_workbook(path,read_only=True,data_only=True)
    records=[];seen=set();race=None;start=None;excluded=collections.Counter();cancelled_markers=set()
    try:
        if len(workbook.worksheets)!=1:raise ValueError("Unexpected sheet count")
        it=iter(workbook.active.values)
        header=[norm(x) for x in next(it)]
        required=["Plac.","Häst","Kusk/Ryttare","Tränare","Spår/Dist.","Tid","Skor","Vagn"]
        if not all(header.count(x)==1 for x in required):raise ValueError("Unrecognized column layout")
        cols={k:header.index(k) for k in required}
        for row in it:
            if not any(norm(x) for x in row):continue
            label=norm(row[0]);horse=norm(row[cols["Häst"]])
            if label:
                match=re.fullmatch(r"Lopp (\d+)\.\s*Starttid (\d\d:\d\d:\d\d)",label)
                if match:
                    race=int(match[1]);start=match[2];dt.time.fromisoformat(start)
                elif re.search(r"kvallopp|premielopp",label,re.I):
                    race=None;excluded["qualifier_sections"]+=1
                else:raise ValueError(f"Unknown section label: {label}")
                continue
            if race is None:excluded["qualifier_rows"]+=1;continue
            if race in skip_races:excluded["quarantined_rows"]+=1;continue
            if "loppet inställt" in horse.lower():cancelled_markers.add(race)
            hm=re.fullmatch(r"(\d+)\s+(.+)",horse)
            if not hm:raise ValueError(f"Unexpected horse row: {horse}")
            number=int(hm[1]);name=hm[2]
            key=(day,track,race,number)
            if key in seen:raise ValueError("Duplicate entrant key")
            seen.add(key)
            place=norm(row[cols["Plac."]]).lower();sd=norm(row[cols["Spår/Dist."]]);timing=norm(row[cols["Tid"]])
            driver=norm(row[cols["Kusk/Ryttare"]]);trainer=norm(row[cols["Tränare"]])
            scratched=not place and not sd and not timing and not driver
            if not scratched and not re.fullmatch(r"\d+|d",place):raise ValueError(f"Unknown finishing position: {place}")
            sdmatch=re.fullmatch(r"(\d+)/(\d+)",sd)
            if not scratched and not sdmatch:raise ValueError(f"Unknown start distance: {sd}")
            sec,method,gallop=parse_time(timing)
            rec=dict(date=day,track=track,race=race,actual_start_local=start,number=number,horse_name_raw=name,
                     horse_id=None,discipline=None,breed=None,scratched=scratched,
                     place=int(place) if place.isdigit() else place or None,
                     spot=int(sdmatch[1]) if sdmatch else None,distance_m=int(sdmatch[2]) if sdmatch else None,
                     driver=driver or None,trainer=trainer or None,km_time_raw=timing or None,
                     km_seconds=sec,gallop=gallop,method_inferred=method,shoes=norm(row[cols["Skor"]]) or None,
                     sulky=norm(row[cols["Vagn"]]) or None,source_sha256=sha)
            records.append(rec)
    finally:workbook.close()
    # Race method inferred only if available row-level evidence agrees. No verified discipline or breed.
    grouped=collections.defaultdict(list)
    for r in records:grouped[r["race"]].append(r)
    cancelled=set()
    for race_no,rr in grouped.items():
        starters=[r for r in rr if not r["scratched"]]
        if not starters and race_no in cancelled_markers:
            cancelled.add(race_no);excluded["cancelled_races"]+=1;excluded["cancelled_rows"]+=len(rr);continue
        methods={r["method_inferred"] for r in starters if r["method_inferred"] is not None}
        inferred=next(iter(methods)) if len(methods)==1 else None
        for r in rr:r["race_method_inferred"]=inferred
        if not any(r["place"]==1 for r in starters):raise ValueError("Race without winner; verify completeness")
    excluded["quarantined_races"]+=len(skip_races)
    return [r for r in records if r["race"] not in cancelled],excluded
def ingest(paths):
    data={};excluded=collections.Counter()
    for path in paths:
        records,counts=parse_result(path);excluded.update(counts)
        for r in records:
            k=(r["date"],r["track"],r["race"],r["number"])
            if k in data:
                if {a:b for a,b in data[k].items() if a!="source_sha256"}!={a:b for a,b in r.items() if a!="source_sha256"}:
                    raise ValueError(f"Conflicting duplicate result: {k}")
            else:data[k]=r
    return list(data.values()),excluded
def summary(rows,excluded):
    a=[r for r in rows if not r["scratched"]]
    return dict(days=len({(r["date"],r["track"]) for r in rows}),races=len({(r["date"],r["track"],r["race"]) for r in rows}),
                rows=len(rows),active=len(a),scratched=len(rows)-len(a),numeric_times=sum(r["km_seconds"] is not None for r in a),
                gallop_known=sum(r["gallop"] is not None for r in a),gallops=sum(r["gallop"] is True for r in a),
                race_method_known=sum(r["race_method_inferred"] is not None for r in a),excluded=dict(excluded))
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("files",type=Path,nargs="+");p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();rows,excluded=ingest(a.files)
    with a.out.open("x",encoding="utf-8") as f:
        for r in rows:f.write(json.dumps(r,ensure_ascii=False)+"\n")
    print(json.dumps(summary(rows,excluded),indent=2))
if __name__=="__main__":main()
