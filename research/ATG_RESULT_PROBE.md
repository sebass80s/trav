# ATG result probe (2026-12-16)

Run 49839976288 succeeded: a single calendar query and one finished V64 game,
Eskilstuna 2026-12-01, races 4–9, 69 printed starts. Horse and driver objects
contain ID fields; horse.trainer exists, trainer ID coverage not yet verified.
Results and pool objects present. The third-party description is not an
official schema contract. Historical embedded statistics must not be used as
pre-race features without as-of verification.

Next validation: compare five ordinary sulky races against prior official
XLSX/manual results. Exclude race 7 (monté). Check printed counts, scratches,
winner, ID presence and integer market-share sum; do not infer market snapshot
time, identity equivalence across sources, actual slots or national coverage.
No raw response persisted. No weight change. Single-day probe does not
establish permission for automated bulk retrieval.

Cross-check run 49842127128 passed five sulky races, 57 printed and 54 active,
all three source ID fields present on all 54, winner/scratches/counts match.
Engine run 49842127046 passed 94 tests. Active share totals 10000, 9997,
9010, 9976, 10000. No pre-race timestamp verified. The new result-only
adapter namespaces IDs, excludes embedded statistics, retains raw slots
and outcome fields, and audits full and active market sums separately.
No automatic rescaling of unexplained deficits. Explicit race selection
is required; this adapter alone cannot identify sulky versus monté.
Real integration rerun pending. No new historical data committed.

Run 49843082703 confirmed normalization on 54 actual starts; slot and distance fields present for all (semantic verification still pending). Market deficit in race 6 is exactly 990 units on scratches, race 8 exactly 24; full totals consistent with integer rounding on all five. No verified market timestamp. Run 49843082683 passed 98 tests.
Extend result-only adapter to V64/V75/V85/V86, use explicit event date and track to disambiguate multi-track games, reject duplicate race numbers within selected track. Added synthetic V85 and multi-track regressions. Bounded V85 pilot on 2026-11-14: compare 8 races and 99 actual starts to existing retrospective results, not a new independent holdout. No bulk collection; V75/V86 real schemas unverified. No change to model features or weights.

V85 pilot run 49845663784 passed all eight races and 99 actual starts; slot and distance fields present for every actual starter; market totals consistent with rounding including scratches. Cumulative cross-checks: 13 races, 153 actual starts. Run 49845663836 passed 100 tests. Next bounded V86 probe 2026-11-04 Jägersro races 5–8, expected 42 actual starts from previously documented retrospective. Check track count and explicit track selection. These are source validation cases, not independent predictive validation. No historical feature or weight change.

V86 run 49846056166 passed, two tracks in the game and all four selected Jägersro races / 42 actual starts matched. Cumulative 17 races, 195 actual starts. Local archive module now merges normalized results with source provenance and chronological partitions; conflicting observations or race IDs are rejected, rather than silently resolved. The partition labels earlier/later are descriptive, not calibration train/test. Bounded three-event in-memory CI audit (six requests, no raw persistence) and synthetic duplicate/conflict tests added. Real archive audit pending. No new races collected and no bulk ingestion authorization assumed.

Archive run 49849527534 passed: 17 races, 195 actual starts on three dates, all 17 injected duplicates removed. Run 49849527243 passed 105 tests. Added research-only rolling horse/driver/trainer observation counts (90/365/30 calendar days), strict day-before cutoff and chronological overlap audit. These are selected-sample counts, never complete national denominators or usable engine features. Target-day identities are retrospective, not independently confirmed pre-race. Audit checks repeat-observation coverage and duplicate invariance; no raw output persisted. Actual start-slot semantics and nationwide coverage remain unverified. No new races acquired or weight changes. Real integration rerun pending.

