"""Offline-only experiment: compare a score-aware single rule with rank-only Camaro."""
import argparse
import json
import math

from premiere import construct, require

DEFAULT_SCALE = 8.0
DEFAULT_GAP = 2.0
DEFAULT_COVERAGE = 60.0


def in_range(value, low, high):
    return type(value) in (float, int) and math.isfinite(value) and low <= value <= high


def leg_options(leg, scale, min_gap, min_coverage, limit):
    ranked = sorted(leg["entries"], key=lambda e: (-e["score"], e["number"]))
    first, second = ranked[:2]
    lead = first["score"] - second["score"]
    coverage = min(first["coverage"], second["coverage"])
    strength = [math.exp(scale * (e["score"] - first["score"]) / 100) for e in ranked]
    total = sum(strength)
    fraction = coverage / 100
    # Lower coverage flattens the spread for the whole field, preserving the
    # horse order. These weights are decision utilities, not probabilities.
    weights = [fraction * x / total + (1 - fraction) / len(ranked) for x in strength]
    flags = []
    if lead == 0:
        flags.append("tied_top")
    elif lead < min_gap:
        flags.append("lead_too_small")
    if coverage < min_coverage:
        flags.append("coverage_too_low")
    choices = []
    weight = 0.0
    for i, w in enumerate(weights[:limit], 1):
        weight += w
        if i > 1 or not flags:
            choices.append((i, math.log(weight)))
    details = dict(leg=leg["leg"], race_id=leg["race_id"], top_score=first["score"],
                   second_score=second["score"], leader=first["number"],
                   second=second["number"], score_gap=lead, top_two_min_coverage=coverage,
                   can_single=not flags, single_blockers=flags,
                   doubling_utility_multiplier=1 + weights[1] / weights[0])
    return ranked, choices, details


def compare(doc, *, scale=DEFAULT_SCALE, min_gap=DEFAULT_GAP, min_coverage=DEFAULT_COVERAGE):
    require(in_range(scale, 0.01, 30) and in_range(min_gap, 0, 100)
            and in_range(min_coverage, 0, 100), "invalid experiment settings")
    baseline = construct(doc)  # Reuse input validation; do not modify the live constructor.
    limit = baseline["budget_ore"] // baseline["row_price_ore"]
    legs = [leg_options(leg, scale, min_gap, min_coverage, limit) for leg in doc["legs"]]
    minimum_rows = math.prod(1 if details["can_single"] else 2 for _, _, details in legs)
    report = dict(kind="offline_spik_replay", settings=dict(scale=scale, min_gap=min_gap,
                  min_coverage=min_coverage), strategy="score_utility_not_probability",
                  baseline=baseline, row_limit=limit, minimum_guarded_rows=minimum_rows,
                  minimum_guarded_cost_ore=minimum_rows * baseline["row_price_ore"],
                  diagnostics=[details for _, _, details in legs], market_used=False,
                  validated_for_play=False, win_probability=None, expected_return=None)
    if minimum_rows > limit:
        return dict(report, status="no_system_within_budget_under_rule", experiment=None)

    # Keep the best additive log-utility for each reachable row count.
    # Among equal totals, prefer fewer rows and then a reproducible count vector.
    states = {1: (0.0, ())}
    for _, choices, _ in legs:
        updated = {}
        for rows, (utility, counts) in states.items():
            for n, increment in choices:
                count = rows * n
                if count <= limit:
                    candidate = (utility + increment, counts + (n,))
                    old = updated.get(count)
                    if old is None or candidate[0] > old[0] + 1e-12 or (
                        abs(candidate[0] - old[0]) <= 1e-12 and candidate[1] < old[1]
                    ):
                        updated[count] = candidate
        states = updated
    best_utility = max(value for value, _ in states.values())
    rows = min(count for count, (value, _) in states.items() if best_utility - value <= 1e-12)
    _, counts = states[rows]
    cost = rows * baseline["row_price_ore"]
    participants = baseline["participants"]
    share, remainder = divmod(cost, participants)
    selection = []
    for n, (ranked, _, details) in zip(counts, legs, strict=True):
        selection.append(dict(leg=details["leg"], race_id=details["race_id"],
                              numbers=[e["number"] for e in ranked[:n]],
                              boundary_tie=n < len(ranked) and ranked[n-1]["score"] == ranked[n]["score"]))
    return dict(report, status="research_only", experiment=dict(rows=rows, cost_ore=cost,
                contributions_ore=[share + int(i < remainder) for i in range(participants)],
                selection=selection))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", help="saved experimental_rank_input JSON")
    cli.add_argument("--scale", type=float, default=DEFAULT_SCALE)
    cli.add_argument("--min-single-gap", type=float, default=DEFAULT_GAP)
    cli.add_argument("--min-single-coverage", type=float, default=DEFAULT_COVERAGE)
    args = cli.parse_args()
    try:
        with open(args.input, encoding="utf-8") as file:
            report = compare(json.load(file), scale=args.scale, min_gap=args.min_single_gap,
                             min_coverage=args.min_single_coverage)
    except (OSError, KeyError, TypeError, ValueError) as exc:
        cli.exit(2, f"Replay rejected: {exc}\n")
    print(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False))
