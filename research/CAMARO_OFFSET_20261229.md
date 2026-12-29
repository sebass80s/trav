# Camaro | 20 meter, kalibrering och andrahästar

**Beslut 29 december 2026.** Behåll ordinarie rankning och båda frysta modellerna inför det första framtidstestet. Förskjutningen gav bättre poäng för tilläggsgruppen men få extra förstahästar och ibland färre. Ingen automatisk växling till tvåan. Inga spik- eller systemändringar.

[Plan](CAMARO_OFFSET_PLAN_20261229.md) · [Tidigare felanalys](CAMARO_ERRORS_20261229.md) · [Kod](camaro_offset.py) · [Aggregerade resultat](camaro_offset_metrics_20261229.json)

## Metod

Primärmodell här är 6p_soft, sex månaders softmax med fartprofil. Tvåmånadersreferenserna converted och extended använder tidigare rullande träning samt frysta parametrar i december. Alla poäng före justering reproducerades exakt för alla tre modeller och fyra testmånader med den privata sparade variabelmatrisen. Ingen marknadsinformation. Resultatlistornas slutliga startfält, metod härledd från resultat och personuppgifter är retrospektiva proxyuppgifter. Typ av lopp och klass saknas. Hypotesen kommer från granskning av samma period inklusive december. Datumgränserna gäller träningen, de gör inte undersökningen till ett blindtest.

För varje månad från juli skapades prognoser tränade enbart på tidigare månader. För september användes juli–augustis prognoser och utfall till att skatta en separat korrigering, sedan flyttades fönstret fram en månad. Endast volt med två aktiva distanser som skiljer exakt 20 meter får korrektionen. För tilläggshästar multipliceras den relativa poängen med exp(d) och hela fältet normaliseras igen. d skattas genom att minimera log loss med straff 5d²/2. Poängförhållanden inom samma distans är oförändrade. Auto, okänd metod, lika distans och längre tillägg lämnas exakt som tidigare.

Separat kalibrering höjer alla poäng till en gemensam positiv exponent och normaliserar per lopp. Exponenten är invers temperatur, skattad på samma tidigare prognoser mot log loss, separat med och utan tilläggskorrigering. Positiv exponent bevarar ordningen. Lägre är bättre för log loss, Brier och ECE. ECE här är den viktade absoluta skillnaden mellan topppoäng och träff i tio lika breda intervall. Den påverkas av gruppindelning och urval.

## 1. Hur mycket ändras för tilläggshästarna?

Avvikelse är modellens sammanlagda poäng för tilläggshästarna minus deras vinnarandel, i procentenheter. Tabellen gäller 6p_soft. Byten räknas för förstahästen.

| Månad | Tidigare 20 m-lopp | Testlopp 20 m | d | Före | Efter | Byten | Netto rätt |
|---|---:|---:|---:|---:|---:|---:|---:|
| Sep | 392 | 179 | −0,328 | +12,14 | +5,90 | 23 | 0 |
| Okt | 375 | 159 | −0,335 | +10,97 | +4,74 | 18 | +1 |
| Nov | 338 | 122 | −0,577 | +4,14 | −6,88 | 26 | +1 |
| Dec | 281 | 112 | −0,388 | +10,65 | +3,26 | 16 | +1 |

På 460 utvecklingslopp gick överskattningen från 9,61 till 2,11 procentenheter. November korrigerades för långt. Topp 1 gick från 29,89 till 30,33 %. Av 67 byten gav 18 vinst, 16 förlust och 33 oförändrat utfall. Skillnaden i topp 1 var +0,43 procentenheter med parat 95-procentigt intervall −2,01 till +2,86. Log loss gick från 1,9204 till 1,9020 (skillnadsintervall −0,0347 till −0,0010). December gav sex förbättringar och fem försämringar.

