# Complete result count adapter (2026-12-16)

Official export availability: https://www.travsport.se/svensk-travsport/om-webbplatsen/aktuella-uppdateringar
(2025-09-17 describes whole-day or single-race Excel exports).
https://www.travsport.se/sport/statistik/arsstatistik
Official clarification on actual slots after scratches:
https://fraga.travsport.se/org/svensk-travsport/d/hur-fungerar-sparlottningen/

New offline `engine/result_counts.py` builds count objects from normalized
result JSON, not from selected last-five histories. No raw export schema verified
yet; this is our internal schema, not a claim about official column names.
Input: scope="swedish_sulky_results", complete=true, source, from, through,
covered_dates (every calendar date including no-racing days), races.
Each race: id, date, discipline="sulky", method, distance, staircase,
declared_actual_starters, entries. Each entry: number, actual_spot,
handicap, horse_id, driver_id, trainer_id, winner boolean.
Entries must contain actual starters only, including nonfinishers, not scratches.
One winner required; dead heats require separate handling.
Date coverage and complete fields must be independently checked against the
source calendar/results; manifest declarations alone are not verification.
No missing identities guessed, no names/abbreviations matched automatically.
365-day driver and start reference, 30-day trainer window, all ending the
day before cutoff. National scope, start strata match the existing engine;
not causal correction for field size, track, class or horse quality.
Thresholds remain engine's 20/50/20 starts respectively.
`python engine/result_counts.py results.json counts.json --as-of YYYY-MM-DD`
creates a new local file; no network or publication.
`attach(target, reference)` joins explicit registry IDs, and start reference
only where slot_basis="verified_actual_or_projected". Caller must verify
this declaration. Printed slots alone are insufficient. No baseline changes.
Six synthetic tests, including integration with calculate(). Real source
acquisition and export-column mapping still required. No historical calibration.
