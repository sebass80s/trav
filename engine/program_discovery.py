"""Find startlist IDs in dated titles from a search export. Never guess adjacent IDs."""
import argparse
import csv
import json
import re
from datetime import date
from pathlib import Path

from engine import day, require
from parse_program import MONTHS
from program_index import CDN, COLUMNS, Index, file_id, key, read_index

DAYS = "måndag tisdag onsdag torsdag fredag lördag söndag".split()
CATALOG = Path(__file__).with_name("program_catalog.csv")


def query(iso, track):
    d = day(iso)
    key(iso, track)
    return (f'site:cdn.travsport.se inurl:startlists "{track} {DAYS[d.weekday()]} '
            f'den {d.day} {MONTHS[d.month-1]} {d.year}"')


def from_title(title, url):
    require(url.startswith(CDN), "expected official startlist")
    pid = file_id(url)
    match = re.fullmatch(r"(.+?) (\w+) den ([0-9]{1,2}) (\w+) ([0-9]{4})\.?",
                         " ".join(title.split()), flags=re.I)
    require(match is not None, "no dated title")
    track, weekday, number, month, year = match.groups()
    d = date(int(year), MONTHS.index(month.casefold()) + 1, int(number))
    require(DAYS[d.weekday()] == weekday.casefold(), "wrong weekday")
    return dict(date=d.isoformat(), track=track, url=CDN + pid + ".pdf", sha256="")


def build(hits, output, base=None):
    rows = []
    rejected = []
    if base:
        with base.open(encoding="utf-8-sig", newline="") as stream:
            rows.extend(csv.DictReader(stream))
    require(isinstance(hits, list), "expected title/url array")
    for i, hit in enumerate(hits, 1):
        try:
            rows.append(from_title(hit["title"], hit["url"]))
        except (ValueError, KeyError, TypeError, AttributeError):
            rejected.append(i)
    index = Index(rows)  # Reject competing IDs rather than choosing a search ranking.
    names = {key(r["date"], r["track"]): r["track"] for r in rows}
    with output.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        for k, name in sorted(names.items()):
            item = index.lookup(k[0], name)
            writer.writerow(dict(date=k[0], track=name, url=item["url"], sha256=item["sha256"]))
    return dict(days=len(names), duplicates=len(rows)-len(names), rejected_positions=rejected)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cmd = cli.add_subparsers(dest="action", required=True)
    find = cmd.add_parser("find")
    find.add_argument("date")
    find.add_argument("track")
    find.add_argument("--index", type=Path, default=CATALOG)
    ingest = cmd.add_parser("build")
    ingest.add_argument("hits", type=Path)
    ingest.add_argument("output", type=Path)
    ingest.add_argument("--base", type=Path)
    args = cli.parse_args()
    if args.action == "build":
        report = build(json.loads(args.hits.read_bytes()), args.output, args.base)
        print(json.dumps(report))
        raise SystemExit(1 if report["rejected_positions"] else 0)
    index = read_index(args.index)
    result = dict(query=query(args.date, args.track), status="missing")
    if key(args.date, args.track) in index.by_day:
        result.update(index.lookup(args.date, args.track), status="candidate")
    print(json.dumps(result, ensure_ascii=False))
    raise SystemExit(1 if result["status"] == "missing" else 0)
