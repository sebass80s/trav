# Camaro — Iris export audit, 2026-12-27

## Provenance and safe handling
User supplied Arkiv.zip (100 official Svensk Travsport Excel result files) for private analysis. User earlier reported permission for own use. No web scraping or market data. The ZIP also contained 100 macOS resource forks; these are not results. Decode non-UTF8 ZIP member names from CP437 back to UTF-8 where valid, normalize NFC, flatten only validated XLSX basenames, and exclude __MACOSX/._ metadata. Reconstruct from the original private archive and the earlier two private result exports using research/travsport_results_import.py. Do not publish the raw exports or derived row-level data.

99 of 100 archive workbooks parsed successfully. Axevalla 2 December 2026 was explicitly cancelled: all eight ordinary races lacked starters and were marked "loppet inställt" (some individual horses had separate scratch reasons). The strict importer correctly rejected it; exclude that specific verified cancelled day, not all errors. No changes were made to the importer. Archive alone: 891 completed races, 9,817 entry rows, 9,287 active. The archive overlaps the earlier Eskilstuna 1 December workbook; exact deduplication by date/track/race/number succeeded, ignoring only source hash. Earlier Solvalla 26 December adds one day. The merged data remain private (scratch iris_results_private.jsonl; rebuild if scratch unavailable). Source archive remains in the user's saved files.

## Merged dataset
- 100 unique completed track-days, 903 ordinary races, 26 tracks, 2026-08-01 to 2026-12-26.
- 9,955 entries: 9,420 active, 535 scratched.
- 8,496 active numeric km times (90.2%); range 69.9–102.5 seconds/km, mixed breeds/disciplines.
- 9,332 known gallop status (99.1%); 1,928 known gallop marks. This is raw code-based status, not a calibrated probability. Unknowns stay unknown.
- 5,802 auto and 3,618 volt active entries by inferred race method; inference not verified pre-race metadata.
- 157 qualifier/premiere sections and 529 rows excluded, count before deduplication.
- 5,578 distinct exact active horse name strings (not verified horse IDs), 2,939 seen only once. 2 races have tied first place; account for this in metrics.
- Tracks: Arvika, Axevalla, Bergsåker, Boden, Bollnäs, Dannero, Eskilstuna, Färjestad, Gävle, Hagmyren, Halmstad, Jägersro, Kalmar, Lindesberg, Mantorp, Romme, Rättvik, Skellefteå, Solvalla, Solänget, Umåker, Visby, Åby, Årjäng, Örebro, Östersund.

## Strict chronological coverage
Group active rows by date. For each date evaluate prior observations using exact horse_name_raw from strictly earlier dates, then append all current-day rows to history. A clean time requires numeric km_seconds and gallop is False. No same-day data used.

| Month | Active | >=1 prior clean time | >=2 prior clean times |
|---|---:|---:|---:|
| Aug | 1035 | 0 | 0 |
| Sep | 1654 | 206 | 2 |
| Oct | 1797 | 543 | 62 |
| Nov | 2034 | 881 | 184 |
| Dec | 2900 | 1606 | 615 |
| Total | 9420 | 3236 | 863 |

Prior start at all: 3,842/9,420. Prior clean time: 34.4%; >=2 prior clean times: 9.2%. Same inferred start method and distance within 200 m: 1,488/9,420 (15.8%); this is a retrospective coverage diagnostic, not a verified pre-race feature. Winners with prior clean time: 311 of 905 winner entries. December prior clean time coverage is 55.4%; >=2 is 21.2%.

## Consequences
The diversity target (15+ tracks) is achieved; 1,000 completed ordinary races is 97 away. The bigger bottleneck is longitudinal coverage and validated horse identity, not number of venues. Prefer additional contiguous days across tracks, especially pre-August history and gaps August–December; deepen repeated horse coverage. Obtain permitted pre-race start lists/horse IDs and class, breed, discipline, declared method/distance and scratches with timestamps. The result exports alone cannot distinguish cold-blooded, warm-blooded or monté, or provide verified IDs or pre-race class context. Do not compare raw km times across unlike race types and do not treat result-only reconstruction as a live backtest. The existing ranking-first model and spike selection are unchanged. No model improvement claimed. Next: frozen chronological holdout with prior-only features, matched baseline, out-of-track analysis and coverage accounting; do not tune against the final test sample. No odds or public pick percentages enter Camaro ranking.
