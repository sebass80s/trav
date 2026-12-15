"""Exploratory research scores, not calibrated win probabilities."""
import math

WEIGHTS = {
    "form": 25, "speed": 20, "opposition": 20, "driver": 10,
    "start": 10, "distance": 5, "gait_reliability": 5, "stable": 5,
}

def score(features):
    """Inputs: independently documented rubric scores in [0, 100], or None.
    Return neutral-imputed score, observed weight coverage, and uncertainty bounds.
    Bounds reflect missing inputs only, not statistical prediction uncertainty.
    """
    unknown = set(features) - set(WEIGHTS)
    if unknown:
        raise ValueError(f"Unknown features: {unknown}")
    observed = 0
    total = 0
    for name, weight in WEIGHTS.items():
        value = features.get(name)
        if value is None:
            continue
        if not math.isfinite(value) or not 0 <= value <= 100:
            raise ValueError(f"Invalid feature: {name}")
        observed += weight
        total += weight * value / 100
    missing = 100 - observed
    return {"score": total + missing / 2, "coverage": observed / 100,
            "lower": total, "upper": total + missing}

if __name__ == "__main__":
    assert score({}) == {"score": 50, "coverage": 0, "lower": 0, "upper": 100}
    assert score(dict.fromkeys(WEIGHTS, 100))["score"] == 100
    assert score(dict.fromkeys(WEIGHTS, 0))["score"] == 0
    assert score({"form": 80}) == {"score": 57.5, "coverage": .25, "lower": 20, "upper": 95}
    print("Synthetic scoring checks passed")
