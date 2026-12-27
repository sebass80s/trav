# Camaro ranking benchmark — 2026-12-27

First rank-only diagnostic following [ranking-first plan](CAMARO_RANKING_FIRST.md). Research only. No ticket builder, market data, wager, weight update or production promotion.

## Protocol
Same 75 warmblood races (14 local racecards, 10 dates, seven tracks; 850 printed entrants / 803 active after previously audited final scratches) as [multi-track experiment](CAMARO_SPEED_MULTI_TRACK.md). This is a retrospective **reused** sample, not a new independent holdout. Reconstructed 0.2c histories from the original user-provided PDFs using the earlier landscape and portrait program parsers, preserving known history before date cutoff, skipping ambiguous older dates, unknown methods and non-sulky rows; Swedish prize codes only. No verified normal-track comparisons, no authenticated driver/stable or matched start counts. Original engine 0.2c unchanged. Final field scratches retrospectively applied; when exact announcement times are unavailable this is a final-field diagnostic, not a replay of a specific pre-race snapshot. Prior speed bridge values are taken from the previously frozen experiment (estimated on printed fields independent of outcomes); percentiles computed among actual active entrants. National published auto reference from [Örebro experiment](OREBRO_20261227_START_REFERENCE.md), compact front/back rows separately, no reference on volt or staircase. Program slot inference not official slot confirmation.

Six comparisons at unchanged 0.2c weights: baseline; add national start prior only; replace speed feature with frozen bridge C median or best, each with/without start. Unknown feature neutral 50, coverage weight sum; never treat score as win probability. No results used in scores, other than final scratches identifying active field. Snapshot locally frozen before evaluation.

## Results (all 75 races)
Top1/top3 are expected hits under uniformly randomized score ties, not fractional horses; dead heat succeeds if either winner selected. Mean rank and mean reciprocal rank use first actual winner under random tie ordering. Coverage is mean of per-race mean feature coverage, not percent of runners with complete data.

| Variant | Top1 | Top3 | Mean winner rank | MRR | Coverage |
|---|---:|---:|---:|---:|---:|
| Original 0.2c | 20.00% | 50.33% | 4.340 | .4084 | 43.57% |
| + start | 25.33% | 50.22% | 4.373 | .4347 | 50.90% |
| + median speed | 28.00% | 51.00% | 4.247 | .4472 | 58.77% |
| + median speed + start | 25.33% | 55.56% | 4.267 | .4429 | 66.10% |
| + best speed | 24.00% | 48.89% | 4.340 | .4313 | 58.77% |
| + best speed + start | 22.67% | 52.44% | 4.427 | .4192 | 66.10% |
| Uniform active-field expectation | 9.71% | 29.00% | — | — | — |

## Sensitivity to track composition
| Variant | Solvalla top1 (29) | Other tracks top1 (46) | Other tracks top3 |
|---|---:|---:|---:|
| Original | 13.79% | 23.91% | 44.93% |
| + start | 24.14% | 26.09% | 49.28% |
| + median | 34.48% | 23.91% | 44.93% |
| + median + start | 31.03% | 21.74% | 49.28% |
| + best | 41.38% | 13.04% | 44.20% |
| + best + start | 34.48% | 15.22% | 46.38% |

Top1 median improvement disappears entirely outside Solvalla; best speed actually worse outside Solvalla. This is a subgroup sensitivity, not a genuine held-out track experiment. Sparse groups: Åby 4, Bergsåker 3, Bjerke 3. Eskilstuna's 17 races show median 35.29% vs baseline 11.76%; Halmstad's 7 show median 14.29% vs 28.57%. Do not conclude one universally useful method. Uniform other-tracks top1 9.56% / top3 28.46%. 

Paired date-cluster bootstrap (5,000 resamples of the 10 dates, seed 27; descriptive, not confirmatory): difference vs original in top1 for start +5.33 pp, percentile interval [-4.11,14.08] pp; median +8 pp [-4.17,21.92]; median+start +5.33 pp [-5.41,18.42]. Median+start top3 +5.23 pp [-0.46,10.26]. Repeated horses, selected cards, low number of clusters and multiple comparisons limit interpretation; no variant promoted.

## Reproducibility and next gate
[Replay adapter and tie-aware metric implementation](ranking_benchmark_replay.py) is saved as research code. It expects the private local workspace layout with authorized PDFs, `parse_program.py`, 0.2c engine, previously frozen `speed_variants_frozen.json` and prior audited outcome/scratch mapping in `speed_variants_eval.py`; not standalone from GitHub without these inputs. It uses no internet. Raw program/history or per-horse rank records were not committed. Some layout-specific historical prize parsing and inferred positions remain limitations. The next step is a truly untouched chronological sample with deeper authorized histories (especially non-Solvalla); test the existing median+start and baseline candidates there without choosing parameters based on these 75 races, and investigate reliability with pre-race count-aware estimates. No evidence yet warrants replacing original 0.2c in production. Keep system construction deferred.
