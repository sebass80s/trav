# Camaro Speed — multi-track coverage and calibration (2026-12-27)

Research only; Camaro C unchanged. Extends [the ten-meeting report](CAMARO_SPEED_TEN_MEETINGS.md). All source records remain private. User-supplied V86 programs contain both tracks, so four more local track cards were available without acquiring data. Existing race definitions, cutoff, corrections, ties and scratch treatment unchanged for baseline; warmblood sample only, not a claim about all racing disciplines.

## Additional local cards, frozen baseline before results

| Date | Track | Races | Printed | History rows | Normalized rows | Best/median scored | Trend scored | Union hits/selected | Uniform expected |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Nov 25 | Åby | 4 | 45 | 225 | 86 | 25 | 15 | 1/18 | 1.6263 |
| Dec 02 | Bergsåker | 3 | 33 | 165 | 25 | 7 | 1 | 0/3 | 0.3750 |
| Dec 09 | Jägersro | 4 | 40 | 200 | 42 | 11 | 6 | 0/7 | 1.0584 |
| Dec 16 | Bjerke | 3 | 33 | 165 | 71 | 22 | 13 | 2/12 | 1.2614 |
| Total | | 14 | 151 | 755 | 224 | 65 | 35 | 3/40 | 4.3211 |

Excluded cold-blood races Bergsåker race 8, Bjerke race 9 from scoring and offset fitting; Bjerke classification based on printed pedigrees. One dead heat: Jägersro race 7; a hit means either winner and uniform expected = 1 - C(N-W,K)/C(N,K), where W is actual winning horses, K selected active, N actual starters. Other races use W=1. All 15 winner numbers/names matched to published results; scratch numbers verified. Retained printed field for score ranks. Same source result URLs as previous ten-meeting report, including both tracks.

## Overall coverage: 75 races, 7 tracks, 850 printed entrants, 4,216 historical rows
| Track | Races | Printed entrants | Baseline best/median scored | Prototype C scored |
|---|---:|---:|---:|---:|
| Solvalla | 29 | 320 | 189 | 256 |
| Eskilstuna | 17 | 203 | 121 | 160 |
| Jägersro | 12 | 124 | 51 | 70 |
| Halmstad | 7 | 92 | 42 | 80 |
| Åby | 4 | 45 | 25 | 31 |
| Bergsåker | 3 | 33 | 7 | 20 |
| Bjerke | 3 | 33 | 22 | 29 |
| Total | 75 | 850 | 457 | 646 |

Primary mutually exclusive reasons for 393 unscored printed entrants:
- 155 had fewer than two clean eligible rows in the 90-day window.
- 175 had at least two clean rows but fewer than two from the target start method.
- 63 had at least two clean same-method rows, but too few convertible distances.
Thus distance normalization alone cannot solve the main coverage problem.

## Research prototypes
A (coverage only): retain existing local corrections; fill unsupported distance pairs from earlier cards only, with at least 5 distinct exact casefolded horse names as bridges, exclude target horses. B: A plus additional earlier-card eligible start histories for exact casefolded printed names (not verified registry IDs), distinct missing dates only, discard conflicting name/date observations from prior pool. C: B plus direct cross-method paired offsets estimated from earlier cards, no interpolation or extrapolation. For all, prior data is available only after card date; re-filter 90 days relative to target; never import future outcomes. Existing local/direct same-method corrections take precedence.

A covered 500/850; B 503/850; C 646/850 vs baseline 457/850. Only 19 added historical rows across 17 entrants from earlier-card exact-name matches, so collecting deeper history from sparse cards alone is insufficient. One conflicting prior name/date observation detected. Name identity provisional and formats vary; actual registry identity needed.

## Retrospective outcome diagnostics (same already-used sample, NOT fresh validation)
| Variant | Best/median scored | Best/median winner race coverage | Best top1/top3 | Median top1/top3 | Trend top1/top3 | Union hits/selected | Uniform expected |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 457/850 | 34/75 | 10/18 | 10/20 | 6/10 | 27/297 | 27.4857 |
| B | 503/850 | 37/75 | 12/20 | 13/22 | 5/12 | 29/328 | 30.3636 |
| C | 646/850 | 49/75 | 13/23 | 13/24 | 5/12 | 33/402 | 36.6313 |

Counts are full-sample race denominators, unique rank-one and unambiguous rank-three; union incorporates third-place ties for signals with >=3 ranks. Winner race coverage means at least one actual winner scored. Despite coverage gains, wider selections explain increased union hits; no predictive advantage demonstrated. No production adoption.

## Exploratory paired-median calibration audit
Fit direct offsets using prior cards from other program tracks only, excluding every horse on the target card from training. Hold out each target horse's available within-horse paired median differences. Compare unadjusted zero-offset absolute error versus estimated offset in seconds/km. Chronology and program venue held out; individual prior historic runs may still originate at target track (actual run venue not used in this calibration). Repeated horses/pairs are not independent; selected sample, class/condition not adjusted.

| Pair type | Paired comparisons | Mean absolute error unadjusted | Adjusted |
|---|---:|---:|---:|
| Distance only | 322 | 1.573 | 1.076 |
| Method only, same distance band | 194 | 0.886 | 0.803 |
| Method and distance | 100 | 2.372 | 1.723 |

Same-method across distance looks more promising than auto/volt conversion alone. Heterogeneity: Jägersro method-only 1.173 -> 1.227 (11 pairs); Bergsåker distance-only 1.288 -> 1.491 (8 pairs). No blanket cross-track generalization claim.

## Implementation and next gate
[camaro_speed_bridge.py](camaro_speed_bridge.py) is a standalone research prototype: synthetic checks passed, and replacing research audit's offset/score functions with the module produced byte-identical frozen variant scores for all 850 entrant records. No raw data or production files changed. Caller must enforce chronology, source filters and identity resolution.

Sportapp exposes program and results pages and official Excel export for start/result lists (https://www.travsport.se/svensk-travsport/om-webbplatsen/aktuella-uppdateringar). On 27 Dec viewed https://sportapp.travsport.se/start in user's browser; website footer explicitly disallows copying published horse-sport information. No automated extraction/downloading there. For systematic deeper histories use authorized exports or a documented data license/permission, without distributing raw source records.

Next gate: independently obtained, authorized complete historical starts with stable horse IDs, distance, method, class, run venue, surface/condition; keep chronological train/validation split and actual run-track holdout (not only program-track). Freeze candidate parameters before fresh outcomes. Evaluate with equal selection size and by track plus uncertainty, not only pooled counts. Do not select weights or promote these prototypes from this reused sample. Prioritize underrepresented tracks (e.g. Axevalla, Bergsåker, Åby, Kalmar, Tingsryd) rather than further Solvalla-only cards. 
