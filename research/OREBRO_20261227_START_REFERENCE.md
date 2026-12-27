# Örebro 2026-12-27 — experimental start reference update

Frozen 12:16:10 CET, before published 15:00 start. Follow-up to [prior candidates](OREBRO_20261227_PRE_RACE.md); not a wager. Same card, same 85 active entries in published secondary snapshot and 100 SEK cap (60 öre/row). Rechecked secondary scratch listing: no change (V75-1 #5,13; V75-4 #8,12; V75-7 #5). No official final confirmation. No results or market input used.

## Method
Activate existing 10% start feature only in ordinary warmblood autostart, using historical distance-group-specific winner rates per start as an ordinal reference. Rank rates against active field via engine.percentiles and combine unchanged 0.2c weights with previously frozen speed-bridge median features. This is a separate experimental proxy, not the engine's verified matched-count contract. Do not invent per-slot counts or imply a causal effect. National reference:
https://www.travsport.se/arkiv/nyheter/2023/juli/travdatabasen-del-3-startspar-vid-autostart (distance-specific published figure, 2013–April 2023, 33,958 ordinary warmblood auto races overall).
Local comparison for medium/sprint:
https://www.travkoll.se/Nyheter/View/29627/lonande_spela_storfavoriter_pa_orebro?intPage=3 (2024, ordinary autostart excluding staircase, monte and cold-blood, since 2018; limited local counts, sprint 199 races presented, no verified per-slot denominators).
National long-distance reference used in both variants because local long-distance data is sparse. For current scratch scenario, infer compacted starting slots separately within front 1–8 and rear 9–12; never move rear horses to front (see https://www.travskola.se/contentassets/03407a35a69149ab9af1cbb89a94ba83/digitala-ponnylicensboken.pdf for illustrative rule; actual current official positions still require confirmation). In V75-7 scratched #5 implies #6 assumed slot 5. V75-1 and V75-3 volt/tillägg remain neutral and missing: no compatible reference. Start feature adds coverage for 57/85 entrants; mean coverage 61.06% -> 67.76%.

## Results
Ordinal C with national-only start reference: 162 rows 97.20 SEK, selections 11,10,1 / 11,4 / 13,8,9 / 10 / 6,1,7 / 11,3,2 / 6.
Ordinal C with local-first reference: 162 rows 97.20 SEK, same except leg 6 third selection #10 instead of #2.
Iris guard unchanged settings (scale 8, minimum score gap 2, top-two minimum coverage 60):
| Leg | National-only guard | Local-first guard |
|---|---|---|
| 1 | 11 | 11 |
| 2 | 4,11 | 11 |
| 3 | 7,8,9,13,14 | 7,8,9,13 |
| 4 | 1,3,4,5,6,7,9,10 | 5,6,9,10 |
| 5 | 6 | 6 |
| 6 | 3,11 | 11 |
| 7 | 6 | 1,3,4,6,7,8,9,10,11,12 |
| Cost | 160 rows / 96 SEK | 160 rows / 96 SEK |

National-only is the conservative reference preference based on much larger official historical sample and unavailable local per-slot denominators; local-first is a sensitivity scenario, not independently validated. National guard singles legs 1/5/7, gaps +10.60/+10.79/+9.61; smallest top-two coverage 70/80/60 respectively. Local-first guard singles 1/2/5/6. Both qualify under existing heuristic, no forced singles; both keep #11 atop legs 2/6 but margins narrow after introducing start reference. Divergent selections are evidence of sensitivity, not a basis for a claim that one wins more often. National guard replaces prior proposed guard candidate, not confirmed wager. Candidate selections and earlier reports preserved. No new weights, no odds, no market share, no permanent production model change. No raw source data distributed. Check scratches and actual slots before any submission. Future work: obtain matched counts by distance, venue, start method, handicap and staircase with explicit denominators, chronological testing, calibration and stability across tracks. 
