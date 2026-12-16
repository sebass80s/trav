"""Resolve a Swedish race day against local calendar links or numbered racecards."""
import argparse
import csv
import hashlib
import io
import json
import re
import tempfile
import unicodedata
from pathlib import Path

from engine import day, require
from parse_program import parse

CDN = "https://cdn.travsport.se/startlists/trot/sport/"
SPORTAPP = "https://sportapp.travsport.se/race/raceday/"
COLUMNS = ["date", "track", "url", "sha256"]


def key(date, track):
    require(isinstance(track, str) and track.strip(), "empty track")
    return day(date).isoformat(), " ".join(unicodedata.normalize("NFC", track).casefold().split())


def file_id(url):
    # A sportapp route is a candidate. Only the PDF can confirm the event.
    for prefix, pattern in (
        (CDN, r"([1-9][0-9]*)\.pdf(?:#page=[1-9][0-9]*)?"),
        (SPORTAPP, r"ts([1-9][0-9]*)/(?:results|startlist)/(?:all|[1-9][0-9]*)/?"),
    ):
        if isinstance(url, str) and url.startswith(prefix):
            match = re.fullmatch(pattern, url[len(prefix):])
            if match:
                return match[1]
    raise ValueError("unsupported race day link")


class Index:
    def __init__(self, rows):
        self.by_day = {}
        owners = {}
        for row in rows:
            require(None not in row and None not in row.values(), "malformed index row")
            k = key(row["date"], row["track"])
            pid = file_id(row["url"])
            sha = row.get("sha256") or ""
            require(not sha or re.fullmatch("[a-f0-9]{64}", sha), "invalid index checksum")
            require(owners.setdefault(pid, k) == k, "file ID assigned to different events")
            old = self.by_day.get(k)
            if old:
                require(old["file_id"] == pid, "ambiguous race day")
                require(not sha or not old["sha256"] or sha == old["sha256"], "conflicting hashes")
                sha = sha or old["sha256"]
            self.by_day[k] = dict(file_id=pid, url=CDN + pid + ".pdf", sha256=sha)
        require(self.by_day, "empty index")

    def lookup(self, date, track):
        k = key(date, track)
        require(k in self.by_day, "race day absent")
        return self.by_day[k].copy()


def read_index(path, sha=None):
    raw = read_checked(path, sha) if sha is not None else path.read_bytes()
    with io.StringIO(raw.decode("utf-8-sig"), newline="") as stream:
        rows = csv.DictReader(stream)
        require(rows.fieldnames in (COLUMNS, COLUMNS[:3]), "invalid index columns")
        return Index(rows)


def read_checked(path, sha, limit=10_000_000):
    require(path.is_file() and path.stat().st_size <= limit, "file absent or oversized")
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    require(len(data) <= limit and hashlib.sha256(data).hexdigest() == sha, "checksum mismatch")
    return data


def checked_card(path, sha):
    require(sha and path.suffix.lower() == ".pdf", "need PDF and SHA256")
    raw = read_checked(path, sha)
    require(raw.startswith(b"%PDF-"), "invalid PDF")
    card = parse(path)
    require(card["pdf_sha256"] == sha and card["races"], "PDF changed or empty")
    first = card["races"][0]
    require(all((r["date"], r["track"]) == (first["date"], first["track"])
                for r in card["races"]), "mixed race days")
    return card


def scan(directory, output):
    """Build the mapping from the actual headers, without a manually keyed calendar."""
    rows = []
    errors = []
    with tempfile.TemporaryDirectory() as tmp:
        for path in sorted(directory.glob("*.pdf")):
            try:
                url = CDN + path.name
                file_id(url)
                require(path.is_file() and path.stat().st_size <= 10_000_000, "invalid size")
                data = path.read_bytes()
                sha = hashlib.sha256(data).hexdigest()
                copy = Path(tmp) / path.name
                copy.write_bytes(data)
                first = checked_card(copy, sha)["races"][0]
                rows.append(dict(date=first["date"], track=first["track"], url=url, sha256=sha))
            except Exception as exc:
                errors.append(dict(file=path.name, error=type(exc).__name__))
    if rows:
        Index(rows)  # Reject ambiguous mappings before publishing the local index.
        with output.open("x", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=COLUMNS)
            writer.writeheader()
            writer.writerows(rows)
    return dict(indexed=len(rows), errors=errors)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="command", required=True)
    build = commands.add_parser("scan")
    build.add_argument("directory", type=Path)
    build.add_argument("output", type=Path)
    lookup = commands.add_parser("lookup")
    lookup.add_argument("index", type=Path)
    lookup.add_argument("date")
    lookup.add_argument("track")
    args = cli.parse_args()
    if args.command == "scan":
        report = scan(args.directory, args.output)
        print(json.dumps(report))
        raise SystemExit(1 if report["errors"] or not report["indexed"] else 0)
    print(json.dumps(read_index(args.index).lookup(args.date, args.track)))
