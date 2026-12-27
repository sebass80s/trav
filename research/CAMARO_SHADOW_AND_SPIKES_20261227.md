# Camaro — spike confidence and prospective shadow protocol (2026-12-27)

Status: frozen ranking research candidate, separate spike confidence research, no production or market inputs. See CAMARO_LONGITUDINAL_20261227.md. December is already inspected: all December numbers are retrospective diagnostics, not confirmatory evidence. No profit estimate or live bet.

## Spike confidence experiment
Do not change any horse rank. Use longitudinal all_extended ranker, same 2-month rolling fits: Sep (fit July–Aug), Oct (Aug–Sep), Nov (Sep–Oct), Dec (Oct–Nov). Meta-training on 1,425 Sep/Oct out-of-fold races; decision on 589 November races. The ranker family itself was selected from development Sep–Nov, therefore even these confidence comparisons are exploratory.

Compare fixed top relative softmax score, top-minus-runner-up gap, ridge-logistic recalibration (top score, log ratio, normalized entropy, field size), and additional risk/meta features (prior coverage, recent gallop, days since start, reliability, Elo, personnel residual/coverage). Fit logistic regression with ridge 10 and train-only standardization. Exact tied rank-one scores are not candidates.
Groups = ordinary completed track-days with at least seven races and at least two eligible candidates. One or two best candidates per eligible day at identical coverage. Not actual V75 race mappings. Fractional winner mass in dead heats. No stakes. Select on November one-candidate precision; ties favor simpler rule. Learned variants would be refit on Sep–Nov for December.

| Rule | November 1 candidate (63 days) | November 2 candidates (126 selections) |
|---|---:|---:|
| **Top score** | **42.86%** | 38.10% |
| Gap | 39.68% | 37.30% |
| Recalibration | 42.86% | 38.89% |
| Risk/meta | 39.68% | 39.68% |

Decision: top score wins selection tie on simplicity. No added gallop penalty, minimum margin, or learned spike rule. Two-candidate choice not independently optimized. No forced spike where ties/missing field make ranking unsafe.
December diagnostic, 48 eligible track-days:
- Top score (all_extended): one-candidate precision 47.92% (23/48), two precision 46.88% (45/96), both correct 25.00% (12/48 days).
- Gap: one 45.83%, two 40.63%, both 18.75%.
- Prior research ranker + same top-score rule: one 41.67% (20/48), two 41.67% (40/96), both 16.67% (8/48). These are small-sample and different selected races; no claim of improvement in actual V75 tickets. Rank-1 binary log-loss for the top-score rule across all eligible-day races was 0.6006 new vs 0.5379 old, with different rank-one target events; do not compare this as calibration proof. The new relative scores must not be interpreted as validated win probabilities.

`python research/camaro_spike_research.py <private-2026.jsonl>` reproduces rule selection and new-ranker metrics. Prior-ranker comparison used identical feature prep and grouping with baseline coefficients. Results aggregate only.

## Prospective shadow comparison
Previous all-feature research baseline and longitudinal research candidate frozen in:
- research/camaro_shadow_baseline_frozen.json
- research/camaro_longitudinal_frozen.json

**Previous research baseline is not production Camaro 0.2c.** Keep production separate; when available save its independently captured ranks for comparison too. No changes to production code/weights.
1. Capture declared official pre-race card (date >=2026-12-28) before first race; use exact raw horse names, declared start method/spot/distance, driver/trainer, explicit scratches. Card schema in research/camaro_longitudinal_score.py. Validate the timing and field; metadata must come from genuine pre-race source, not a result export.
2. Run `python research/camaro_shadow.py lock <private-history.jsonl> <private-card.json> research/camaro_shadow_baseline_frozen.json research/camaro_longitudinal_frozen.json <new-private-lock.json>`.
3. Both models consume prior-date history only; output ordered ranks and highest-score spike candidates. Lock checks capture <= wall-clock lock < first start, saves timestamp and SHA256 hashes of card, prior history, params and rank record; exclusive file create refuses overwrite. Keep private lock in persistent private storage before results. Hash provides integrity check, not an external trusted timestamp/signature; do not claim cryptographic time provenance. Capture actual start list and publish/retain lock privately before racing.
4. After official results: `python research/camaro_shadow.py evaluate <private-lock.json> <private-result-rows.jsonl> <new-private-evaluation.json>`. It verifies digest and timestamps, matches current active horse number and exact name, restricts to race/date/track, reports changed/missing fields as excluded, and does not replace excluded candidates. Record attrition separately; complete-case comparison may be biased by scratch changes. Metrics top1/top3/logloss/Brier, top two nominated candidate hits; compare across multiple independent future cards before changing weights.
5. Freeze whole workflow; do not tune on incoming rounds. No budget or stake implied; no automatic wagering. If no qualifying nomination or uncertain identities/metadata, abstain.

Synthetic tests passed: valid lock/evaluation, exact field match, missing entrant excluded, tampered digest rejected, late lock rejected. Prior chronology checks passed in ranker. Actual prospective evaluation not yet run.
