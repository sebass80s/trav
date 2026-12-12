# Miljontrav v0.2 – testprotokoll

Status: förregistrerat förslag, inga historiska resultat ännu.
Syfte: undersöka prognosförmåga utan spelinsatser.

## Data
En rad per häst och lopp. Obligatoriska fält: race_id, horse_id, start_time, snapshot_time, winner, market_share. Spara källa, hämtningstid och ursprungliga observationer separat. Samtliga startande måste ingå. Strykningar hanteras med dokumenterad tidpunkt. Endast information tillgänglig vid prognostid får användas som prediktor. Slutliga resultat används endast som etiketter.

## Modell
Behåll v0.1:s åtta föreslagna vikter som hypotes. Ingen ny viktning innan utvecklingsdata finns. Definiera varje variabels mätning, saknade värden och normalisering innan beräkning. Poäng är inte sannolikheter.

## Test
Kronologiskt separerade pilot-, utvecklings- och valideringsperioder (förslag 20, 100 respektive 50 omgångar). Lås kod och parametrar före validering. Kontrollmodell: marknadens normaliserade streckandelar vid samma tidpunkt. Mät top-1, top-3, log loss och Brier score när kalibrerade sannolikheter finns. Redovisa antal lopp och osäkerhet. Ingen optimering mot valideringsutfall. Historisk manuell v0.1 kan inte återskapas utan risk för efterhandsbias; jämför endast faktiskt sparade prognoser.

## Datatillgång
Historiska förhandssnapshots och tillstånd för eventuell automatiserad insamling är ännu inte verifierade. Inga syntetiska resultat får presenteras som empiriska. Ingen ekonomisk simulering utan verifierade utdelningar och spelregler.
