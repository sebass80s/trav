# Historical source investigation — 2026-12-16

Baseline unchanged. No new historical dates, no paid services and no new raw
data committed. CI 49813478039 passed all 87 tests for result_counts.py.

## Official exports
https://www.travsport.se/svensk-travsport/om-webbplatsen/aktuella-uppdateringar
describes Excel result/startlist exports. The Sportapp results route is publicly
indexed, e.g. https://sportapp.travsport.se/race/raceday/ts616477/results/all .
Direct attempt to open https://sportapp.travsport.se/race/raceday/ts616788/results/all
in the browsing environment failed. No actual Excel workbook or export URL
obtained. Do not invent column names or endpoint. Request one whole-day Excel
results export, preferably for the already known Eskilstuna 2026-11-14 card;
if that day is unavailable use another completed Swedish race day. Inspect
sheets, headers, horse/driver/trainer IDs, scratches, actual slots, distance,
race type and all starter counts. Then implement the mapping with a real test.

## Official Race Data API examples
https://github.com/Troperty/racedata-node-samples (master, index.js)
documents simulator and authenticated production WebSocket connection. No free
historical access established. Do not use the simulator token in production.
https://github.com/Troperty/sportdata-xml/tree/c82bf651185f63acc96b91d7f6c2a9a34d081a1b
contains public sample schemas and XML.

Inspected xml/RaceResult-1.xml (Git blob 1951b9bfa2ecdf52d29716332a7a5dfe4b775e33):
2019-11-05, Solanget race 1, 12 entries, one winner, no scratched flags,
no DQ/DNF flags, postPosition 1 appears twice. This demonstrates that spot alone
does not identify a starter in volt races; distance/handicap is required.
Result schema includes horse ID, startNr, postPosition, placeInfo, kmTime,
trackState, race result release flag, shoe/sulky fields; does not provide
driver/trainer identity or nominal distance in this sample. The supplied
RacingCardRace-1.xml and RacingCardRace-2.xml describe race 4, not race 1.
No valid joined sample is available in these inspected files. Do not fabricate
a join or assert complete denominators from these examples.
A RaceFinishedTrot JSON sample is merely a notification, not result rows.

## Alternative sources
https://harnessracingapi.com/pricing advertises a no-card free key for yesterday's
results only (100 calls/day), archive costs money (USD79/month or EUR70.99/month
displayed). Terms https://harnessracingapi.com/terms restrict bulk republication
and rebuilding their database. No key created, no subscription, no data fetched.
Other GitHub collectors use ATG's unofficial API; a code license does not grant
rights to underlying data. No verified freely licensed complete archive found.
The official Excel export remains the next practical test; without sample data
more speculative adapters would not advance empirical model coverage.
