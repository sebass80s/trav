# Camaro Speed — ten further retrospective meetings (2026-12-27)

Research only. Completes the requested ten-meeting extension of the exploratory 26 December pilot; that initial pilot is NOT counted here. No rule tuning, production integration, wagering or raw source redistribution. Prior report: [four meetings](CAMARO_SPEED_FOUR_MEETINGS.md).

## Protocol and sample
The earlier report defines the locked three signals, 90-day cutoff, same-method distance adjustment, >=5 bridge horses excluding the target race, missing-score and tie policies. All retained unchanged. Six additional user-supplied Solvalla PDFs use a different print layout; a separate parser extracts the up-to-five printed historical starts with the same eligibility conditions. Selected V86 races are the four local Solvalla fields (races 7–10, divisions 2/4/6/8); V75 local races 5–11, V65 local races 2–7. Other-track V86 fields not claimed. Historical date year inferred from program year for these November/December cards; only dates in the 90-day pre-race window count. All 29 selected race numbers and contiguous printed entrant numbers checked, all 29 winner numbers and names matched against external results after scores were frozen. Printed capacity in some headings exceeds actual printed field; printed entrants define denominator. Scratches remain in primary ranking; random benchmark uses actual starter counts.

## Six additional meetings
| Date | Races | Printed | History rows | Normalized rows | Best/median scored | Trend scored | Best top1/top3 | Median top1/top3 | Trend top1/top3 | Union hits/selected |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Nov 25 | 4 | 46 | 230 | 88 | 26 | 15 | 1/3 | 0/2 | 1/1 | 3/15 |
| Nov 28 | 7 | 85 | 425 | 152 | 42 | 28 | 2/2 | 2/2 | 0/1 | 2/27 |
| Dec 02 | 4 | 45 | 220 | 83 | 24 | 12 | 0/1 | 0/1 | 1/1 | 2/19 |
| Dec 04 | 6 | 63 | 313 | 134 | 40 | 25 | 1/2 | 0/1 | 2/2 | 3/29 |
| Dec 09 | 4 | 40 | 200 | 85 | 27 | 17 | 1/1 | 0/1 | 0/0 | 1/18 |
| Dec 16 | 4 | 41 | 205 | 93 | 30 | 16 | 1/1 | 0/1 | 1/1 | 2/22 |
| Six-meeting total | 29 | 320 | 1593 | 635 | 189 | 113 | 6/10 | 2/8 | 5/6 | 13/130 |
| Previous four | 32 | 379 | 1868 | 691 | 203 | 125 | 4/6 | 7/10 | 1/3 | 11/127 |
| **Ten-meeting total** | **61** | **699** | **3461** | **1326** | **392** | **238** | **10/16** | **9/18** | **6/9** | **24/257** |

Six-meeting winner coverage: best/median 15/29, trend 11/29. Ten-meeting winner coverage 31/61 and 17/61 respectively. Best/median scored 56.1% of printed entrants and trend 34.0%. Unique top-one and unambiguous top-three as in prior report. Union includes cutoff ties, so its counts do not equal individual top-three totals.

Union uniform random expected hits conditional on actual starter field and same active selection sizes: six new meetings 12.3058441558 vs 13 observed; previous four 10.8588356088 vs 11 observed; combined 23.1646797646 vs 24 observed. This is a deliberately weak, non-market benchmark, not profitability, a real betting system or evidence of predictive superiority.

## Coverage diagnostics (ten meetings)
| Signal | >=3 ranked races | top1/top3 | >=80% printed coverage races | top1/top3 |
|---|---:|---:|---:|---:|
| Best | 50 | 9/14 | 17 | 1/3 |
| Median | 50 | 7/16 | 17 | 2/5 |
| Trend | 37 | 5/8 | 4 | 1/2 |

## Results checks
Sources for the six new meetings (results only; no odds used by scores):
- Nov 25: https://www.sverigetravet.se/v86-resultat/v86-resultat-onsdag-25-november-2026-solvalla ; https://v86resultat.se/resultat/2026-11-25/
- Nov 28: https://travstat.se/resultat/v75-solvalla-28-nov/ ; https://www.sverigetravet.se/v75-resultat/v75-resultat-lordag-28-november-2026-solvalla
- Dec 02: https://www.sverigetravet.se/v86-resultat/v86-resultat-onsdag-2-december-2026-solvalla-bergsaker ; https://v86resultat.se/resultat/2026-12-02/
- Dec 04: https://www.sverigetravet.se/v65-resultat/v65-resultat-fredag-4-december-2026-solvalla ; https://www.gratistravtips.se/solvalla/2026-12-04/v65
- Dec 09: https://www.gratistravtips.se/v86/resultat/v86-resultat-jagersro-solvalla-onsdag-9-december-2026 ; https://v86resultat.se/resultat/2026-12-09/ (dead heat outside local Solvalla sample)
- Dec 16: https://www.sverigetravet.se/v86-resultat/v86-resultat-onsdag-16-december-2026-bjerke ; https://v86resultat.se/resultat/2026-12-16/

## Decision
Do not promote the signals into Camaro production or choose new weights from this sample. Insufficient coverage is the central observed issue: best/median cannot score 30 of 61 winners. Example: Fine Manners' program histories include older starts outside the window. Need licensed/authorized deeper historical start data, date and stable horse identity, track conditions, class/start method/distance and validated corrections before repeating a fresh chronological test. The sample is selected, three earlier meetings overlap prior Camaro research, six new meetings all Solvalla, and multiple repeated horses occur; it is not an independent random sample. No claims of profitability or statistical superiority. Future changes require a separate validation set. No source data committed.
