# Örebro 2026-12-27 — pre-race candidates (not a wager)

Frozen at 2026-12-27 12:10:49 CET, before published V75 start 15:00. User supplied 616873.pdf SHA256 008de204674f58c0f6adac21423f5c6204d9a709545260ebb28f223cf96f2227. Race mapping local races 5–11, 90 printed entrants, 450 displayed history rows; 85 active in published secondary source snapshot (https://www.sverigetravet.se/startlistor/v75-startlista?omgang=29283): scratches V75-1 #5,13; V75-4 #8,12; V75-7 #5. Not independently confirmed against live official ATG at submission; candidates conditional on field. 60 öre row price (https://atg-extern.kb.kundo.se/guide/v75-ar-tillbaka-28-november-2026?category=hast), budget 100 SEK, one participant. No bet submitted, no results consulted, no market input used.

0.2c engine and Camaro C ordinal constructor taken unchanged from shearer/camaro-ab-backtest. New print-layout adapter locally extracted rows, conservatively omitted old month/year dates, non-sulky/invalid finish and undefined method, only supported Swedish prize codes. Date cutoff 90 days exclusive day. Raw data not redistributed. Track conditions unknown unless marked, no verified comparative track, driver, stable or starting-position statistics. Baseline mean feature coverage 44.59%. Experimental replacement uses prior-only pooled direct bridge medians (variant C from CAMARO_SPEED_MULTI_TRACK.md) at existing speed weight 20, no further weights changed. Clean eligible times, prior program history earlier than target; exact-name matching provisional. Today 70/85 scores for experimental speed, mean overall feature coverage 61.06%. No demonstrated predictive advantage. No bank/market data.

## Candidate systems
| Leg | Frozen C original | C with speed | Speed with Iris guard |
|---|---|---|---|
| 1 | 11,2,7 | 11,10,1 | 11 |
| 2 | 11,10 | 11,4 | 11 |
| 3 | 8,13,9 | 13,8,9 | 13,8,9,7 |
| 4 | 10 | 10 | 10,9 |
| 5 | 6,7,9 | 6,1,7 | 6,1 |
| 6 | 11,12,2 | 11,3,10 | 11 |
| 7 | 9 | 6 | 6,12,11,9,7,1,3,8,10,4 |
| Rows / cost | 162 / 97.20 SEK | 162 / 97.20 SEK | 160 / 96.00 SEK |

Iris guard already documented on iris/camaro-spik-rule (scale 8, gap >=2, top-two minimum coverage >=60; no tuning). Its score-gap-aware builder differs from C's ordinal builder, not a pure C row. Speed C would single in both legs 4 and 7; latter gap 1.20, top-two minimum coverage 50, below existing guard. Guard candidate has three qualified singles (legs 1,2,6 with score gaps 10.60,12.77,11.91 and top-two minimum coverage 70); no forced singles. Their starting numbers are all 11, with handicap or back-row implications not represented by the start feature. Broad last-leg selection includes two zero-coverage entrants. Qualification is a heuristic, not validated confidence or win probability. Candidate choice remains explicitly separate from production Camaro C and from any actual wager. Recheck scratches before any submission.
