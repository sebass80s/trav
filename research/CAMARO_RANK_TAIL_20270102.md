# Camaro 2Y Bas – vinnarna på plats 5–10

2 januari 2027. [Analys](camaro_rank_tail.py) · [Test](test_camaro_rank_tail.py) · [Aggregerade resultat](camaro_rank_tail_metrics_20270102.json) · [Bas](CAMARO_2Y_20270102.md)

Behåll alla frysta modeller. En generell uppvärdering av plats 5–10 går emot underlaget. Nästa hypotes är om kombinationen högt kusk- och tränarvärde tillför något utöver de separata värden som redan ingår. Testa först på hela fält och mät topp 1, topp 3 och sannolikhetsfel. Ingen ny regel för garderingar.

## Vart tog segrarna vägen?

| Rang | Utfall juli–nov | Förväntat | Utfall 1–27 dec | Förväntat |
|---|---:|---:|---:|---:|
| 1 | 1 191,5 | 1 209,0 | 155 | 151,9 |
| 2–4 | 1 562,5 | 1 446,8 | 212 | 194,2 |
| 5–10 | 698,5 | 793,0 | 91 | 107,3 |
| 11 och lägre | 42,5 | 46,1 | 2 | 6,5 |

Delade vinster viktas. Förväntat är summan av Bas sannolikheter. Plats 2–4 vann oftare än väntat i båda perioderna. Det talar för att testa kalibrering separat från rankning. En ändrad sannolikhet behöver inte ändra förstavalet.

## Jämförelse inom samma placering

På 18 972 starter juli–november jämfördes 17 indikatorer på plats 5–10. För varje exakt rankplats beräknades skillnaden i genomsnittlig segerandel minus prognos mellan grupperna. Vikten för varje rank är n0 × n1 / (n0 + n1). Positiv skillnad kan uppstå även om båda grupperna överskattats. 3 000 omdragningar av datum inom period. Gemensamma ungefärliga 95-procentsintervall bygger på största absoluta standardiserade avvikelse över 17 jämförelser. Intervallen omfattar inte tidigare modellval eller efterföljande korsningar.

| Indikator | Skillnad juli–nov i procentenheter | Gemensamt intervall | December, 2 490 starter |
|---|---:|---:|---:|
| Kusk topp tre | +1,62 | +0,34 till +2,90 | +0,43 |
| Tränare topp tre | +1,24 | −0,07 till +2,56 | +2,66 |
| Tillägg i voltstart | −0,81 | −1,61 till −0,01 | −0,57 |
| Färre än fyra tidigare starter | −0,04 | −1,37 till +1,28 | +1,59 |
| Kuskbyte | −0,16 | −0,93 till +0,61 | +0,13 |

Ingen indikator klarade den gemensamma kontrollen i båda perioderna. Kusk och tränare mäts var för sig med tidigare parvisa placeringsutfall mot hästarnas Elo-förväntan, dämpat med 20 observationer. Topp tre avser värdet i detta fält med delad rang, minst tre olika värden krävs. Detta kan också fånga stall och hästmaterial.

## Efterföljande kontroll av överlapp

| Topp tre i fältet | Starter juli–nov | Utfall / väntat | Starter dec | Utfall / väntat |
|---|---:|---:|---:|---:|
| Ingen | 13 190 | 382,5 / 497,8 | 1 748 | 49,5 / 68,0 |
| Bara tränare | 1 977 | 100,5 / 107,0 | 247 | 18 / 13,8 |
| Bara kusk | 2 627 | 127 / 117,9 | 323 | 11,5 / 14,9 |
| Båda | 1 178 | 88,5 / 70,4 | 172 | 12 / 10,7 |

Korsningen är beskrivande och visar inte att det finns en statistisk samspelseffekt. Inom voltlopp med tillägg överskattades tilläggshästar båda perioderna (92,5 mot 133,5 och 14,5 mot 20,2). Även grunddistansen överskattades i december (9 mot 12,8).

I lopp med känd galoppstatus hos förstahästen galopperade den i 29,9 % respektive 24,2 % när vinnaren rankats 5–10, mot 17,7 % respektive 18,3 % i övriga lopp. Efterhandsuppgift med mekaniskt samband med utfallet, ingen indata eller kausal förklaring.

## Reproduktion

Sex hela föregående månader per testmånad. Samtliga fyra basmått verifierade inom 1e-10 på privat 2Y-matris. Historiska slutliga fält, härledd startmetod, provisoriska namn och granskade heat som i Bas. Inga marknadsdata. Alla lopp i urvalet, ingen separat V75-validering. December har granskats tidigare.

I separat kopia av research med camaro_reviewed_heats.patch applicerad en gång via patch -p1 körs python camaro_rank_tail.py med privata årsfilernas sökvägar i ordning 2025 och 2026. JSON visar antal, viktade segrar och väntade segrar för ranks, people, volt och groups. Grupperna anges utan respektive med indikator. bands följer första tabellen utan antalskolumn. leader_gait anger känt underlag och galopper för vinnarrang 5–10 respektive övriga.
