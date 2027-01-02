# Loppstyrd viktning av Camaro och CatBoost

2 januari 2027 · [Plan](CAMARO_RACE_BLEND_PLAN_20270102.md) · [Kod](camaro_race_blend.py) · [Tester](test_camaro_race_blend.py) · [Mått](camaro_race_blend_metrics_20270102.json)

Behåll Bas och de fasta jämförelserna. Loppstyrningen gav inte fler vinnare på första plats. Ingen ny frysning eller ändring av spikar och system. Ingen marknadsinformation.

## Skillnad i topp 1, CatBoost minus Bas i procentenheter

| Loppstyp | 2025 | 2026 | Lopp 2026 |
|---|---:|---:|---:|
| Auto | −0,16 | −0,68 | 2 440 |
| Volt | +1,43 | +1,06 | 1 513 |
| Volt med tillägg | +1,50 | +0,93 | 1 286 |
| Volt utan tillägg | +1,00 | +1,76 | 227 |
| Alla utan tillägg | −0,07 | −0,47 | 2 669 |
| Under 1 900 m | −0,28 | −1,05 | 712 |
| 1 900–2 399 m | +0,20 | +0,14 | 2 955 |
| Minst 2 400 m | +4,51 | +1,04 | 288 |
| Högst 8 hästar | 0,00 | −1,88 | 638 |
| 9–11 | −0,30 | +0,37 | 1 912 |
| Minst 12 | +1,64 | +0,32 | 1 405 |
| Öppen | +1,47 | −0,70 | 1 068 |
| Mellangrupp | 0,00 | +0,87 | 1 832 |
| Tydlig förstahäst | 0,00 | −0,85 | 1 055 |

Bas topppoäng under 25 % respektive minst 40 % definierar öppen och tydlig. Grunddistans är kortaste startdistans i slutligt fält. Tre lopp 2025 och två 2026 hade okänd startmetod. Grupperna överlappar. Ingen grupp hade ett 95-procentigt datumintervall som uteslöt noll båda åren. Volt gav +21 och +16 vinnare, auto −4 och −16,5. En enkel regel med CatBoost bara i volt är därför en hypotes för nya lopp. Den är vald i efterhand och får inte räknas som oberoende test.

## Test på 3 955 lopp juli–27 december 2026

| Modell | Topp 1 % | Topp 3 % | Log loss | Brier | V75 topp 1 |
|---|---:|---:|---:|---:|---:|
| Bas | 34,05 | 68,20 | 1,8427 | 0,7869 | 14/56 |
| CatBoost | 34,03 | 68,07 | 1,8489 | 0,7879 | 18/56 |
| 50 % CatBoost | 34,03 | 68,65 | 1,8328 | 0,7830 | 17/56 |
| 75 % CatBoost | 34,20 | 68,09 | 1,8377 | 0,7843 | 19/56 |
| Fast vikt från 2025 | 34,06 | 68,70 | 1,8326 | 0,7830 | 17/56 |
| Loppstyrd | 33,93 | 68,70 | 1,8327 | 0,7829 | 16/56 |

Den fasta skattningen gav 46,65 % CatBoost. Den loppstyrda varierade mellan 34,48 och 66,35 % med median 43,80 %. Den bytte 420 förstaval mot Bas och tappade 4,5 viktade träffar. Topp 1 mot Bas −0,11 procentenheter (−0,80 till +0,59) och mot 50/50 −0,10 (−0,45 till +0,23). Sannolikhetsfelen sjönk mot Bas men skillnaderna mot 50/50 var små och osäkra. V75 ingår i totalen. Sju av åtta kort låg i december.

## Metod

Viktfunktionen och den fasta kontrollen skattades med log loss på 3 953 lopp juli–27 december 2025 enligt planen. Grundmodellerna använder sex föregående hela träningsmånader och historik från januari 2025. Detta ger längre historik 2026. Redan granskade perioder, slutliga startfält, härledd startmetod och namn som provisoriska identiteter. Återanvända privata månadsprognoser. Alla fyra mått för Bas, CatBoost, 50/50 och 75 % CatBoost verifierade inom 1e-10 mot [föregående jämförelse](CAMARO_BLEND2Y_20270102.md) för 2026 totalt, juli–november, december och V75.

JSON anger topp 1, topp 3, log loss och Brier. Lika rank och delade segrar viktas. changes jämför första maximipositionen mot Bas. weights anger min, median och max för CatBoosts andel. Gruppmåtten följer ordningen Bas, CatBoost. Intervall bygger på 3 000 parade datumomdragningar utan korrigering för flera analyser.

I separat research-kopia med samma beroenden och heatpatch som i [trädtestet](CAMARO_BOOST_20270102.md) används följande.

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 python camaro_race_blend.py "$Y25" "$Y26" > "$P/race_blend.json"
python -m unittest discover -p 'test_camaro*.py'
```
