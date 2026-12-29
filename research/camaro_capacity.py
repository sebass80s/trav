"""Research-only capacity features on top of the unchanged all_extended matrix."""
from collections import Counter, defaultdict
from datetime import date
from itertools import groupby
from statistics import median

import numpy as np

from camaro_longitudinal_research import ALL_NAMES, _group_dates, prep_extended
from iris_rank_replay import clip, racekey

ELO = ALL_NAMES.index("elo")
BASE = len(ALL_NAMES)
FEATURES = ["direct_typical", "direct_fast", "direct_support",
            "converted_typical", "converted_fast", "converted_support",
            "relative_robust", "opposition_index", "opposition_support"]
REF = list(range(BASE))
VARIANTS = {
    "extended": REF,
    "direct": REF + list(range(BASE, BASE + 3)),
    "converted": REF + list(range(BASE + 3, BASE + 6)),
    "opposition": REF + list(range(BASE + 6, BASE + 9)),
    "full": REF + list(range(BASE, BASE + 9)),
}


def band(method, distance):
    if method in ("auto", "volt"):
        for centre in (1640, 2140, 2640, 3140):
            if abs(distance - centre) <= 100:
                return method, centre
    return None


class Bridges:
    """One vote per name and pair. Update only after the date closes."""
    def __init__(self):
        self.times = defaultdict(lambda: defaultdict(list))
        self.votes = defaultdict(dict)

    def remove(self, name):
        self.times.pop(name, None)
        for votes in self.votes.values():
            votes.pop(name, None)

    def add(self, name, key, time):
        if key is None:
            return
        buckets = self.times[name]
        buckets[key].append(time)
        for other in buckets:
            if other != key:
                a, b = sorted((key, other))
                self.votes[a, b][name] = median(buckets[b]) - median(buckets[a])

    def offsets(self):
        result = {}
        for (src, dst), votes in self.votes.items():
            if len(votes) >= 20:
                delta = median(votes.values())
                result[src, dst] = delta
                result[dst, src] = -delta
        return result


def quantile(points, q):
    target = q * sum(w for _, w in points)
    cumulative = 0.
    for value, weight in sorted(points):
        cumulative += weight
        if cumulative >= target:
            return value
    raise ValueError("Empty weighted sample")


def capacity(history, day, target, offsets):
    direct, converted, relative = [], [], []
    for past, src, km, z, opp in history:
        age = day - past
        if not 0 < age <= 120:
            continue
        w = 2 ** (-age / 45)
        if z is not None:
            relative.append((z, opp, w))
        if target is None or src is None:
            continue
        if src == target:
            direct.append((km, w))
            converted.append((km, w))
        elif (src, target) in offsets:
            converted.append((km + offsets[src, target], w))

    def speed(sample):
        if not sample:
            return [None, None, 0.]
        weight = sum(w for _, w in sample)
        return [quantile(sample, .50), quantile(sample, .25), weight / (weight + 2)]

    weight = sum(w for _, _, w in relative)
    # Opponent strength on the historical start date, excluding the focal horse.
    robust = sum(z*w for z, _, w in relative) / (weight + 2)
    index = sum((z + opp)*w for z, opp, w in relative) / (weight + 2)
    return (speed(direct) + speed(converted) + [robust, index, weight / (weight + 2)],
            [len(direct), len(converted), len(relative)])


def centre(field):
    for j in (0, 1, 3, 4):
        present = [v[j] for v in field if v[j] is not None]
        middle = median(present) if len(present) >= 2 else None
        for v in field:
            v[j] = (clip(middle - v[j], 4) * v[(j // 3)*3 + 2]
                    if middle is not None and v[j] is not None else 0.)


def prep_capacity(rows):
    # Exports can be ordered by result. Make fitting independent of that order.
    rows = sorted(rows, key=lambda r: (*racekey(r), r["number"]))
    games, ambiguous_count = prep_extended(rows)
    history, ambiguous, bridges = defaultdict(list), set(), Bridges()
    pos = 0
    for stamp, starters in sorted(_group_dates(rows).items()):
        day = date.fromisoformat(stamp).toordinal()
        for name, count in Counter(r["horse_name_raw"] for r in starters).items():
            if count > 1 and name not in ambiguous:
                ambiguous.add(name)
                bridges.remove(name)
                history.pop(name, None)
        offsets = bridges.offsets()
        pending = []
        for key, group in groupby(starters, racekey):
            race = list(group)
            if len(race) < 2 or not any(r["place"] == 1 for r in race):
                continue
            g = games[pos]
            pos += 1
            if (g["date"], g["track"], len(g["y"])) != (*key[:2], len(race)):
                raise ValueError("Mismatched fields")
            g["race"] = key[2]
            keys = [band(g["method"], r["distance_m"]) for r in race]
            field, counts = zip(*(capacity(history[r["horse_name_raw"]], day, k, offsets)
                                  for r, k in zip(race, keys)))
            centre(field)
            g["support"] = np.asarray(counts)
            g["x"] = np.column_stack((g["x"], field))

            # Historical update only. No current time or gait enters today's matrix.
            elo = g["x"][:, ELO]
            opponents = (elo.sum() - elo) / (len(race) - 1)
            clean = defaultdict(list)
            for i, r in enumerate(race):
                if r["gallop"] is False and r["km_seconds"] is not None:
                    clean[r["distance_m"]].append(i)
            for ids in clean.values():
                times = [race[i]["km_seconds"] for i in ids]
                mid = median(times)
                scale = max(.5, 1.4826 * median(abs(t-mid) for t in times))
                for i, t in zip(ids, times):
                    name = race[i]["horse_name_raw"]
                    if name not in ambiguous:
                        z = clip((mid-t)/scale, 3) if len(ids) >= 3 else None
                        pending.append((name, (day, keys[i], t, z, float(opponents[i]))))
        for name, record in pending:
            history[name].append(record)
            bridges.add(name, record[1], record[2])
    if pos != len(games) or len(ambiguous) != ambiguous_count:
        raise ValueError("Incomplete alignment")
    return games, ambiguous_count
