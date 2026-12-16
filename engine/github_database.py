"""Store and restore completed SQLite batches in private GitHub Releases."""
import argparse
import hashlib
import json
import os
import re
import sqlite3
import subprocess
import tempfile
from contextlib import closing
from pathlib import Path

from historical_pipeline import SCHEMA, cached, private_path

REPO = "sebass80s/trav"
REPO_ID = 1489695887
BRANCH = "codex/historical-data-pipeline"
ASSET = "trav.sqlite"
TAG = "trav-db-"


def gh(*args):
    return subprocess.run(["gh", *args], check=True, capture_output=True,
                          timeout=300, text=True).stdout


def check_private():
    info = json.loads(gh("api", "--hostname", "github.com", "repos/" + REPO))
    if not (info.get("id") == REPO_ID and info.get("full_name") == REPO
            and info.get("visibility") == "private" and info.get("private") is True):
        raise PermissionError("Expected private repository sebass80s/trav")


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def schema(db):
    return db.execute("SELECT type, name, sql FROM sqlite_master ORDER BY type, name").fetchall()


def validate(path):
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db, \
            closing(sqlite3.connect(":memory:")) as expected:
        db.execute("PRAGMA trusted_schema=OFF")
        expected.executescript(SCHEMA)
        if schema(db) != schema(expected):
            raise ValueError("Unexpected database schema")
        if (db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]
                or db.execute("PRAGMA foreign_key_check").fetchone()):
            raise ValueError("Database integrity check failed")
        if (db.execute("SELECT state FROM batch").fetchall() != [("complete",)]
                or db.execute("SELECT 1 FROM failures").fetchone()
                or not db.execute("SELECT 1 FROM programs").fetchone()):
            raise ValueError("Need a completed nonempty import")
        for table in ("programs", "results"):
            for (ident,) in db.execute(f"SELECT id FROM {table}"):
                payload = cached(db, table, ident)
                if payload["event_id"] != ident:
                    raise ValueError("Invalid event binding")
                if table == "results":
                    ids = sorted(r["source_race_id"] for r in payload["outcomes"]["races"])
                    saved = db.execute("SELECT source_race_id FROM races WHERE id=? ORDER BY 1", (ident,))
                    if not ids or ids != [row[0] for row in saved]:
                        raise ValueError("Inconsistent race index")


def download(tag, folder):
    if not re.fullmatch(TAG + r"[0-9a-f]{64}", tag):
        raise ValueError("Expected a complete trav-db-<sha256> tag")
    check_private()
    target = folder / ASSET
    gh("release", "download", tag, "--repo", "github.com/" + REPO,
       "--pattern", ASSET, "--output", str(target))
    if TAG + sha256(target) != tag:
        raise ValueError("Downloaded snapshot checksum mismatch")
    validate(target)
    return target


def save(database):
    check_private()
    source = private_path(database)
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        snapshot = folder / ASSET
        # The SQLite backup API includes committed WAL data. Compact away free pages.
        with closing(sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)) as src, \
                closing(sqlite3.connect(snapshot)) as dst:
            src.backup(dst)
            dst.execute("PRAGMA trusted_schema=OFF")
            dst.execute("PRAGMA journal_mode=DELETE")
            dst.execute("VACUUM")
        validate(snapshot)
        tag = TAG + sha256(snapshot)
        check_private()
        gh("release", "create", tag, str(snapshot), "--repo", "github.com/" + REPO,
           "--target", BRANCH, "--latest=false", "--prerelease", "--title", tag,
           "--notes", "Private SQLite snapshot. SHA-256 is encoded in the tag.")
        verify = folder / "verify"
        verify.mkdir()
        download(tag, verify)
        return tag


def restore(tag, database):
    target = private_path(database)
    if target.exists() or any(Path(str(target) + s).exists() for s in ("-wal", "-shm", "-journal")):
        raise FileExistsError("Choose an unused SQLite filename")
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        verified = download(tag, Path(tmp))
        verified.chmod(0o600)
        os.link(verified, target)  # Atomic, same filesystem, never replace an existing database.


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="action", required=True)
    commands.add_parser("check")
    commands.add_parser("save").add_argument("database")
    recover = commands.add_parser("restore")
    recover.add_argument("tag")
    recover.add_argument("database")
    args = cli.parse_args()
    try:
        if args.action == "check":
            check_private()
            print("Private repository confirmed")
        elif args.action == "save":
            print(save(args.database))
        else:
            restore(args.tag, args.database)
            print("Snapshot restored and verified")
    except PermissionError:
        cli.exit(1, "Blocked: private repository or file permissions not confirmed.\n")
    except Exception as exc:
        cli.exit(1, f"Database operation failed ({type(exc).__name__}). Check local files and Releases.\n")