Rolling count run 49850243132 passed; 109 tests passed in 49850243101. On Nov 14 prior observed horse/driver/trainer coverage 1/23/15 of 99; Dec 1 0/20/15 of 54. Nobody reached 20 observations. New bounded collector centralizes calendar/game selection, caches duplicate requests, limits to eight requests with spacing and no retries, and requires explicit discipline-reviewed selections for normalization. Four additional Saturdays selected for inventory only, not outcome-based selection; no inferred race discipline or raw persistence. New run pending. No mass collection or model weight change.

Inventory run 49850907688 reached three dates (24 races): Bjerke 2026-10-31 82 actual starts (Norway, separate scope); Bergsåker 2026-11-07 101; Jägersro 2026-11-21 92. These counts derive from reported fields minus scratches, not independently verified outcomes. Nov 28 failed unique-game assumption; zero versus multiple candidates not established. 112 tests passed in 49850907568. Added explicit calendar-validated game IDs, candidate enumeration, country code and automatic starter totals, validation of scratches, and bounded diagnostic for Nov 28 plus known Dec 1 monté control. No inferred discipline or new archive records. No model changes.

Calendar diagnostic 49853920520: no matching completed V85 ID on Nov 28; skip rather than infer. Dec 1 known monté race reported sport "monté"; ordinary sulky race sport "trot", Swedish track country SE, start methods "auto"/"volte". Run 49853920176 passed 114 tests. Source-classified selection now rejects unknown or conflicting discipline, non-Swedish/unknown country and unknown start method. New bounded four-date sample adds Bergsåker Nov 7 and Jägersro Nov 21 (16 races, 193 reported actual starts) alongside two known controls. Expected 29 races and 346 starts. This is structural source validation only for the new dates, not independent outcome validation, complete population counts or pre-race features. Sample in memory only, eight requests, no raw persistence. New run pending.

Four-date run 49854778849 passed 29 races/346 actual starts; 116 tests passed in 49854778728. New PDF+ATG retrospective backtest workflow uses the three already supplied/checksummed PDFs, calculates all scores before requesting outcomes, enforces exact entrant numbers and conservative normalized names plus matching race conditions, and excludes scratches only after scoring. It reports aggregate ranking metrics only. 17 previously cross-checked races / 195 actual starts expected. Unknown labels stop evaluation; no prospective claim, market comparison or calibration. New test run pending. No new historical data committed.

First backtest run 49855150238 prepared 202 declared entrant scores, then rejected 22 cross-source labels (12 Jägersro, 3 Eskilstuna Nov 14, 7 Eskilstuna Dec 1). No aggregate performance computed. 119 unit tests passed in 49855149991. Added aggregate-only mismatch diagnostics: suffixes, punctuation, whitespace, diacritics and edit character classes; these are investigative hypotheses, not accepted name matching rules. The separate diagnostic workflow leaves original strict join intact. No raw names or results logged, no weight changes. Pending diagnostic execution.

Diagnostic run 49855526151 passed: all 22 mismatches are terminal country-code patterns, 13 also containing a preceding asterisk. Unit run 49855526928 passed 121 tests. Earlier schema probe 49839976288 confirms ATG horse.nationality is an available (sometimes absent) field. Added strict label matching for terminal two-letter country suffix only when the exact remaining name matches and ATG nationality is the same explicit two-letter code; optional preceding program asterisk. Missing/different/unknown country or any other name difference rejects evaluation. No country-code aliases inferred. Added unit tests and triggered original backtest. Real nationality value encoding and full join still pending. Codex will work separately on historical PDF sourcing, not merged here.

Full backtest run 49860687184 passed: all 202 declared labels matched (22 with verified country suffixes), 195 actual starts, 17 races, top-one credit 2, mean winner percentile 0.49959664518488045. Unit run 49860687280 passed 123 tests. Fixed exploratory diagnostics now calculate uniform, baseline, each single feature and each leave-one-out variant before requesting outcomes. Same active field and winner comparison; missing features remain neutral, remaining weights unchanged. No tuning on this small previously inspected sample and no predictive claims. Historical PDF cutoff availability and aligned market remain unverified. Codex historical PDF acquisition work remains separate. New workflow execution pending.
