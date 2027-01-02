# Camaro 2Y och CatBoost – 2 januari 2027

[Plan](CAMARO_BLEND2Y_PLAN_20270102.md) · [Kod](camaro_blend2y.py) · [Test](test_camaro_blend2y.py) · [Mått](camaro_blend2y_metrics_20270102.json)

Behåll Bas som referens och den befintliga spikregeln. Följ 50/50 för sannolikheter och 75 % CatBoost för vinnarrankning separat på nya lopp. Ingen frysning eller systemändring. Inga streck eller odds användes.

## Vinnare först

| Andel CatBoost | Topp 1 juli–nov % | Dec % | Totalt % | Topp 3 totalt % | Log loss | Brier | V75 topp 1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 % | 34,09 | 33,70 | 34,05 | 68,20 | 1,8427 | 0,7869 | 14/56 |
| 25 % | 33,68 | 33,91 | 33,70 | 68,39 | 1,8341 | 0,7838 | 14/56 |
| 50 % | 33,91 | 35,00 | 34,03 | 68,65 | 1,8328 | 0,7830 | 17/56 |
| 75 % | 33,92 | 36,30 | 34,20 | 68,09 | 1,8377 | 0,7843 | 19/56 |
| 100 % | 33,59 | 37,39 | 34,03 | 68,07 | 1,8489 | 0,7879 | 18/56 |

75 % CatBoost bytte 701 förstaval. Netto −6 vinnare juli–november och +12 i december. Total skillnad +0,15 procentenheter (95 % datumintervall −0,74 till +1,08). Sju av åtta V75 ligger i december och ingår redan i totalsiffrorna. På V85 låg både Bas och 75 % CatBoost på 60 av 232.

50/50 hade lägst sannolikhetsfel bland dessa fem. Log loss mot Bas −0,00991 (−0,01547 till −0,00438), Brier −0,00385 (−0,00590 till −0,00184). Skillnaden i topp tre har ett intervall som omfattar noll.

## Samsyn

I 2 951 lopp med samma förstahäst vann den i 37,56 %. I 1 004 övriga lopp vann Bas val i 23,71 % och CatBoosts val i 23,66 %. Bas hade högre topppoäng i genomsnitt när modellerna var överens. Inom fem procentenheters intervall av Bas poäng var träffskillnaden +5,97 procentenheter (2,48 till 9,50). Efter avdrag för respektive prognos var skillnaden +5,86 (2,28 till 9,42). Motsvarande justerade skillnad var +4,18 juli–november och +17,90 i december. Viktning enligt planen, endast band med båda grupperna bidrar. Andra skillnader mellan loppen kan kvarstå.

## Spikval efter rankning

| Andel CatBoost eller regel | Båda rätt V75 av 8 | Båda rätt V85 av 29 |
|---|---:|---:|
| Bas | 2 | 6 |
| 25 % | 2 | 5 |
| 50 % | 2 | 5 |
| 75 % | 1 | 5 |
| 100 % | 2 | 2 |
| Bas med förtur för samsyn | 2 | 5 |

Två högsta förstahästar per variant. Förtur inom tre procentenheter ändrade bara ett par per spelform. Större träffandel på alla eniga förstahästar räcker därför inte för en ny spikregel. Valfri vinnare vid dött lopp räknas för spikar. Ingen analys av utdelning eller insats.

## Reproduktion

Återanvända privata månadsprognoser enligt [trädtestet](CAMARO_BOOST_20270102.md). 3 495 lopp juli–november och 460 till 27 december 2026. Båda ändpunkternas fyra mått kontrollerade inom 1e-10 per period och på V75. Bas spikträffar verifierade mot föregående körning. Historiska slutliga startfält, härledd startmetod och namn som provisoriska identiteter. Redan undersökta perioder, ingen oberoende bekräftelse. Intervall med 3 000 datumomdragningar utan korrigering för flera försök.

I separat research-kopia med samma beroenden och heatpatch som vid trädtestet körs följande.

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 python camaro_blend2y.py "$Y25" "$Y26" > "$P/blend2y.json"
python -m unittest discover -p 'test_camaro*.py'
```

JSON visar topp 1, topp 3, log loss och Brier. Delade segrar viktas i rankningen. groups och bands anger oeniga följt av eniga med antal, Bas träffar, Bas förväntade och CatBoosts träffar. matched visar skillnad inom band före och efter avdrag för prognos. singles visar första rätt, andra rätt, båda rätt och bytta par mot Bas.