| Modell | Gruppfel sep–nov före → efter | Netto topp 1 | Gruppfel dec före → efter | Netto topp 1 |
|---|---:|---:|---:|---:|
| 6p_soft | 9,61 → 2,11 | +2 | 10,65 → 3,26 | +1 |
| converted | 7,40 → 1,05 | +1 | 9,41 → 4,26 | −3 |
| extended | 7,68 → 1,30 | −2 | 9,79 → 4,54 | +3 |

## 2. Kalibrering över samtliga lopp

| 6p_soft, 2 014 lopp | Topp 1 | Topp 3 | Log loss | Brier | ECE |
|---|---:|---:|---:|---:|---:|
| Ursprunglig | 32,55 % | 66,46 % | 1,87664 | 0,79293 | 2,15 % |
| Tillägg | 32,65 % | 66,73 % | 1,87242 | 0,79132 | 1,91 % |
| Temperatur | 32,55 % | 66,46 % | 1,87587 | 0,79304 | 2,44 % |
| Båda | 32,65 % | 66,73 % | 1,87180 | 0,79140 | 1,96 % |

Ensam temperatur gav något lägre log loss men försämrade Brier och ECE. Vid minst 60 % topppoäng gick urvalet från 81 lopp med 48 rätt (59,3 % mot 70,1 % poäng) till 90 med 52 rätt (57,8 % mot 70,4 %). Olika urval. I december gav båda korrigeringarna 155 av 460 rätt mot 154 före, log loss 1,84343 mot 1,85230 och ECE 6,03 mot 5,02 %. Ingen grund för högre tilltro till stora topppoäng.

## 3. När vann den ursprungliga tvåan?

Viktade vinster vid dött lopp. Tilläggsraderna är delmängder av gapraderna. Endast ursprunglig 6p_soft och inga delade rankplatser bland de två främsta i materialet.

| Villkor | Lopp sep–nov | Ettan vann | Tvåan vann | Lopp dec | Ettan vann | Tvåan vann |
|---|---:|---:|---:|---:|---:|---:|
| Alla | 2 014 | 655,5 | 397 | 460 | 154 | 102 |
| Gap under 5 procentenheter | 651 | 142 | 146,5 | 152 | 45 | 35 |
| Gap 5 till under 15 | 692 | 211 | 140 | 167 | 47 | 38 |
| Gap minst 15 | 671 | 302,5 | 110,5 | 141 | 62 | 29 |
| Ettan +20 m, tvåan grund | 106 | 24 | 30 | 26 | 7 | 10 |
| Ettan grund, tvåan +20 m | 113 | 49 | 16 | 25 | 11 | 4 |

Litet gap ensamt gav omvänd tendens i december. När ettan stod på tillägg och tvåan på grunddistansen vann tvåan oftare i båda perioder. Urvalet är litet och har redan använts för att utveckla hypotesen. Vid denna konstellation hamnade tvåan före ettan i 37 av 67 utvecklingslopp och 10 av 21 decemberlopp där båda hade olika positiva placeringar. En sådan jämförelse utesluter oplacerade och diskvalificerade och är selekterad. Totalt var motsvarande siffror 513 av 1 290 och 126 av 326.

I 413 utvecklingslopp där ettan faktiskt galopperade vann tvåan 114 gånger och ettan 18. Detta är information efter start. Det ger ingen direkt växlingsregel.

## Reproduktion

Från research med privat historik enligt tidigare rapport. Utelämna --december för endast utvecklingsperioden.

```bash
python camaro_offset.py "$HISTORY" --december
python -m unittest test_camaro_offset test_camaro_errors test_camaro_windows test_camaro_individual test_camaro_capacity test_camaro_capacity_shadow
```

25 tester passerade. Intervallen bygger på 3 000 parade omdragningar av hela datum, utan omträning eller korrigering för flera försök. I JSON avser ci i ordning topp 1, topp 3, log loss och Brier jämfört med basmodellen. back_excess avser alltid enbart 20-metersloppen. Ingen separat evidens för V75 eller lönsamhet.
