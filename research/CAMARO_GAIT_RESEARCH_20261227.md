# Camaro — count-aware gallop reliability research, 2026-12-27

Exploratory follow-up to [ranking benchmark](CAMARO_RANKING_BENCHMARK_20261227.md). Motivation: two Ørebro singles galloped according to user observations; avoid interpreting two clean runs as proof of perfect reliability. No odds or market data. No production changes, no wagers, no tuning of weights or prior strength to outcomes.

## Fixed candidate definitions
Known gallop flags only, 90-day history excluding target day. Historical raw rate k/n with at least two known flags (otherwise neutral/missing in production). Population prior p=(K+1)/(N+2), derived only from observations in programs dated strictly before target date, excluding exact normalized target horse name. Deduplicate population by exact casefolded horse name + historical date; drop conflicting method/flag records. Exact names are provisional, not verified registry identities. All clean/positive flags reflect parser coverage and may omit ambiguous/disqualified records; no assumption that missing flags mean clean.

- Pooled count-aware rate (k+4p)/(n+4), with fixed illustrative strength 4, not fitted.
- Method-aware rate: prior specific to target method when available, own same-method observations weight 1, other-method weight .5, prior weight 4. Fallback to population overall if method prior unavailable. This is a heuristic, not validated statistical model.
- In the win-rank replay, use only existing 5% gait feature; replace with 100*(1-risk) if at least one known flag and eligible population prior; otherwise retain old value. No data => no new feature coverage. Other weights unchanged. 
- Example only: if population risk =16%, zero gallops in 2 starts gives 10.67% risk, in 10 gives 4.57%; not a guarantee or validated individual estimate.

## Diagnostic A — pseudo next-start prediction
Original 75-race / 850 printed entrant cards; reconstructed 3,666 unique provisional name/date historical observations (2 conflicts excluded for targets/pools). Each card's last known historical flag is target, unique name/date and no conflicting observation. Horse-specific inputs from earlier recorded dates in that card; population inputs only from programs dated before historical target, excluding its own name. 515 unique targets with eligible prior (68 gallops); 442 with >=2 prior known starts. This is **retrospective, selected** pseudo-next-start prediction, not a forward prospective race: inclusion and its printed history are observed only in a subsequent card, repeat horses and cards are dependent, earliest cases lack prior, older records can be truncated. Population prior on average 1,038 eligible observations. Brier (mean squared probability error, lower better) used as main score, no probability calibration claim. Raw comparator uses population fallback if <2 known for this diagnostic only (production missing remains neutral as above).

| Model | All 515 Brier | >=2 history (442) | Auto (419) | Volt (96) |
|---|---:|---:|---:|---:|
| Population overall | .114828 | .116221 | .119092 | .096216 |
| Raw horse frequency | .146459 | .153076 | .143402 | .159802 |
| Count-aware pooled | .118796 | .120501 | .120150 | .112883 |
| Count-aware method | .118873 | .120357 | .119559 | .115879 |

Pooled reduced raw Brier by ~18.9%, but did NOT beat simple population baseline. Actual observed 68/515 = 13.2%; pooled mean prediction 15.4%, method-aware 15.2%, prior 16.1%, raw 14.7%. Volt method-aware mean prediction 21.1% versus 10/96 = 10.4% observed. Small subgroup; no claim that volt is intrinsically safer/riskier.

Additional provisional check on 66 actual program entrants with a subsequent card's consistent same-name/date/method label (not officially verified race ID), 17 gallops: population .196983, raw .221976, pooled .199420, method .205053. Small selected subset (repeat active horses), cannot generalize. Supports avoiding raw extreme probabilities but no gain vs population.

## Diagnostic B — winner ranking impact on same 75 races
803 active entries, 723 >=2 known flags, 55 exactly one, 25 none. Prior available for 721; first program date has none, no future priors substituted. Exact same final-scratch field, prior speed snapshots and tie-aware metric as earlier benchmark. Original scores reconstruct published baseline exactly. No newly selected spiks.

| Base + gait feature | Top1 | Top3 | MRR | Top1 outside Solvalla |
|---|---:|---:|---:|---:|
| Original + raw | 20.00% | 50.33% | .40845 | 23.91% |
| Original + pooled | 22.67% | 46.00% | .42032 | 23.91% |
| Original + method | 22.67% | 46.67% | .42132 | 23.91% |
| Median speed + start + raw | 25.33% | 55.56% | .44291 | 21.74% |
| Median speed + start + pooled | 22.67% | 52.00% | .42518 | 15.22% |
| Median speed + start + method | 21.33% | 52.00% | .42073 | 13.04% |

Neither candidate consistently improves rank metrics; do NOT adopt or increase gait weight from this diagnostic. Outside Solvalla raw retains more top1 hits on the combined baseline. Better risk calibration relative to raw is not the same as better winner ranking. Separate the risk estimation experiment from win probability and later single selection.

## Code / next gate
[gait_research.py](gait_research.py), fixed candidate definitions, diagnostic runner. Synthetic checks passed: empty prior returns unknown, unknown flags ignored, zero gallops with 10 starts receives lower estimated risk than with 2 for the same prior. Research adapter requires the same private local workspace layout and input files as ranking benchmark, including local copy of `ranking_benchmark_replay.py` named `ranking_benchmark.py` and authorized original PDFs; not runnable from repo alone. No raw history, per-horse data, or name records committed. Local summary contains only aggregate statistics. Next: authorized deeper start histories with stable IDs, actual race gallop flags and race-specific starts/conditions, genuine chronological calibration holdout, population baseline as mandatory comparator. Test other prior strengths only on training data with separately untouched holdout. Continue ranking research, no production changes and no cup selection until independent evidence.
