"""Offline Camaro weight comparison against a read-only historical import."""
import argparse
import hashlib
import json
import math
import sqlite3
from collections import Counter, defaultdict
from contextlib import closing
from itertools import combinations
from pathlib import Path
from statistics import mean

from engine import VERSION, WEIGHTS, calculate, day, require
from evaluate import metrics
from historical_sources import decode, digest


def weights_from(raw):
    config = decode(raw)
    require(set(config) == {"split_date", "variants"}, "invalid config keys")
    split = day(config["split_date"])
    variants = config["variants"]
    require(isinstance(variants, dict) and variants and "baseline" not in variants,
            "supply named candidates; baseline is automatic")
    for weights in variants.values():
        require(isinstance(weights, dict) and set(weights) == set(WEIGHTS), "invalid feature keys")
        require(all(type(w) in (int, float) and 0 <= w <= 100 for w in weights.values())
                and math.isclose(sum(weights.values()), 100, rel_tol=0, abs_tol=1e-9),
                "weights must be finite, nonnegative and total 100")
    return split, {"baseline": WEIGHTS.copy(), **variants}


def race_rows(database, split, holdout):
    path = Path(database).resolve()
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        db.execute("BEGIN")
        state = db.execute("SELECT state FROM batch WHERE id=1").fetchone()
        require(state == ("complete",), "historical import is not complete")
        query = """SELECT p.id,p.payload,p.sha256,r.payload,r.sha256
                   FROM programs p JOIN results r ON p.id=r.id ORDER BY p.id"""
        seen = set()
        for event, program_raw, program_hash, result_raw, result_hash in db.execute(query):
            require(digest(program_raw) == program_hash, "corrupt program")
            program = decode(program_raw)
            require(program["event_id"] == event, "program event mismatch")
            doc = program["model_input"]
            dates = {day(r["date"]) for r in doc["races"]}
            require(len(dates) == 1, "expected one date per event")
            event_date = next(iter(dates))
            require(day(doc["as_of"]) < event_date, "cutoff must precede race day")
            if (event_date >= split) != holdout:
                continue
            timing = program["timing"]["status"]
            if holdout and timing != "attested_by_cutoff":
                continue

            # Compute input features before reading outcomes. Scratches are used
            # only for evaluation, not to recompute features in the printed field.
            scored = defaultdict(dict)
            for row in calculate(doc)["rows"]:
                scored[row["race_id"]][row["horse_number"]] = row["features"]
            require(digest(result_raw) == result_hash, "corrupt outcome")
            result = decode(result_raw)
            require(result["event_id"] == event, "outcome event mismatch")
            ids = set()
            for race in result["outcomes"]["races"]:
                rid = f'{race["track"]}:{race["date"]}:{race["race"]}'
                require(rid in scored and rid not in seen, "missing or duplicate race")
                ids.add(rid)
                seen.add(rid)
                entries = race["entries"]
                active = {e["number"] for e in entries}
                scratched = race["scratches"]
                winners = [e["number"] for e in entries if e["winner"] is True]
                require(len(active) == len(entries) >= 2 and len(winners) == 1
                        and len(set(scratched)) == len(scratched) and not active.intersection(scratched)
                        and active.union(scratched) == set(scored[rid]), "invalid result field")
                yield event_date, timing, winners[0], {n: scored[rid][n] for n in sorted(active)}
            require(ids == set(scored), "unmatched program races")


def weighted(features, weights):
    coverage = sum(weights[k] for k, x in features.items() if x is not None)
    score = 50 + sum(weights[k] * (x - 50) / 100 for k, x in features.items() if x is not None)
    return score, coverage


def rank_order(values):
    def order(a, b):
        delta = values[a] - values[b]
        return 0 if abs(delta) <= 1e-9 else (1 if delta > 0 else -1)
    return tuple(order(a, b) for a, b in combinations(values, 2))


def compare(database, config, candidate=None):
    raw = Path(config).read_bytes()
    split, variants = weights_from(raw)
    holdout = candidate is not None
    if holdout:
        require(candidate in variants and candidate != "baseline", "unknown holdout candidate")
        variants = {k: variants[k] for k in ("baseline", candidate)}
    rows = list(race_rows(database, split, holdout))
    dates = len({d for d, _, _, _ in rows})
    counts = Counter(timing for _, timing, _, _ in rows)
    report = dict(engine_version=VERSION, config_sha256=hashlib.sha256(raw).hexdigest(),
                  split_date=split.isoformat(), stage="holdout" if holdout else "development",
                  races=len(rows), race_dates=dates, timing_status=dict(counts),
                  validated_for_play=False)
    if not rows or (holdout and (len(rows) < 50 or dates < 5)):
        return dict(report, status="insufficient_history")
    availability = Counter(k for _, _, _, field in rows for f in field.values()
                           for k, v in f.items() if v is not None)
    report.update(status="research_only", entrants=sum(len(field) for _, _, _, field in rows),
                  available_entrants_by_factor={k: availability[k] for k in WEIGHTS},
                  expected_uniform_top1=sum(1 / len(field) for _, _, _, field in rows), variants={})
    baseline = []
    for name, weights in variants.items():
        rank_changes = 0
        summaries, coverages = [], []
        for i, (_, _, winner, field) in enumerate(rows):
            ranked = {n: weighted(f, weights) for n, f in field.items()}
            scores = {n: score for n, (score, _) in ranked.items()}
            coverages.extend(cov for _, cov in ranked.values())
            order = rank_order(scores)
            if name == "baseline":
                baseline.append(order)
            else:
                rank_changes += order != baseline[i]
            summary = metrics({("race", n): score for n, score in scores.items()}, {"race": winner})
            summaries.append(summary)
        report["variants"][name] = dict(weights=weights, mean_coverage=mean(coverages),
            unavailable_weight=sum(weights[k] for k in weights if not availability[k]),
            races_rank_changed=rank_changes,
            mean_winner_percentile=mean(s["mean_winner_percentile"] for s in summaries),
            top1_credit=sum(s["sum_top1_credit"] for s in summaries))
    return report


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("database", type=Path)
    cli.add_argument("--config", type=Path, default=Path(__file__).with_name("weight_variants.json"))
    cli.add_argument("--holdout-candidate", help="one previously frozen candidate; attested races only")
    args = cli.parse_args()
    try:
        report = compare(args.database, args.config, args.holdout_candidate)
    except (ValueError, KeyError, TypeError, OSError, sqlite3.Error) as exc:
        cli.exit(2, f"Backtest rejected: {exc}\n")
    print(json.dumps(report, indent=2, allow_nan=False))
