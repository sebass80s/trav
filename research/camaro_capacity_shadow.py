"""Optional separate rank-only lock tied to an existing primary shadow snapshot."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from camaro_capacity import ALL_NAMES, FEATURES, VARIANTS, prep_capacity
from camaro_shadow import NEW, digest, evaluate, load, require, rows, validate
from iris_rank_replay import metrics, predict

FROZEN = "912efdbb80fac89dc6d054c458df222c1da92ddc57d1881f998a88e7feec7774"
REFERENCE = "df6d8051a70ff0f1611e889be4aa27f4a6ead2b9c38ffca5a117aeeb933c6024"
IDX = VARIANTS["converted"]


def params(filename, checksum):
    raw = Path(__file__).with_name(filename).read_bytes()
    require(sha256(raw).hexdigest() == checksum, "Unexpected frozen model")
    return json.loads(raw)


def coefficients():
    model = params("camaro_capacity_frozen_20261229.json", FROZEN)
    require(model["features"] == [(ALL_NAMES + FEATURES)[i] for i in IDX], "Wrong column order")
    return np.array(model["coefficients"])


def verify(doc):
    payload = dict(doc)
    checksum = payload.pop("lock_sha256")
    require(digest(payload) == checksum, "Invalid lock digest")
    return checksum


def lock(history, card, primary, *, clock=lambda: datetime.now(timezone.utc)):
    fixtures = validate(card)
    parent = verify(primary)
    require(primary["kind"] == "camaro_shadow_lock_v1" and primary["card_sha256"] == digest(card),
            "Wrong primary snapshot")
    old = params("camaro_longitudinal_frozen.json", REFERENCE)
    require(primary["model_sha256"][NEW] == digest(old), "Wrong primary reference")
    past = [r for r in history if r["date"] < card["date"]]
    require(digest(past) == primary["history_sha256"], "Historical rows changed")
    first = datetime.fromisoformat(card["first_start_at"])
    previous = datetime.fromisoformat(primary["locked_at"])
    require(previous <= clock() < first, "Outside lock window")
    beta = coefficients()
    games, _ = prep_capacity(past + fixtures)
    test = [g for g in games if g["date"] == card["date"]]
    races = []
    for g, base in zip(test, primary["races"], strict=True):
        field = [r for r in fixtures if r["race"] == g["race"]]
        require(g["race"] == base["race"], "Wrong race")
        scores = predict(g, beta, IDX)
        reference = predict(g, np.array(old["coefficients"]), VARIANTS["extended"])
        entries = []
        previous_rank = sorted(base["models"][NEW]["rank"], key=lambda e: e["number"])
        for r, score, prior, expected, support in zip(
                field, scores, previous_rank, reference, g["support"], strict=True):
            require((r["number"], r["horse_name_raw"]) == (prior["number"], prior["name"])
                    and abs(prior["score"]-expected) < 1e-10, "Primary score mismatch")
            entries.append(dict(number=r["number"], score=float(score),
                                direct=int(support[0]), converted=int(support[1])))
        races.append(dict(race=g["race"], rank=sorted(entries, key=lambda e: (-e["score"], e["number"]))))
    now = clock()
    require(previous <= now < first, "Too late to lock")
    out = dict(kind="capacity_shadow_v1", primary_sha256=parent, model_sha256=FROZEN,
               locked_at=now.isoformat(), races=races, validated_for_play=False)
    out["lock_sha256"] = digest(out)
    return out


def compare(primary, supplemental, results, *, now=None):
    checksum = verify(supplemental)
    require(supplemental["kind"] == "capacity_shadow_v1" and supplemental["model_sha256"] == FROZEN
            and supplemental["primary_sha256"] == verify(primary), "Unmatched lock")
    require(datetime.fromisoformat(primary["locked_at"]) <= datetime.fromisoformat(supplemental["locked_at"])
            < datetime.fromisoformat(primary["first_start_at"]), "Late lock")
    report = evaluate(primary, results, now=now)
    matched = {r["race"]: r for r in report["races"]}
    scores = []
    for base, extra in zip(primary["races"], supplemental["races"], strict=True):
        rid = base["race"]
        rank = extra["rank"]
        require(rid == extra["race"] and sorted(e["number"] for e in rank) ==
                sorted(e["number"] for e in base["models"][NEW]["rank"]), "Unmatched field")
        if rid not in matched:
            continue
        winners = matched[rid]["winners"]
        y = np.array([int(e["number"] in winners)/len(winners) for e in rank])
        p = np.array([e["score"] for e in rank])
        require(np.isclose(p.sum(), 1.) and (p > 0).all(), "Invalid scores")
        scores.append(metrics(p, y))
    converted = (dict(zip(["top1", "top3", "logloss", "brier"], np.mean(scores, axis=0).tolist()))
                 if scores else None)
    return dict(capacity_lock=checksum, primary_sha256=primary["lock_sha256"], matched=len(scores),
                excluded=report["excluded"], all_extended=report["aggregate"][NEW], converted=converted)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for command, args in [("lock", ["history", "card", "primary", "output"]),
                          ("evaluate", ["primary", "supplemental", "results", "output"])]:
        sub = commands.add_parser(command)
        for arg in args:
            sub.add_argument(arg)
    a = parser.parse_args()
    if a.action == "lock":
        result = lock(rows(a.history), load(a.card), load(a.primary))
    else:
        result = compare(load(a.primary), load(a.supplemental), rows(a.results))
    with open(a.output, "x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
