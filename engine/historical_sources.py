"""Private, offline adapters. Do not mix the printed field with later ATG outcomes."""
import hashlib
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from atg_collect import select_swedish_trot
from atg_result_adapter import normalize as normalize_game
from engine import day, require
from ingest import normalize as normalize_input
from pdf_atg_backtest import label, match_label
from program_adapter import export
from program_index import checked_card, key, read_checked

STOCKHOLM = ZoneInfo("Europe/Stockholm")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      separators=(",", ":")).encode()


def decode(raw):
    def unique(pairs):
        data = dict(pairs)
        require(len(data) == len(pairs), "duplicate JSON key")
        return data
    return json.loads(raw, object_pairs_hook=unique)


def instant(value):
    require(isinstance(value, str) and re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:Z|[+-][0-9]{2}:[0-9]{2})",
        value), "timestamp including UTC offset required")
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(dt <= datetime.now(timezone.utc), "future observation")
    return dt


def source(spec):
    for name in ("source", "permission_reference", "file"):
        require(isinstance(spec.get(name), str) and spec[name].strip(), "missing " + name)
    instant(spec["retrieved_at"])
    require(re.fullmatch("[0-9a-f]{64}", spec["sha256"]), "invalid source hash")
    return {k: spec[k] for k in ("source", "permission_reference", "retrieved_at", "sha256")}


def timing(root, event, link, trust, temp):
    """Only trust capture attestations verified with an independently supplied key."""
    proof = event.get("capture")
    if proof is None:
        return dict(status="unverified")
    require(trust is not None, "capture needs external trust key")
    raw = read_checked(root / proof["file"], proof["sha256"], 16384)
    signature = read_checked(root / proof["signature"], proof["signature_sha256"], 8192)
    pub = temp / "authority.pem"
    pub.write_bytes(trust)
    sig = temp / "receipt.sig"
    sig.write_bytes(signature)
    check = subprocess.run(["openssl", "dgst", "-sha256", "-verify", str(pub),
                            "-signature", str(sig)], input=raw, capture_output=True, timeout=10)
    require(check.returncode == 0, "invalid capture signature")
    receipt = decode(raw)
    require(receipt == dict(kind="trav-program-capture-v1", url=link["url"],
                            sha256=link["sha256"], captured_at=receipt["captured_at"]),
            "capture binding mismatch")
    captured = instant(receipt["captured_at"])
    before = captured.astimezone(STOCKHOLM).date() <= day(event["as_of"])
    return dict(status="attested_by_cutoff" if before else "attested_after_cutoff",
                captured_at=receipt["captured_at"], authority_sha256=digest(trust),
                receipt_sha256=digest(raw), signature_sha256=digest(signature))


def prepare_program(root, event, link, temp):
    spec = event["program"]
    provenance = source(spec)
    require(link["sha256"] == spec["sha256"], "index hash mismatch")
    require(Path(spec["file"]).name == link["file_id"] + ".pdf", "file ID mismatch")
    checked = temp / "program.pdf"
    checked.write_bytes(read_checked(root / spec["file"], spec["sha256"]))
    card = checked_card(checked, spec["sha256"])
    first = card["races"][0]
    require(key(first["date"], first["track"]) == key(event["date"], event["track"]),
            "wrong PDF event")
    selected = event["races"]
    folder = temp / "normalized"
    audit = export(checked, folder, event["as_of"], selected)
    doc = normalize_input(folder / "manifest.json")
    require(doc["provenance"]["history_scope"] == "partial", "unexpected history scope")
    # The normalized input is self-contained. No dependency on temporary CSV files.
    return card, dict(kind="retrospective_program", source=provenance, link=link,
                      adapter=audit, model_input=doc, eligible_for_calibration=False)


def prepare_results(raw, event, card):
    spec = event["atg"]
    provenance = source(spec)
    date = event["date"]
    require(instant(spec["retrieved_at"]).astimezone(STOCKHOLM).date() >= day(date),
            "results retrieved before event")
    game = decode(raw)
    track = card["races"][0]["track"]
    selected = event["races"]
    require(re.fullmatch(r"V(?:64|75|85|86)_" + date + r"_[0-9]+_[0-9]+", game["id"])
            and game["id"].startswith(game["type"] + "_"), "wrong game")
    allowed = select_swedish_trot(game, date, track)
    require(all(type(n) is int for n in allowed) and set(selected) <= set(allowed),
            "not a Swedish trot selection")
    result = normalize_game(game, selected, date, track)
    cards = {r["number"]: r for r in card["races"]}
    for race in game["races"]:
        n = race["number"]
        if race["track"]["name"] != track or n not in selected:
            continue
        printed = cards[n]
        require(printed["distance"] == race["distance"] and printed["method"] ==
                {"volte": "volt", "auto": "auto"}[race["startMethod"]], "conditions differ")
        horses = {h["number"]: h["name"] for h in printed["entrants"]}
        starters = {s["number"]: s["horse"] for s in race["starts"]}
        require(set(horses) == set(starters) and all(label(v) for v in horses.values())
                and all(match_label(v, starters[n]) in
                        ("exact", "program_asterisk", "country_confirmed")
                        for n, v in horses.items()), "field mismatch")
    return dict(source=provenance, outcomes=result, eligible_for_calibration=False)


def prepare_xlsx(raw, event, card, temp):
    """Match the official whole-day result export to the printed field before selection."""
    from result_xlsx import parse, audit_against_program

    spec = event["xlsx"]
    provenance = source(spec)
    date = event["date"]
    require(instant(spec["retrieved_at"]).astimezone(STOCKHOLM).date() >= day(date),
            "results retrieved before event")
    path = temp / "results.xlsx"
    path.write_bytes(raw)
    track = card["races"][0]["track"]
    results = parse(path, track, date)
    require(results["xlsx_sha256"] == provenance["sha256"], "checksum mismatch")
    audit = audit_against_program(results, card, event["races"])
    require(audit["all_labels_match"], "field mismatch")
    races = []
    for r in results["races"]:
        n = r["number"]
        if n not in event["races"]:
            continue
        active = [e for e in r["entries"] if not e["scratched"]]
        scratches = sorted(e["number"] for e in r["entries"] if e["scratched"])
        races.append(dict(race=n, date=date, track=track, start_time=r["start_time"],
                          source_race_id=f"st-local:{date}:{key(date, track)[1]}:{n}",
                          printed=len(r["entries"]), actual_starters=len(active),
                          scratches=scratches, entries=active))
    outcomes = dict(kind="retrospective_result_only", source="Svensk Travsport XLSX",
                    event_date=date, races=races, registry_ids_verified=False,
                    event_identity_basis="PDF header and field match, date absent from workbook",
                    market_timestamp_verified=False, audit=audit)
    return dict(source=provenance, outcomes=outcomes, eligible_for_calibration=False)
