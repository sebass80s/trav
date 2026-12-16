# Halmstad 2026-12-19 – prospektiv datapilot
Bearbetning 2026-12-16. Källa: https://sulkysport.se/wp-content/uploads/2026/12/19v75.pdf (båda sidorna, visuellt och via webbens textextraktion).
Manuell transkribering till temporär körmiljö; direkt PDF-nedladdning misslyckades på DNS. Rådata publiceras inte i det publika repot; tillstånd till återpublicering har inte verifierats. Transkribering är inte oberoende dubbelgranskad.

## Verklig körning i Python
92 hästar, 276 tryckta prestationsrader, 272 ordinarie travstarter (3 monté, 1 kval exkluderade). 79 segrar, 157 topp-3, 35 galoppmarkeringar, 15 diskvalifikationer i ordinarie travstarter. Rader kan avse samma historiska lopp för flera hästar.
Efter 90-dagarsgräns: 245 rader. 83 hästar har minst två aktuella ordinarie starter; 55 har minst en jämförbar tid och 18 minst två.
| Avd | Hästar | Form/galopp n>=2 | Tid n>=1 | Tid n>=2 | Aktuella starter |
|---|---:|---:|---:|---:|---:|
|1|12|12|10|1|34|
|2|15|13|5|3|41|
|3|11|11|11|6|31|
|4|15|11|8|2|34|
|5|12|11|5|0|33|
|6|12|11|9|6|32|
|7|15|14|7|0|40|
|Totalt|92|83|55|18|245|

## Operationalisering
pilot_features.py kördes lokalt med fyra syntetiska kontroller (inklusive framtidsdatum, gammal historik och flyttalsavrundning) efter korrigering av ett flyttalsrelaterat testfel.
Form: placeringspoäng 100/75/60/40/25 för plats 1–5, 0 annars; exponentiell tidsvikt med 30 dagars halveringstid. Minst två starter inom 90 dagar. Gait reliability: observerad andel starter utan g-markering, minst två aktuella starter. Små stickprov, ingen kalibrerad galopprisk. Preliminära rubriker, inte empiriskt optimerade.
Tid: manuellt markerade tider inom 100 m från nominell loppdistans, samma startmetod, utan g/n, monté, kval eller DQ. Median av tider i sekunder över en minut. Ingen ban- eller klassjustering. Ingen modellpoäng för fart ännu.

## Tidigare möten
Matchning på bana, datum och loppnummer inom varje aktuell avdelning, senaste 90 dagar, ordinarie trav. 16 gemensamma historiska lopp, 20 parvisa möten räknat med multiplicitet, 30 olika hästar. Exempel V75-1: nr 5 och 8 var etta respektive tvåa i Åby lopp 9 den 10 december. V75-7: nr 7, 9 och 15 deltog i Åby lopp 9 den 25 november (4, 0, 1). 0 = oplacerad, inte exakt slutplacering. Ingen generell motståndspoäng ännu.

## Slutsats
Två delvariabler med sammanlagd modellvikt 30% kan beräknas för 83 hästar. Det är inte en full modell. Fart, motstånd, kusk, startspår, distanspreferens och stallform saknar fortfarande tillräckligt operationaliserade underlag. Ingen viktändring, ingen validerad prognos, inga nya spel eller ekonomiska simuleringar. Uppgifter från andra källor som avviker från programmet har inte blandats in. Strykningar ej verifierade.
