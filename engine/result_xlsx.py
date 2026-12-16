"""Read the observed Svensk Travsport whole-day XLSX export layout.

Offline; names are labels, not registry IDs. No implied market data or
complete national coverage. Preserve excluded sections and source checksum.
"""
import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path
from datetime import date
from xml.etree import ElementTree as ET

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
HEADER = ["","Plac.","Häst","Kusk/Ryttare","Tränare","Spår/Dist.","Tid","Skor","Vagn","Odds","Plats"]


def read_rows(path):
    # The observed workbook has one visible sheet and shared strings.
    # Reject unexpected structures instead of silently shifting columns.
    with zipfile.ZipFile(path) as z:
        if sum(i.file_size for i in z.infolist()) > 20_000_000:
            raise ValueError("workbook too large")
        book = ET.fromstring(z.read("xl/workbook.xml"))
        sheets = book.find(NS+"sheets")
        if len(sheets) != 1 or sheets[0].get("name") != "Sheet1":
            raise ValueError("unknown workbook layout")
        ss = ET.fromstring(z.read("xl/sharedStrings.xml"))
        strings = ["".join(t.text or "" for t in s.iter(NS+"t")) for s in ss]
        sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        out = []
        for i,row in enumerate(sheet.find(NS+"sheetData"),1):
            if row.get("r") != str(i):
                raise ValueError("nonconsecutive worksheet rows")
            values = [None]*11
            seen = set()
            for c in row:
                if c.tag != NS+"c":
                    raise ValueError("unexpected row element")
                m = re.fullmatch(r"([A-K])(\d+)",c.get("r",""))
                if not m or int(m[2]) != i or m[1] in seen or c.find(NS+"f") is not None:
                    raise ValueError("unexpected cell")
                seen.add(m[1])
                v = c.find(NS+"v")
                if v is None:
                    continue
                if c.get("t") != "s":
                    raise ValueError("unexpected non-string cell")
                values[ord(m[1])-65] = strings[int(v.text)]
            out.append(values)
    return out


def parse_rows(rows, track, event_date):
    if not track.strip() or date.fromisoformat(event_date).isoformat()!=event_date:
        raise ValueError("explicit track and ISO date required")
    if not rows or rows[0] != HEADER:
        raise ValueError("unknown result header")
    races, excluded = [], []
    current = None
    ids = set()
    for i, row in enumerate(rows[1:],2):
        if len(row) != 11:
            raise ValueError("unexpected column count")
        a, place, horse, driver, trainer, slot, timing, shoes, sulky, odds, place_odds = row
        if a not in ("", None):
            m = re.fullmatch(r"Lopp (\d+)\.\s+Starttid (\d{2}:\d{2}:\d{2})",a or "")
            if m:
                n = int(m[1])
                if n in ids: raise ValueError("duplicate race")
                ids.add(n)
                current = dict(number=n,start_time=m[2],entries=[])
                races.append(current)
            elif re.fullmatch(r"(?:Monté )?Kvallopp\.\s+Starttid \d{2}:\d{2}:\d{2}",(a or "").strip()):
                current = None
                excluded.append(dict(label=a.strip(),rows=0))
            else:
                raise ValueError("unknown race section")
            continue
        if current is None:
            if not excluded or place not in ("gdk","ejg"):
                raise ValueError("unexpected row outside numbered race")
            excluded[-1]["rows"] += 1
            continue
        m = re.fullmatch(r"(\d+)\s+(.+)",horse or "")
        if not m: raise ValueError("missing entrant number")
        n,name = int(m[1]),m[2].strip()
        if any(e["number"]==n for e in current["entries"]):
            raise ValueError("duplicate entrant number")
        scratch = not any((slot, timing, place, driver, trainer, shoes, sulky, odds, place_odds))
        if scratch:
            e=dict(number=n,horse_label=name,scratched=True,source_row=i)
        else:
            s=re.fullmatch(r"(\d+)/(\d+)",slot or "")
            if not s or not driver or not trainer or not timing or not re.fullmatch(r"\d+|d",place or ""):
                raise ValueError("ambiguous actual starter")
            if int(s[1])<1 or int(s[2])<1:
                raise ValueError("invalid slot")
            t=re.fullmatch(r"(\d{1,2}),(\d)(a?)(g?)",timing)
            e=dict(number=n,horse_label=name,scratched=False,source_row=i,
                   place=int(place) if place.isdigit() else place,winner=place=="1",
                   actual_spot=int(s[1]),distance=int(s[2]),driver_label=driver,
                   trainer_label=trainer,raw_time=timing,
                   km_seconds=60+float(t[1]+"."+t[2]) if t else None,
                   gallop=bool(t[4]) if t else True if timing.endswith("g") else None,
                   shoes=shoes,sulky=sulky,odds_raw=odds or None,place_odds_raw=place_odds or None)
        current["entries"].append(e)
    if not races: raise ValueError("no races")
    for r in races:
        active=[e for e in r["entries"] if not e["scratched"]]
        if len(active)<2 or sum(e["winner"] for e in active)!=1:
            raise ValueError("missing winner or dead heat")
        r["actual_starters"]=len(active)
    return dict(track=track,date=event_date,races=races,excluded_sections=excluded,
                registry_ids_verified=False,national_coverage_verified=False)


def parse(path,track,event_date):
    doc=parse_rows(read_rows(path),track,event_date)
    doc["xlsx_sha256"]=hashlib.sha256(Path(path).read_bytes()).hexdigest()
    return doc


def audit_against_program(results, program, selected):
    """Match event and full number sets, then compare horse labels conservatively."""
    def norm(s):
        return " ".join(s.casefold().split())
    selected=list(selected)
    if not selected or len(set(selected))!=len(selected):
        raise ValueError("invalid selection")
    pr={r["number"]:r for r in program["races"]}
    rr={r["number"]:r for r in results["races"]}
    summary=[]
    for n in selected:
        p,r=pr[n],rr[n]
        if (norm(p["track"])!=norm(results["track"]) or p["date"]!=results["date"]
                or p["discipline"]!="sulky"):
            raise ValueError("event or discipline mismatch")
        horses={h["number"]:h for h in p["entrants"]}
        if set(horses)!={h["number"] for h in r["entries"]}:
            raise ValueError("different field numbers")
        mismatches=0
        changes=0
        for e in r["entries"]:
            h=horses[e["number"]]
            label=norm(e["horse_label"])
            expected=norm(h["name"]).removesuffix("*").rstrip()
            if label!=expected and not (e["scratched"] and label.startswith(expected+" (")):
                mismatches+=1
            if not e["scratched"]:
                if e["distance"]!=h["distance"]:
                    raise ValueError("distance mismatch")
                changes+=e["actual_spot"]!=h["spot"]
        summary.append(dict(race=n,printed=len(horses),actual=r["actual_starters"],
                            scratches=len(horses)-r["actual_starters"],
                            horse_label_mismatches=mismatches,slot_changes=changes))
    return dict(races=summary,identity_verified=False,
                all_number_sets_match=True,all_labels_match=not any(r["horse_label_mismatches"] for r in summary))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("xlsx",type=Path);p.add_argument("output",type=Path)
    p.add_argument("--track",required=True);p.add_argument("--date",required=True)
    a=p.parse_args()
    d=parse(a.xlsx,a.track,a.date)
    with a.output.open("x",encoding="utf-8") as f:json.dump(d,f,ensure_ascii=False,indent=2)
    print(json.dumps(dict(races=len(d["races"]),starters=sum(r["actual_starters"] for r in d["races"]),
                          excluded_sections=d["excluded_sections"],registry_ids_verified=False)))
