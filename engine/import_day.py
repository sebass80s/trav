"""Resolve one day, verify its PDF, build a pinned manifest and run the offline engine."""
import argparse
import json
import os
import tempfile
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

from engine import day, require
from historical_pipeline import error_code, private_path, run
from historical_sources import decode, digest, encode, instant
from program_discovery import CATALOG
from program_index import checked_card, key, read_index, read_checked

LIMIT = 10_000_000


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def fetch(url):
    # URL is reconstructed from a validated ID by Index, never supplied by the CLI.
    request = urllib.request.Request(url, headers={"Accept": "application/pdf",
                                                 "User-Agent": "trav-research-inventory/0.1"})
    with urllib.request.build_opener(NoRedirect).open(request, timeout=20) as response:
        require(response.status == 200 and response.headers.get_content_type() == "application/pdf",
                "expected HTTP 200 PDF")
        raw = response.read(LIMIT+1)
    require(len(raw) <= LIMIT and raw.startswith(b"%PDF-"), "invalid or oversized PDF")
    return raw


def pin(path, raw):
    """Keep immutable inputs. An interruption cannot leave a partial target."""
    if path.exists():
        require(path.read_bytes() == raw, "changed input: choose another import directory")
        return
    with tempfile.NamedTemporaryFile(dir=path.parent) as tmp:
        tmp.write(raw)
        tmp.flush()
        os.fsync(tmp.fileno())
        os.link(tmp.name, path)


def ingest_day(date, track, directory, permission, *, index=CATALOG, download=False,
               retrieved_at=None, as_of=None, races=None, xlsx=None, atg=None, results_at=None):
    require(permission.strip(), "missing permission_reference")
    require(not (xlsx and atg), "choose one result source")
    require(bool(xlsx or atg) == bool(results_at), "supply result file and retrieval time together")
    if results_at:
        instant(results_at)
    cutoff = as_of or (day(date) - timedelta(days=1)).isoformat()
    require(day(cutoff) < day(date), "cutoff must precede event")
    root = Path(directory).resolve()
    db = private_path(root / "import.sqlite")
    catalog = Path(index).resolve()
    # Resume against the exact catalog copied into this job, even after new discoveries.
    if (root / "index.csv").is_file() and (root / "manifest.json").is_file():
        catalog = root / "index.csv"
        read_checked(catalog, decode((root / "manifest.json").read_bytes())["index"]["sha256"])
    sha = digest(catalog.read_bytes())
    link = read_index(catalog, sha).lookup(date, track)
    pid = link["file_id"]
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    pdf = root / (pid + ".pdf")
    receipt = root / (pid + ".retrieval.json")
    saved = decode(receipt.read_bytes()) if receipt.exists() else None
    if pdf.exists():
        require(pdf.stat().st_size <= LIMIT, "oversized PDF")
        raw = pdf.read_bytes()
    else:
        require(download and not retrieved_at, "missing local PDF or conflicting retrieval time")
        raw = fetch(link["url"])
        if not saved:
            retrieved_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    actual = digest(raw)
    require(not link["sha256"] or link["sha256"] == actual, "index hash mismatch")
    if saved:
        require(saved["sha256"] == actual, "checksum mismatch")
        retrieved_at = retrieved_at or saved["retrieved_at"]
    instant(retrieved_at)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / pdf.name
        path.write_bytes(raw)
        card = checked_card(path, actual)
    first = card["races"][0]
    require(key(date, track) == key(first["date"], first["track"]), "wrong PDF event")
    selected = [r["number"] for r in card["races"] if r["discipline"] == "sulky"]
    if races is not None:
        require(races and len(set(races)) == len(races) and set(races) <= set(selected),
                "unknown, duplicate or non-sulky race")
        selected = sorted(races)
    require(selected, "no ordinary sulky race")
    program = dict(file=pdf.name, sha256=actual, retrieved_at=retrieved_at,
                   permission_reference=permission, source=link["url"])
    pin(receipt, encode(program))
    pin(pdf, raw)
    pin(root / "index.csv", read_checked(catalog, sha))
    event = dict(id="ts"+pid, track=first["track"], date=date, races=selected,
                 as_of=cutoff, program=program)
    if xlsx or atg:
        source = Path(xlsx or atg).resolve()
        require(source.is_file() and source.stat().st_size <= 5_000_000, "bad result file")
        event["xlsx" if xlsx else "atg"] = dict(
            file=str(source), sha256=digest(source.read_bytes()), retrieved_at=results_at,
            permission_reference=permission, source="Svensk Travsport XLSX" if xlsx else "ATG racinginfo")
    manifest = root / "manifest.json"
    pin(manifest, encode(dict(index=dict(file="index.csv", sha256=sha), events=[event])))
    report = run(manifest, db)
    return dict(report, file_id=pid, pdf_sha256=actual, races=selected)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("date")
    cli.add_argument("track")
    cli.add_argument("directory", type=Path)
    cli.add_argument("--permission", required=True, help="reference for authorized source use")
    cli.add_argument("--index", type=Path, default=CATALOG)
    cli.add_argument("--download", action="store_true", help="one authorized CDN request if missing")
    cli.add_argument("--retrieved-at", help="actual timestamp for an existing local PDF")
    cli.add_argument("--as-of")
    group = cli.add_mutually_exclusive_group(required=True)
    group.add_argument("--races", type=int, nargs="+")
    group.add_argument("--all-sulky", action="store_true")
    result = cli.add_mutually_exclusive_group()
    result.add_argument("--xlsx", type=Path)
    result.add_argument("--atg", type=Path)
    cli.add_argument("--results-at")
    options = vars(cli.parse_args())
    options.pop("all_sulky")
    try:
        summary = ingest_day(**options)
    except Exception as exc:
        detail = f"HTTP {exc.code}" if isinstance(exc, urllib.error.HTTPError) else error_code(exc)
        cli.exit(2, f"Day import stopped ({detail})\n")
    print(json.dumps(summary, sort_keys=True))
    raise SystemExit(1 if summary["failed_events"] else 0)
