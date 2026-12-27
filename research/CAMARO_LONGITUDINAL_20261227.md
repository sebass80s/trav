# Camaro — longitudinal research candidate (2026-12-27)

## Status
Frozen shadow-test candidate, NOT production. Ranking first; spike selection second. No market data or public pick percentages. Result-only archive still lacks reliable permanent horse IDs, class, breed, discipline, timestamped start lists. Current field membership, method/spot/driver/trainer in retrospective tests are result-derived proxies; late changes and scratches create a retrospective advantage. December was previously inspected, so not an independent holdout. No profitability claim.

## Method
Source: private merged 2026 archive (7,500 ordinary races/78,506 active starts). Reuse original iris_rank_replay baseline, all 26 features exactly unchanged (verified elementwise on all 7,500 races). Extend with groups:
- Recent form: prior finish, win, relative speed and gallop residual with 45-day half-life, recency and start count.
- Trend: last three vs preceding three finishes and relative speed, last-three summaries.
- Capacity: last five comparable clean times within 120 days, same inferred method and <=200 m; field-relative median/best plus coverage, best relative speed from recent five starts. No current time used.
- Opposition: online pairwise Elo-style rating from finishing order (update 0.6 times observed minus expected pairwise rank, ties half); prior opponents relative to current opponents and recent Elo residual, all from ratings before each day's racing.
- Reliability: top-three rate vs uniform, known clean finish (unknown gait not counted as known clean), recent top-three residual, variability of up to five recent finishes.
- People: driver and trainer historical performance residual given previous horse Elo strength, shrunk by 20 observations, plus coverage. Exact names; no verified identities. This does not isolate a causal driver/trainer effect.
Prior histories and ratings update only after the entire calendar date. Same-day ambiguous horse name strings are excluded from that date onward, as in baseline. L2=5 unchanged. Conditional softmax trained on fractional winners. No current outcome in its feature vector.

## Development selection (2014 races)
Three rolling folds: July–Aug training -> Sep test (720); Aug–Sep -> Oct (705); Sep–Oct -> Nov (589). Candidate variants defined in code. Selection requires top1 and top3 >= baseline across pooled development predictions, then lowest log loss. No December comparison used to select the candidate.

| Variant | Top1 | Top3 | Log loss |
|---|---:|---:|---:|
| Previous all-feature baseline | 26.76% | 56.93% | 2.0564 |
| + recency | 26.29% | 57.42% | 2.0491 |
| + trend | 26.39% | 57.68% | 2.0552 |
| + capacity | 26.66% | 57.95% | 2.0478 |
| + opposition | 27.48% | 58.44% | 2.0052 |
| + reliability | 26.22% | 57.85% | 2.0469 |
| + people | 28.92% | 62.29% | 1.9716 |
| + recency/trend | 26.39% | 57.35% | 2.0502 |
| + recency/capacity | 27.26% | 58.19% | 2.0398 |
| + recency/opposition | 27.43% | 58.61% | 1.9990 |
| + form/capacity/opposition | 27.66% | 58.79% | 1.9964 |
| **+ all extended (selected)** | **30.69%** | **62.54%** | **1.9290** |

Selected model improves top1 in every rolling month (Sep 25.83->31.25%, Oct 27.02->30.21%, Nov 27.59->30.56%). Driver/trainer group is the strongest individual addition in these development tests; opposition contributes independently. Recency alone does not improve top1.

## December diagnostic (460 races; previously examined period)
Final fit Oct–Nov (1294 races), previous dates available as history. Only baseline and already-selected variant evaluated. 

| Metric | Baseline | Selected |
|---|---:|---:|
| Top1 | 25.00% | 31.52% |
| Top3 | 57.72% | 65.54% |
| Log loss | 2.0365 | 1.9062 |
| Brier | 0.8353 | 0.8011 |
| Top1 excluding Solvalla (410 races) | 25.61% | 32.44% |
| Top1 auto (289) | 25.61% | 31.49% |
| Top1 volt (171) | 23.98% | 31.58% |
| Top1 leave-track-out coefficients | 25.22% | 31.52% |
| Top3 leave-track-out coefficients | 58.15% | 63.48% |

Paired 3,000 date-block bootstrap, descriptive 95% delta intervals: top1 +6.52 pp (2.09, 10.78), top3 +7.83 pp (4.29, 11.94), log loss -0.1303 (-0.1632, -0.0963). Leave-track-out excludes test venue from parameter fit but retains prior horse/personnel histories from all venues. 
Confidence diagnostic: highest model top-score fifth of races (92 per method, not necessarily same races) top1 41.30% -> 54.35%. Not validated spike precision; no threshold tuned or real-money system proposed.

## Reproducibility / candidate
- `research/camaro_longitudinal_research.py`: full research workflow; `python research/camaro_longitudinal_research.py <private-2026.jsonl>`.
- `research/camaro_longitudinal_frozen.json`: fixed aggregate selected coefficients from Oct–Nov. No row-level material included.
- `research/camaro_longitudinal_score.py`: prospective offline ranking interface. Accept only card dates >=2026-12-28 and a timestamp before first start, declared method/spots/distances, exact raw horse names, explicit scratches and driver/trainer names if known. No same-day outcomes used. Exact name mismatch means history/personnel feature missing, never infer identity. Note synthetic equal winner placeholders are *internal only* because the existing feature builder expects labels; coefficients trained separately, fields never contain actual outcomes and the fit is frozen. It is an experimental interface; timestamps are asserted input metadata and not independently verified. Card JSON schema in source docstring. 
- Example: `python research/camaro_longitudinal_score.py <private-history.jsonl> --card <private-pre-race-card.json> --params research/camaro_longitudinal_frozen.json`.
- Tests: baseline feature invariance for all 7,500 races; prefix-invariance at Sep 1, Nov 1, Dec 15 (all passed); synthetic prospective scorer, invalid-date rejection, same-date input exclusion (passed). No live integration yet.

## Next
Preserve current production Camaro. Run frozen candidate and baseline in parallel on a genuine prospective pre-race snapshot, lock ranks before results, compare after results. Capture actual declared driver/trainer/horse identities, scratches and start method. Do not select thresholds/weights after seeing the new holdout. Collect multiple rounds, compare ranks across tracks; only then validate spike rule against equal coverage and budget-constrained systems. Avoid interpreting a single V75 outcome as evidence of superiority or failure. 
