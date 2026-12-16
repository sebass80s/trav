# Exploratory pooled speed audit
2026-12-16. Baseline 0.2c and all weights unchanged. Compare the earlier direct
pairwise speed audit to a single-card pooled reference: eligible historical
starts follow existing 90-day speed_audit filters; exact track, actual distance
and start method groups. Equal weight per reference horse (median), exclude
target itself, require five other horses, two matched historical times per
target and at least three reference-scored horses in each current field. No
target race outcomes used. Name matching limited to a single card, repeated
names rejected; not verified registry identities. All selected entrants are
printed, not verified starters.

This is exploratory, not a population-wide track correction. Reference horses
are a selected sample, class/pace/season are not adjusted, absent condition
marking does not prove a normal track, and the historical cards are not verified
pre-race snapshots. Thresholds chosen before running this diagnostic, not fitted.
No scores written to archive, no model change or betting output. Five new
synthetic tests; three known cards used as regression fixtures, not a holdout.

## Verified results
CI [49812882454](https://github.com/sebass80s/trav/actions/runs/49812882454): all 81 tests passed.
Real regression [49812882506](https://github.com/sebass80s/trav/actions/runs/49812882506): successful, unchanged baseline 25 races / 287 printed entrants / 1327 normalized histories / 45.22648% weighted coverage.
Jagersro 616769: pairwise 6 scored, pooled 0 (5 reference-scored before within-field minimum), 73 eligible times / 28 matched.
Eskilstuna 616788: pairwise 54, pooled 55, 214 eligible / 165 matched.
Eskilstuna 616824: pairwise 7, pooled 5 (8 reference-scored), 88 eligible / 37 matched.
Total pairwise 67/287, pooled 60/287. No superiority established, no replacement of baseline. A larger independently sourced historical reference is needed. No new historical dates, no market observations, no data artifacts published. Next: investigate verified source export fields and stable driver/horse identifiers, then assess count denominators before adding driver/start/stable features.
