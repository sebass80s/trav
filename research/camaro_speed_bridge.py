"""Research-only Camaro Speed bridge calibration.

Input: eligible pre-event history rows with date, dist (metres), method
('auto'/'volt') and raw (tenths of a second per kilometre). Callers must
enforce the 90-day cutoff, clean time/discipline/track-condition filters,
identity resolution and exclusion of target horses from the training pool.
No market data, odds, results, external data access or production integration.
"""
from collections import defaultdict
from statistics import median

BANDS = (1640, 2140, 2640, 3140)


def band(distance):
    return next((b for b in BANDS if abs(distance - b) <= 100), None)


def estimate_offsets(history_by_horse, *, allow_cross=False, min_horses=5):
    """One direct paired median difference per distinct horse and pair.

    Pass a mapping from stable horse identity to caller-filtered history.
    An offset maps (source method, source band, target method, target band)
    to target minus source time, with no interpolation or extrapolation.
    """
    pairs = defaultdict(list)
    for rows in history_by_horse.values():
        groups = defaultdict(list)
        for row in rows:
            b = band(row["dist"])
            if b is not None:
                groups[row["method"], b].append(row["raw"])
        for (m, a), v in groups.items():
            for (n, b), w in groups.items():
                if (m, a) == (n, b) or (m != n and not allow_cross):
                    continue
                pairs[m, a, n, b].append(median(w) - median(v))
    return {k: median(v) for k, v in pairs.items() if len(v) >= min_horses}


def score_history(target_distance, target_method, rows, local_offsets,
                  prior_offsets, *, allow_cross=False):
    """Preserve exact-distance and available local corrections first.

    Use prior offsets only for unsupported pairs. Cross-method conversion
    is explicitly opt-in. The same three frozen score definitions apply.
    """
    converted = []
    for row in rows:
        same = row["method"] == target_method
        if not same and not allow_cross:
            continue
        if same and abs(row["dist"] - target_distance) <= 100:
            value = row["raw"]
        else:
            k = (row["method"], band(row["dist"]),
                 target_method, band(target_distance))
            offset = local_offsets.get(k, prior_offsets.get(k))
            if offset is None:
                continue
            value = row["raw"] + offset
        converted.append((row["date"], value))
    converted.sort(key=lambda t: t[0])
    values = [v for _, v in converted]
    return {
        "best": min(values) if len(values) >= 2 else None,
        "median": median(values) if len(values) >= 2 else None,
        "trend": (median(values[-2:]) - median(values[:-2])
                  if len({d for d, _ in converted}) >= 3 else None),
    }


def _selftest():
    from datetime import date
    def row(d, m, value, day=1):
        return dict(date=date(2026, 1, day), dist=d, method=m, raw=value)
    horses = {i: [row(1640, "auto", 720+i),
                  row(2140, "auto", 735+i),
                  row(2140, "volt", 745+i)] for i in range(5)}
    distance = estimate_offsets(horses)
    cross = estimate_offsets(horses, allow_cross=True)
    assert distance["auto",1640,"auto",2140] == 15
    assert ("auto",2140,"volt",2140) not in distance
    assert cross["auto",2140,"volt",2140] == 10
    assert not estimate_offsets({i: horses[i] for i in range(4)})
    rows = [row(2140,"auto",720,1), row(2140,"volt",737,2),
            row(2140,"auto",722,3)]
    assert score_history(2140,"volt",rows,{},cross)["best"] is None
    assert score_history(2140,"volt",rows,{},cross,allow_cross=True) == {
        "best":730,"median":732,"trend":4.5}
    local={("auto",2140,"volt",2140):20}
    assert score_history(2140,"volt",rows,local,cross,allow_cross=True)["best"] == 737
    assert score_history(3140,"volt",rows,{},cross,allow_cross=True)["best"] is None


if __name__ == "__main__":
    _selftest()
    print("Synthetic calibration checks passed.")
