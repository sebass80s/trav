# Camaro — Iris historical feature replay (2026-12-27)

Status: exploratory research, not a production model, not a verified live replay. Ranking-first remains locked. No market data or system-building tested. No production weights changed.

## Data and method
See CAMARO_IRIS_EXPORT_AUDIT_20261227.md. 903 races, 100 completed track-days, 26 tracks, 9,420 active starts. The private merged JSONL is the input to `python research/iris_rank_replay.py <private-jsonl>` (numpy, scipy). Do not publish raw rows or horse-level derived data. Source script committed next to this report.

Warm-up Aug–Sep (261 races), coefficient estimation Oct–Nov (360 races), temporal holdout Dec 1–26 (282 races, 16 distinct dates, 16 tracks, 2,900 active entries). All features based on earlier dates; each day's histories updated together after features. Test-month earlier dates are available to later dates; no coefficient refitting on December. Exact raw horse names are provisional, not verified IDs; no ambiguous same-day name encountered. Final active field, start spot/distance and race method are retrospective proxies from results, not archived pre-race metadata. No verified breed, discipline, class or race condition information. 

Reference: uniform probability per active field. Form-only research baseline uses shrunk prior finishing percentile, prior wins minus uniform expectation, and coverage; not the Camaro 0.2c engine. Additional features: prior clean km time relative to same-distance cohort median within its historical race (at least 3 clean times), shrunk field-relative median of prior clean km times under same inferred method and within 200 m, coverage, shrunk prior gallop frequency plus coverage, categorical auto spots and grouped volt spots/handicap. Raw-time matching is still imperfect because breed/discipline/class/track are not verified. Prior-only speed, no current time. Fixed ridge penalty 5 for conditional softmax on race winners. Dead heats fractional, ties in ranking randomized in expectation; no start number as tie breaker. 2,000 paired bootstraps by test calendar date, descriptive 95% intervals, no multiple-testing correction. Cutoff-invariance checks passed for Oct 1, Dec 1 and Dec 15; tie metric check passed. 

## December results
Higher top1/top3 and lower log loss/Brier are better. Top-k is expected percentage of fractional winner mass.

| Model | Top1 | Top3 | Log loss | Brier |
|---|---:|---:|---:|---:|
| Uniform | 10.18% | 30.54% | 2.3088 | 0.8946 |
| Form | 15.36% | 39.89% | 2.2864 | 0.8898 |
| Form + relative speed | 15.94% | 40.59% | 2.2641 | 0.8867 |
| Form + matched raw speed | 16.13% | 38.55% | 2.2758 | 0.8879 |
| Form + both speed measures | 16.61% | 40.44% | 2.2566 | 0.8852 |
| Form + gallop | 15.79% | 39.73% | 2.2863 | 0.8898 |
| Form + spot | 15.19% | 39.78% | 2.2787 | 0.8884 |
| All features | 17.14% | 42.26% | 2.2475 | 0.8830 |

Both speed measures vs form: top1 +1.25 percentage points, 95% bootstrap interval -2.03 to +4.24 pp; log loss delta -0.0298, interval -0.0447 to -0.0151. All vs form: top1 +1.78 pp, interval -4.19 to +7.70 pp, log loss delta -0.0389, interval -0.0782 to -0.0037. Spot alone inconclusive (top1 delta CI -6.00 to +5.54 pp, log loss delta CI -0.0385 to +0.0240); gallop alone nearly unchanged in log loss. Speed coverage (relative) 1,570/2,900; matched raw 758/2,900 (some fields with only one matched horse cannot compute relative raw time). At least half the field with relative speed: 182 races; matched raw: 46 races. Selection by coverage is not an independent experiment.

## Portability
Leave the test track out of October–November parameter estimation (all prior horse observations, including from that track, still available; this is not a completely unseen venue/data test). Aggregate December: form 15.22%/37.35%/2.2879 (top1/top3/log loss), both speeds 16.75%/40.22%/2.2585, all 16.19%/42.20%/2.2510. 
Exclude Solvalla from evaluation (242 of 282 races, model trained on all train tracks): form 15.6% top1 / 2.303 log loss, both speed 15.9% / 2.273, all 15.2% / 2.276. **No convincing top1 improvement beyond Solvalla.** Solvalla itself: 40 races, all-vs-form top1 delta +15.1 pp, log loss -0.110; do not generalize this small sample. Auto 179 races: form 14.2% top1 vs both speed 15.5%; volt 103 races: 17.3% vs 18.5%. These are diagnostics, not independent validation.

## Decision
Speed is first research priority: likelihood quality improves even on held-out-track coefficients and excluding Solvalla. Evidence does not establish a meaningful first-choice winner improvement, better spike selection, or profit. Do not adopt all-feature model, increase spot weighting, or apply a blanket gallop penalty. Preserve ranking-first, untouched production weights. The December period has now been inspected and cannot serve as a fresh confirmatory holdout for later revisions. 

Next data task: collect more contiguous track-days before August and fill gaps Aug–Nov, then acquire a fresh future holdout, preferably archived pre-race lists with permanent horse IDs, declared method/distance, class, breed, discipline, timestamped scratches, and comparable historical starts. Aim for coverage across more than 50% of runners with >=2 comparable clean historical times; report achieved coverage before any model promotion. Train/test fixed variants on development vs untouched future rounds, compare to actual Camaro on matched pre-race fields, track top1/top3/probability quality across venues, and evaluate spike precision and coverage only after rank quality is validated. No odds or public pick percentages in ranking.
