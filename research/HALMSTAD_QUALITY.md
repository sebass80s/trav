# Halmstad pilot: kvalitet, klassproxy och känslighet
2026-12-16. Prospektiv forskningsanalys, utan nya spel.
Källor: https://sulkysport.se/wp-content/uploads/2026/12/19v75.pdf och https://sulkysport.se/lopp/halmstad-2026-12-19/ . PDF:s båda sidor återgranskade visuellt.

## Kontroll
276 transkriberade placeringsrader jämfördes med de tre senaste placeringarna i den digitala formraden, efter omvänd ordning och borttagning av g/m-suffix. 274 exakt lika (99,3 %). Två avvikelser i avd 6 nr 4: PDF plats 8 respektive 10, webb 0 respektive 0. Alla ger noll enligt formrubriken. Samma utgivare: inte oberoende validering. Galopp, datum och tider är inte fullständigt korsgranskade.

## Klassproxy
Förstapris i tusen SEK transkriberades från varje tryckt rad, "-" kvarstår som saknat. Filtrering som i pilot_features.py (90 dagar, ordinarie sulkylopp). Aktuellt förstapris per avdelning: 125,125,135,75,125,150,135.
| Avd | Hästar | Aktuella starter | Kända förstapriser | Hästar med minst 2 prisuppgifter | Hästar med minst 1 start på minst aktuellt förstapris | Därav minst 1 topp-3 på denna prisnivå |
|---|---:|---:|---:|---:|---:|---:|
|1|12|34|27|10|6|3|
|2|15|41|41|13|3|0|
|3|11|31|31|11|4|1|
|4|15|34|34|11|1|0|
|5|12|33|31|10|1|0|
|6|12|32|30|10|4|0|
|7|15|40|39|14|2|0|
|Totalt|92|245|233|79|21|4|

35 historiska loppnycklar (datum, bana, loppnummer) med flera kända förstapriser i hela materialet var internt konsistenta efter korrigering av transkriberade prisuppgifter. Inte en fullständig kontroll av loppnycklar.
Lokalt kördes fem syntetiska tester för klassvariablerna; samtliga passerade. Separat körning av känslighetsberäkning nedan. Repo-versionen kombinerar funktionerna; den exakta kombinerade filen har ännu inte körts.
92 unika rader sammanfogades i lokal CSV; 79 har form och minst två prisuppgifter, 17 har dessutom minst två jämförbara tider.

## Känslighet
83 hästar har minst 2 aktuella starter. Form beräknades för 15, 30 och 60 dagars halveringstid. Median av max-min inom häst 5,80 poäng, maximum 27,94; 22 hästar >10 poäng och 8 >20 poäng. Val av halveringstid är betydelsefullt. Ingen optimering mot framtida utfall.
55 av 83 saknar g-markering i de 2–3 aktuella starterna; detta ska inte tolkas som noll galopprisk.
## Begränsningar
Förstapris mäter prisnivå, inte faktisk motståndarkvalitet; skillnader mellan länder, loppvillkor och startmetoder kvarstår. Ingen ny viktning eller fullständig hästrankning. Ingen automatiserad hämtning, ingen validerad prognos. Rådata återpubliceras inte i offentligt repo. Manuell transkribering; fullständig oberoende kontroll saknas.
