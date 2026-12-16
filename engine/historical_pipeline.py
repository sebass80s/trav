"""Resumable offline import of privately held racecards and optional ATG results."""
import argparse
import json
import sqlite3
import sys
import tempfile
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

from engine import day, require
from historical_sources import (decode, digest, encode, prepare_program, prepare_results,
                                prepare_xlsx, timing)
from program_index import key, read_checked, read_index

VERSION = 2
TARGET = 500
SCHEMA = Path(__file__).with_name("historical_schema.sql").read_text(encoding="utf-8")


def plan(events):
    require(isinstance(events, list) and events, "empty batch")
    unique, seen, by_hash = {}, set(), {}
    for e in events:
        require(not ("atg" in e and "xlsx" in e), "choose one result source")
        ident = e["id"]
        require(isinstance(ident, str) and ident.strip(), "empty event ID")
        if ident in unique:
            require(encode(unique[ident]) == encode(e), "conflicting event ID")
            continue
        k = key(e["date"], e["track"])
        require(day(e["as_of"]) < day(e["date"]), "cutoff must precede event")
        races = e["races"]
        require(isinstance(races, list) and races, "missing race selection")
        for n in races:
            require(type(n) is int and n > 0 and (k, n) not in seen, "invalid or overlapping race")
            seen.add((k, n))
        sha = e["program"].get("sha256")
        if sha:
            require(by_hash.setdefault(sha, k) == k, "program reused for different events")
        unique[ident] = e
    return unique


def resolve(event, index):
    link = index.lookup(event["date"], event["track"])
    spec = event["program"].copy()
    if "directory" in spec:
        require("file" not in spec, "choose directory or file")
        spec["file"] = str(Path(spec["directory"]) / (link["file_id"] + ".pdf"))
    if not link["sha256"]:
        link["sha256"] = spec["sha256"]
    spec.setdefault("sha256", link["sha256"])
    return dict(event, program=spec), link


def initialize(db, fingerprint):
    db.execute("PRAGMA foreign_keys=ON")
    db.executescript(SCHEMA)
    with db:
        db.execute("INSERT OR IGNORE INTO batch VALUES (1, ?, 'running')", (fingerprint,))
        require(db.execute("SELECT fingerprint FROM batch").fetchone()[0] == fingerprint,
                "changed manifest, index, importer or key: use a new database")
        db.execute("UPDATE batch SET state='running'")


def cached(db, table, ident):
    row = db.execute(f"SELECT payload, sha256 FROM {table} WHERE id=?", (ident,)).fetchone()
    if row is None:
        return None
    require(digest(row[0]) == row[1], "corrupt checkpoint")
    return decode(row[0])


def error_code(exc):
    # Only fixed messages may cross the parser / private-data boundary.
    safe = {"choose one result source", "distance mismatch", "different field numbers",
            "checksum mismatch", "index hash mismatch", "wrong PDF event", "field mismatch",
            "conditions differ", "race day absent", "file ID mismatch", "corrupt checkpoint",
            "file absent or oversized", "invalid capture signature", "capture binding mismatch",
            "capture needs external trust key", "missing permission_reference", "cutoff must precede event",
            "conflicting event ID", "invalid or overlapping race", "program reused for different events",
            "choose a private .sqlite file outside git", "index checksum required",
            "changed manifest, index, importer or key: use a new database"}
    return str(exc) if str(exc) in safe else type(exc).__name__


