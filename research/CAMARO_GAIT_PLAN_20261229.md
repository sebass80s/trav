# Individuell fart och galopprisk | Plan 29 december

Utgångspunkt c06a794. Ingen ändring av frysta modeller eller första framtidstest. Separat undersökning på samma rullande utvecklingsmånader september–november. December används enbart för diagnostik. Ingen marknadsinformation.

1. Jämför galopp vid känd status mot träningsandel och utjämnad individuell andel. Logistisk regression med metod, spår, tillägg, kuskbyte, aktuell och metodspecifik historik. Pröva även samband med historisk fart. Brier och log loss per start. Inga okända statusar kodas som felfria.
2. Pröva om omräknad näst snabbaste tid, stabilitet, upprepning och trend inom 120 dagar tillför något utöver converted. Relatera fart till dagens fält. Inga observationer från samma dag i historiken.
3. Separat och gemensamt tillskott av fartprofil och skattad risk till converted med villkorad softmax. Träningsraders risk skattas från tidigare månader. Jämför även all_extended. Samma lopp och träningsperioder. Bedöm topp 1 och 3, log loss, Brier och parade datumintervall. Redovisa också utan Solvalla. Ingen ny frysning eller ändrad spikregel utifrån återanvända månader.
