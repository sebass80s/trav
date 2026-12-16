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
