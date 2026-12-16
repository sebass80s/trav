"""Exploratory speed reference pooled within a single historical racecard.

Not a fitted track correction; no results of the target races are used.
"""
from collections import defaultdict
from datetime import date
from statistics import median, mean
from speed_audit import observations
from engine import percentiles


def audit(doc, cutoff, selected, min_reference=5):
    if type(min_reference) is not int or min_reference < 5:
        raise ValueError("at least five other reference horses required")
    cutoff = date.fromisoformat(cutoff)
    selected = list(selected)
    races = [r for r in doc["races"] if r["number"] in selected]
    if not races or len(races) != len(selected) or len(set(selected)) != len(selected):
        raise ValueError("invalid race selection")
    reference = defaultdict(dict)
    targets = {}
    seen_names = set()
    for r in races:
        if r["discipline"] != "sulky" or date.fromisoformat(r["date"]) <= cutoff:
            raise ValueError("ordinary races strictly after cutoff required")
        if r["method"] not in ("auto", "volt"):
            raise ValueError("invalid method")
        for h in r["entrants"]:
            name = " ".join(h["name"].casefold().split())
            if not name or name in seen_names:
                raise ValueError("ambiguous horse identity in selected card")
            seen_names.add(name)
            groups = observations(h, cutoff, r["distance"], r["method"])
            groups = {(r["method"], *k): v for k, v in groups.items()}
            key = (r["number"], h["number"])
            if key in targets:
                raise ValueError("duplicate entrant")
            targets[key] = (name, groups)
            for k, times in groups.items():
                reference[k][name] = median(times)
    entries = []
    for (r, n), (name, groups) in targets.items():
        comparisons = []
        matched = 0
        for k, times in groups.items():
            peers = [v for other, v in reference[k].items() if other != name]
            if len(peers) < min_reference:
                continue
            # One equal-weight median per other horse; the target never contributes
            # to its own reference. Compare only exact track/distance/method.
            for t in times:
                comparisons.append(mean(.5 if abs(t-p) < 1e-9 else float(t < p)
                                        for p in peers))
            matched += len(times)
        entries.append(dict(race=r, number=n,
                            eligible_times=sum(map(len, groups.values())),
                            matched_times=matched,
                            reference_speed=100*mean(comparisons) if matched >= 2 else None,
                            experimental_speed=None))
    for r in races:
        field = [e for e in entries if e["race"] == r["number"]]
        values = {e["number"]: e["reference_speed"] for e in field
                  if e["reference_speed"] is not None}
        ranked = percentiles(values)
        for e in field:
            e["experimental_speed"] = ranked.get(e["number"])
    return dict(entrants=len(entries), groups=len(reference),
                groups_with_six_horses=sum(len(g) >= min_reference+1 for g in reference.values()),
                eligible_times=sum(e["eligible_times"] for e in entries),
                matched_times=sum(e["matched_times"] for e in entries),
                reference_scored=sum(e["reference_speed"] is not None for e in entries),
                scored=sum(e["experimental_speed"] is not None for e in entries),
                entries=entries)
