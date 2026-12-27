# Camaro Speed — four additional retrospective meetings (2026-12-27)

Research only. No production integration, wagering, changed model weights, raw source records or public data redistribution. This extends the 26 December Solvalla exploratory pilot without tuning its three signal definitions. These are other meetings, but not a pristine holdout: three were previously used for other Camaro research.

## Locked experimental protocol

- Selected printed fields: Jägersro 2026-11-04 races 1–8; Eskilstuna 2026-11-14 races 5–12; Eskilstuna 2026-12-01 races 1–6, 8–10; Halmstad 2026-12-19 races 5–11. PDFs user supplied; SHA256 matches engine/program_catalog.csv. Existing repository parser used for these traditional-layout programs.
- Cutoff event day exclusive; positive age <=90 days; only numeric finishing positions and clean numeric km times (no gallop/disqualification, qualifiers, monté or marked track conditions). Unknown track conditions remain unknown, not verified normal. No odds or market shares.
- Distance bands 1640, 2140, 2640, 3140 m, +/-100 m. Same start method. Direct times within 100 m of target distance unchanged. Otherwise estimate direct band-to-band correction from the median of each other horse's within-horse difference in median km times between those bands, require >=5 distinct bridge horses. Exclude entire target race from correction fitting. Never extrapolate unsupported bands or cross start methods. No explicit track/class correction.
- Max capacity = minimum normalized time; median speed = median normalized time; both require >=2 eligible converted observations. Trend = median of latest two normalized times minus median of earlier ones, >=3 distinct dates; lower is improving. No combined score.
- Rank against printed field, all scores computed before outcomes are used. Missing remains missing. Unique top-one and unambiguous top-three (entire tied group fits within 3); no performance claim from a one-horse field. Primary rank counts reported as reproduction of pilot; >=3 ranked and >=80% printed-field coverage are separately reported diagnostic gates. Union diagnostic includes all ties at third and only signals with >=3 ranked; not a betting system.
- Results: first three meetings' winner numbers and scratched numbers from existing JAGERSRO_RETROSPECTIVE.md, ESKILSTUNA_20261114_RETROSPECTIVE.md, ESKILSTUNA_RETROSPECTIVE.md. 1 Dec also independently checked exact field numbers, winners, scratches against user-provided official result XLSX. Halmstad result cross-check: https://travstat.se/resultat/v75-halmstad-19-dec/ and https://www.travet.se/v75-resultat/ (19 Dec result), race mapping from https://xn--ntcasinot-v2a.net/resultat/v75/2026-12-19-halmstad/. No raw source data committed.

## Results (printed fields, full day denominator)

| Day | Races | Printed | History rows | Converted rows | Best/median scored | Trend scored | Best top1/top3 | Median top1/top3 | Trend top1/top3 | Union hits/selected |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Jägersro 04 Nov | 8 | 84 | 413 | 120 | 40 | 13 | 3/4 | 4/4 | 0/0 | 2/27 |
| Eskilstuna 14 Nov | 8 | 102 | 510 | 303 | 81 | 72 | 0/0 | 1/2 | 1/3 | 4/48 |
| Eskilstuna 01 Dec | 9 | 101 | 486 | 126 | 40 | 18 | 1/2 | 2/2 | 0/0 | 2/24 |
| Halmstad 19 Dec | 7 | 92 | 459 | 142 | 42 | 22 | 0/0 | 0/2 | 0/0 | 3/28 |
| TOTAL | 32 | 379 | 1868 | 691 | 203 | 125 | 4/6 | 7/10 | 1/3 | 11/127 |

Best/median can score 16/32 winners, trend 6/32. At >=3 ranked: best 3 top1 and 4 top3 in 24 races; median 5 and 8 in 24; trend 1 and 3 in 15. At >=80% coverage: best 0 and 0 in 10; median 1 and 3 in 10; trend 1 and 2 in 4. Union uniform random expected hits conditional on actual field and same active selection sizes: 10.8588356088 vs 11 observed; no demonstrated advantage. No uncertainty estimate or superiority claim from this small selected sample.

Only 4 of the requested 10 further meetings have been run. Need six further independently sourced programs and verified outcomes before completing this batch. The three signals remain unchanged research diagnostics, not production features. Retrospective data availability and stable registry identity are not independently validated; full Camaro Speed normalization conditions not met.
