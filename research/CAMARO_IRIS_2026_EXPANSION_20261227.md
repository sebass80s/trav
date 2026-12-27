# Camaro — Iris 2026 expansion (2026-12-27)

## Import audit
Iris delivered eight more private ZIP archives, Camaro_Arkiv_02.zip–09.zip, with 746 XLSX files (7×100 +46). Combined with Arkiv.zip (100) and two prior XLSX: 848 inputs, one exact byte duplicate (Solvalla Dec 26), one semantic duplicate, no conflicting days or unresolved file errors. Use the private source archives, never publish raw or horse-level derived data. Rebuild:
```
python research/iris_batch_ingest.py Arkiv.zip Camaro_Arkiv_*.zip --extra <earlier-eskilstuna.xlsx> <earlier-solvalla.xlsx> --root <private-extraction-dir> --out <private-output.jsonl> --audit <private-audit.json>
python research/iris_rank_replay.py <private-output.jsonl>
```
Earlier extras are duplicates in the archive series; they are optional. The parser now excludes only explicit cancelled races with no starter rows. Four wholly cancelled ordinary race days: Axevalla Dec 2, Boden Jan 6, Umåker Mar 5, Dannero Jun 7. Gävle Feb 26 had four completed and four cancelled races. Total 33 cancelled races, 353 entries excluded. Gävle Jul 31 race 3 has unresolved placement code r0; quarantine that race (12 entries), not the remaining 10 completed races. 1,279 qualifier/premiere sections and 4,835 rows excluded. All 9,955 prior imported entries are retained unchanged except source hashes.

Final: **842 completed track-days, 7,500 ordinary races, 35 tracks, 82,943 entries, 78,506 active starts, 4,437 scratched, 69,763 numeric km times, 77,439 known gallop status, 16,835 gallop marks, 78,489 inferred method.** January 1–December 27, 2026. 10,413 distinct exact active name strings, median seven starts, 6,608 with at least five starts, 3,513 with at least ten. Not verified horse IDs. This is coverage of exports, not a claim of complete national calendar.

### Strict chronology coverage in December
Prior same exact horse-name strings from strictly earlier dates, all active entries (coverage diagnostic, raw start metadata proxy). Clean = numeric km time and gallop=False. Comparable = same inferred method and <=200 m distance difference, not verified breed/discipline/class. The expanded December field has 4,834 active entries vs 2,900 previously.

| Metric | Old archive | Expanded |
|---|---:|---:|
| >=1 prior start | 1,892/2,900 (65.2%) | 4,683/4,834 (96.9%) |
| >=5 prior starts | 3/2,900 (0.1%) | 3,836/4,834 (79.4%) |
| >=2 prior clean times | 615/2,900 (21.2%) | 4,255/4,834 (88.0%) |
| >=2 prior comparable clean times | 151/2,900 (5.2%) | 2,812/4,834 (58.2%) |

Replay excludes ambiguous name histories from the first observed same-day name duplication; 171 name strings flagged over the full year. Coverage table above is raw exact-name linkage and may overstate identity reliability.

## Frozen previous research model (unchanged feature definitions)
Same conditional-softmax variants, ridge 5, train Oct–Nov (1,294 races), holdout Dec 1–27 (460 races, 27 dates, 17 tracks); Jan–Sep history warmup, update histories strictly after each date. Original December results already inspected, so this is an expanded retrospective replay, NOT fresh confirmatory validation. Three prefix-invariance checks passed. Model has final active fields and result-inferred method and spots; no market features, no verified discipline/breed/class; not the production Camaro engine.

| Variant | Top1 | Top3 | Log loss | Brier |
|---|---:|---:|---:|---:|
| Uniform | 9.94% | 29.82% | 2.3314 | 0.8973 |
| Form | 22.23% | 52.55% | 2.1460 | 0.8548 |
| Form + relative speed | 22.26% | 54.62% | 2.0864 | 0.8462 |
| Form + matched raw speed | 21.47% | 51.70% | 2.1069 | 0.8515 |
| Form + both speed measures | 21.90% | 54.90% | 2.0660 | 0.8445 |
| Form + gallop | 22.97% | 54.52% | 2.1293 | 0.8525 |
| Form + spot | 23.80% | 56.52% | 2.1322 | 0.8502 |
| All features | 25.00% | 57.72% | 2.0365 | 0.8353 |

All vs form: top1 +2.77 pp, descriptive paired date-bootstrap 95% CI -2.17 to +7.64 pp; log loss -0.1095, CI -0.1358 to -0.0798. Both speeds vs form: log loss -0.0800, CI -0.1145 to -0.0423, top1 -0.33 pp, CI -4.37 to +3.84. Speed improves probability quality, not proven first-place ranking. Gallop and spot independently modest; spot-only log loss interval includes zero. Leave each test track out of parameter estimation, retaining prior horse history: form top1/top3/logloss 22.45%/52.77%/2.1458; all 25.22%/58.15%/2.0368. Excluding Solvalla (410 races), form 22.9%/2.148 top1/logloss vs all 25.6%/2.030. Auto (289): both speeds 23.6% vs form 22.1%; volt (171): both speeds 19.0% vs form 22.5% and relative speed 25.2%. Raw mixed-type speed and handicap interpretation needs further research; do not choose variants based on these already-inspected splits alone.

### Matched 282 original December races
Exact date/track/race and active number/name/winner labels match all 282 old races. Compare same models using old vs expanded archive and training; both increased prior histories and larger Oct–Nov fitting sample contribute (not a single-factor isolation).
| Variant | Old top1/top3/log loss | Expanded top1/top3/log loss |
|---|---|---|
| Form | 15.36% / 39.89% / 2.2864 | 19.95% / 50.01% / 2.1405 |
| Form + both speeds | 16.61% / 40.44% / 2.2566 | 20.30% / 53.19% / 2.0517 |
| All features | 17.14% / 42.26% / 2.2475 | 23.76% / 58.51% / 2.0279 |

## Decision and next work
Target >=500 unique days and >=50,000 starters exceeded, raw coverage >=50% with two comparable clean times achieved. A substantial matched retrospective improvement and portable probability-quality gain; no claim of profit, production model improvement or independent validation. Keep ranking-first and production weights unchanged. December is not an untouched holdout. Next: verify permanent horse identity, class/breed/discipline, documented pre-race context; improve recent speed features (method/length matched), recency, horse-specific speed relative to competition, and calibration, compare on a fresh genuinely pre-race holdout and against actual Camaro baseline before promotion; spike selection second. No odds or public pick percentages as ranking inputs.
