# Official result XLSX export pilot (2026-12-16)

User-provided Resultlista - ESKILSTUNA TISDAG 1 DECEMBER 2026.xlsx,
SHA256 73d231e368d9837a428d7435286096433b51e4c1976a778f4b3ae5f830b7b602.
Inspected workbook directly: one Sheet1, A1:K132, shared-string cells.
10 numbered races (one monté, confirmed in earlier racecard research), 113
numbered entries, 106 actual starters, 7 scratches. Two qualifying sections
with 6 additional rows. Selected ordinary sulky races 1–6,8–10: 101
declared entries, 95 actual starters, 6 scratches. Winner numbers and
scratch counts agree with prior retrospective documentation on all 9 races.
Odds and place odds are blank shared strings, not zeros or market observations.
Actual slots and distances present for active runners, driver/trainer/horse
labels but no registry IDs. No verified date/track metadata inside sheet;
explicit event identity required. Race method, discipline, nominal distance,
staircase must come from verified program or other metadata, not guesses.
No source export URL obtained yet.

New engine/result_xlsx.py reads the observed shared-string XLSX layout,
retains raw names, times and odds, separates scratched and qualifier rows,
and offers a strict field-number audit against parsed programs. Name
mismatches are reported, not automatically reconciled. Does not manufacture
identities or declare national completeness. Source rows kept outside repo.
No model change or new calibration. Synthetic tests included; real workbook
was inspected locally, not uploaded to CI. A second local XML-based reader independently confirmed 106 starters, seven scratches, 10 numbered races, two qualifier blocks and all nine known sulky winners. Fixed the repository adapter's erroneous zero sentinels to actual empty strings; added an unplaced-versus-scratched regression test. The second local reader is not a byte-for-byte run of the repository module. Next: verify repository adapter on the original workbook and exact PDF linkage, then identify the export request.
