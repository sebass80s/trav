# Import normalization and result source exploration

2026-12-16. Preserve original source text. Normalize case/whitespace and only
a known trailing program asterisk for result label comparison. Preserve internal
punctuation, diacritics and country suffixes. Scratch annotations are handled
only on scratched entries. Unknown discrepancies remain explicit; matching
names are not verified registry IDs. Add positive and negative regression cases
before broadening rules.

Confirmed workflow 49837098114: 9/9 fields, 101 printed entrants, matched
number/name fingerprints. Engine run 49837097987: 91 tests passed.
This does not independently validate actual distances, slots or registry IDs.

Svensk Travsport's updates page confirms XLSX export, but its request URL
remains unknown. Third-party public repository EqulipseSE/TRAV documents
ATG racinginfo calendar/day and games endpoints. This is not official API
documentation or proof of permission, historical completeness or availability.
Probe only one known date and at most one matching finished V64 game,
no authentication or bypass, no retry on denial, no raw data in logs or repo.
Inspect structure and missing fields only. Final market shares are not
timestamp-aligned pre-race snapshots. Do not fit or change weights.