def process(db, root, jobs, index, trust):
    report = dict(program_races=0, matched_result_races=0, attested_program_races=0,
                  attested_with_results=0, resumed_events=0, failed_events=0,
                  eligible_for_calibration=False, target=TARGET)
    for ident, event in jobs.items():
        stage = "lookup"
        try:
            event, link = resolve(event, index)
            with tempfile.TemporaryDirectory() as tmp:
                temp = Path(tmp)
                stage = "capture"
                evidence = timing(root, event, link, trust, temp)
                stage = "program"
                program = cached(db, "programs", ident)
                resumed = program is not None
                if resumed:
                    spec = event["program"]
                    read_checked(root / spec["file"], spec["sha256"])
                    require(program["event_id"] == ident and program["timing"] == evidence
                            and program["link"] == link,
                            "checkpoint evidence mismatch")
                else:
                    card, program = prepare_program(root, event, link, temp)
                    program["timing"] = evidence
                    program["event_id"] = ident

                result = None
                if "atg" in event or "xlsx" in event:
                    stage = "xlsx" if "xlsx" in event else "atg"
                    spec = event[stage]
                    raw = read_checked(root / spec["file"], spec["sha256"], 5_000_000)
                    if resumed:
                        result = cached(db, "results", ident)
                        require(result is not None and result["event_id"] == ident,
                                "missing or wrong outcome checkpoint")
                    else:
                        if stage == "xlsx":
                            result = prepare_xlsx(raw, event, card, temp)
                        else:
                            result = prepare_results(raw, event, card)
                        result["event_id"] = ident

            stage = "checkpoint"
            with db:
                if not resumed:
                    blob = encode(program)
                    db.execute("INSERT INTO programs VALUES (?,?,?,?)",
                               (ident, blob, digest(blob), datetime.now(timezone.utc).isoformat()))
                    if result:
                        blob = encode(result)
                        db.execute("INSERT INTO results VALUES (?,?,?)", (ident, blob, digest(blob)))
                        db.executemany("INSERT INTO races VALUES (?,?)",
                                       [(r["source_race_id"], ident) for r in result["outcomes"]["races"]])
                db.execute("DELETE FROM failures WHERE id=?", (ident,))
            n = len(event["races"])
            report["program_races"] += n
            report["resumed_events"] += int(resumed)
            if result:
                report["matched_result_races"] += n
            if evidence["status"] == "attested_by_cutoff":
                report["attested_program_races"] += n
                if result:
                    report["attested_with_results"] += n
        except sqlite3.OperationalError:
            # A disk or locking error may make a second write impossible.
            # Keep the transaction rolled back and resume from the last commit.
            raise
        except Exception as exc:
            # Parser exception strings can contain names and other source text.
            # Interrupts propagate. A failed transaction cannot publish half an event.
            with db:
                db.execute("INSERT OR REPLACE INTO failures VALUES (?,?,?)",
                           (ident, stage, error_code(exc)))
            report["failed_events"] += 1
    report["remaining"] = max(0, TARGET - report["attested_with_results"])
    report["state"] = "incomplete" if report["failed_events"] else "complete"
    with db:
        db.execute("UPDATE batch SET state=?", (report["state"],))
    return report


def private_path(database):
    database = Path(database).resolve()
    require(database.suffix == ".sqlite" and not any((p / ".git").exists()
            for p in database.parents), "choose a private .sqlite file outside git")
    return database


def run(manifest, database, authority=None):
    manifest = Path(manifest).resolve()
    root = manifest.parent
    database = private_path(database)
    data = decode(manifest.read_bytes())
    jobs = plan(data["events"])
    spec = data["index"]
    require(isinstance(spec["sha256"], str), "index checksum required")
    index = read_index(root / spec["file"], spec["sha256"])
    trust = Path(authority).read_bytes() if authority else None
    fingerprint = digest(encode([VERSION, data, digest(trust) if trust else None]))
    if not database.exists():
        database.touch(mode=0o600, exist_ok=False)
    with closing(sqlite3.connect(database)) as db:
        # Keep one writer for the full import, including commits between events.
        db.execute("PRAGMA locking_mode=EXCLUSIVE")
        initialize(db, fingerprint)
        report = process(db, root, jobs, index, trust)
    report["duplicates"] = len(data["events"]) - len(jobs)
    return report


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("manifest")
    cli.add_argument("database")
    cli.add_argument("--authority", help="independently trusted capture service public key")
    args = cli.parse_args()
    try:
        summary = run(args.manifest, args.database, args.authority)
    except Exception as exc:
        print("Batch rejected:", error_code(exc), file=sys.stderr)
        sys.exit(2)
    print(json.dumps(summary, sort_keys=True))
    sys.exit(1 if summary["failed_events"] else 0)
