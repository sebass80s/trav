"""Audit a batch of authorized local racecard PDFs; no network or predictions."""
import argparse
import hashlib
import json
import tempfile
from datetime import date
from pathlib import Path
from parse_program import parse
from program_adapter import export
from pipeline import run


def audit(manifest):
    manifest = Path(manifest).resolve()
    doc = json.loads(manifest.read_text(encoding="utf-8"))
    events = doc["events"]
    if not isinstance(events, list) or not events:
        raise ValueError("nonempty events required")
    ids, seen_races = set(), set()
    reports = []
    with tempfile.TemporaryDirectory(prefix="trav-audit-") as tmp:
        tmp = Path(tmp)
        for i, e in enumerate(events):
            for key in ("id", "source", "permission_reference", "track", "file"):
                if not isinstance(e.get(key), str) or not e[key].strip():
                    raise ValueError("missing " + key)
            if e["id"] in ids:
                raise ValueError("duplicate event id")
            ids.add(e["id"])
            event_day = date.fromisoformat(e["date"])
            cutoff = date.fromisoformat(e["as_of"])
            if cutoff >= event_day:
                raise ValueError("cutoff must precede event")
            selected = e["races"]
            if (not isinstance(selected, list) or not selected
                    or any(type(n) is not int or n <= 0 for n in selected)
                    or len(set(selected)) != len(selected)):
                raise ValueError("invalid race selection")
            path = manifest.parent / e["file"]
            if not path.is_file() or path.suffix.lower() != ".pdf":
                raise ValueError("local PDF required")
            if path.stat().st_size > 10_000_000:
                raise ValueError("PDF exceeds audit size limit")
            raw = path.read_bytes()
            digest = hashlib.sha256(raw).hexdigest()
            if digest != e["sha256"] or not raw.startswith(b"%PDF-"):
                raise ValueError("PDF identity mismatch")
            # Use a private, immutable-for-this-run copy of the checked bytes.
            checked = tmp / f"{i}.pdf"
            checked.write_bytes(raw)
            parsed = parse(checked)
            if parsed["pdf_sha256"] != digest:
                raise ValueError("parser checksum mismatch")
            chosen = [r for r in parsed["races"] if r["number"] in selected]
            if len(chosen) != len(selected):
                raise ValueError("missing selected race")
            for r in chosen:
                if r["date"] != e["date"] or r["track"] != e["track"]:
                    raise ValueError("racecard identity mismatch")
                key = (r["track"].casefold(), r["date"], r["number"])
                if key in seen_races:
                    raise ValueError("duplicate race")
                seen_races.add(key)
            folder = tmp / f"normalized-{i}"
            adapter = export(checked, folder, e["as_of"], selected)
            report = run(folder / "manifest.json", tmp / f"output-{i}")
            if report["status"] != "audit_only_partial_history" or report["snapshot_written"]:
                raise RuntimeError("unexpected pipeline mode")
            reports.append(dict(event_id=e["id"], pdf_sha256=digest,
                                source=e["source"], permission_reference=e["permission_reference"],
                                adapter=adapter, audit=report))
    entrants = sum(r["audit"]["active_entrants"] for r in reports)
    return dict(status="retrospective_coverage_audit_only",
                permission_independently_verified=False,
                pre_race_availability_verified=False,
                validated_prediction=False, snapshot_written=False,
                events=reports, races=len(seen_races), entrants=entrants,
                history_rows=sum(r["audit"]["history_rows"] for r in reports),
                mean_coverage_pct=(sum(r["audit"]["active_entrants"] *
                                       r["audit"]["mean_coverage_pct"] for r in reports)
                                   / entrants if entrants else None))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest")
    p.add_argument("output", type=Path)
    a = p.parse_args()
    if a.output.exists():
        p.error("output already exists")
    report = audit(a.manifest)
    with a.output.open("x", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2, allow_nan=False)
    print(json.dumps({k: v for k, v in report.items() if k != "events"}))
