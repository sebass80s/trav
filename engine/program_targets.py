"""Turn partial form lines into a deduplicated queue of race days to look up."""
import argparse
import csv
import json
import sqlite3
from collections import defaultdict
from contextlib import closing
from pathlib import Path

from engine import day, require
from historical_pipeline import cached
from program_adapter import DOMESTIC
from program_discovery import CATALOG
from program_index import key, read_index

TRACKS = {
    "Hd": "Halmstad", "Å": "Åby", "J": "Jägersro", "Ax": "Axevalla",
    "Kr": "Kalmar", "S": "Solvalla", "F": "Färjestad", "Mp": "Mantorp",
    "E": "Eskilstuna", "Vg": "Vaggeryd", "Ro": "Romme", "Ö": "Örebro",
    "Ti": "Tingsryd", "Bs": "Bollnäs", "År": "Årjäng", "G": "Gävle",
    "Åm": "Åmål", "Vi": "Visby", "L": "Lindesberg", "B": "Bergsåker", "Rä": "Rättvik",
}


def programs(paths):
    for path in paths:
        with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            require(db.execute("SELECT state FROM batch").fetchall() == [("complete",)],
                    "incomplete import")
            for (ident,) in db.execute("SELECT id FROM programs"):
                program = cached(db, "programs", ident)
                require(program["event_id"] == ident, "wrong event")
                yield program


def targets(cards, index):
    refs = defaultdict(set)
    sources = {}
    seen = set()
    for program in cards:
        pid = program["link"]["file_id"]
        sha = program["source"]["sha256"]
        require(sources.setdefault(pid, sha) == sha, "conflicting program versions")
        for race in program["model_input"]["races"]:
            for horse in race["entrants"]:
                for row in horse["history"]:
                    code, when, number = row["race_id"].split(":")
                    require(when == row["date"], "history date mismatch")
                    if (code not in DOMESTIC or code not in TRACKS or row["discipline"] != "sulky"
                            or not number.isdigit() or int(number) < 1
                            or not 1 <= (day(race["date"]) - day(when)).days <= 90):
                        continue
                    ident = (when, TRACKS[code], int(number))
                    refs[ident].add(pid)
                    seen.add((sha, race["id"], horse["number"], ident))
    groups = defaultdict(list)
    for when, track, n in sorted(refs):
        groups[when, track].append(n)
    rows = []
    for (when, track), numbers in groups.items():
        ids = sorted(set.union(*(refs[when, track, n] for n in numbers)))
        match = index.by_day.get(key(when, track))
        rows.append(dict(date=when, track=track, requested_races=" ".join(map(str, numbers)),
                         source_programs=" ".join(ids), candidate_id=match["file_id"] if match else ""))
    return rows, dict(days=len(groups), referenced_races=len(refs), form_lines=len(seen),
                      multiple_source_races=sum(len(ids)>1 for ids in refs.values()),
                      days_with_candidate=sum(bool(r["candidate_id"]) for r in rows))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("databases", nargs="+", type=Path)
    cli.add_argument("--index", type=Path, default=CATALOG)
    cli.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    rows, summary = targets(programs(args.databases), read_index(args.index))
    if not rows:
        cli.error("no eligible references")
    with args.out.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps(summary))
