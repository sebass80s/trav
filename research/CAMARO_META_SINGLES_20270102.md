# Camaro 2Y – separat spikmodell, 2 januari 2027

[Plan](CAMARO_META_SINGLES_PLAN_20270102.md) · [Kod](camaro_meta_singles.py) · [Tester](test_camaro_meta_singles.py) · [Mått](camaro_meta_singles_metrics_20270102.json)

Behåll nuvarande regel. Välj de två förstahästar som har högst vinstpoäng i omgången. Den separata modellen förbättrade inte andelen omgångar med två rätt på verifierade kort. Ingen ändring av frysta modeller, hästrankning eller system. Inga streck eller odds användes.

## Båda spikarna rätt

| Urval | Bas | Poäng och marginal | Även risk och stabilitet | Även samsyn |
|---|---:|---:|---:|---:|
| V75, 8 | 2 | 2 | 2 | 2 |
| V85, 29 | 6 | 6 | 6 | 6 |
| Konstruerade juli–nov, 344 | 67 | 71 | 71 | 70 |
| Konstruerade december, 41 | 8 | 8 | 9 | 9 |

## Bas och full modell

| Urval | Första rätt | Enskilda spikar rätt | Bytt första | Bytt par | Vunna / tappade dubbelträffar |
|---|---:|---:|---:|---:|---:|
| V75 | 3 → 3 | 7 → 6 | 2 | 1 | 0 / 0 |
| V85 | 15 → 15 | 24 → 23 | 10 | 8 | 1 / 1 |
| Konstruerade juli–nov | 163 → 162 | 312 → 320 | 47 | 95 | 14 / 11 |
| Konstruerade december | 20 → 21 | 31 → 32 | 1 | 8 | 2 / 1 |

Första spiken kunde bytas fritt. Ett rent ordningsbyte påverkar inte paret. I de 385 konstruerade omgångarna fick full modell 79 dubbelträffar mot 75 för Bas och 80 utan samsyn. Skillnad för full modell mot Bas var +0,87 procentenheter juli–november (95 % datumintervall −1,75 till +3,64) och +2,44 i december (−5,41 till +10,26). Inget säkert lyft. Dessa omgångar är de första sju giltiga loppen per bana och datum utanför de verifierade korten och kan ha annan karaktär. Litet V75-underlag och redan granskad historik. Axevalla 31 december ingår inte.

## Metod

Varje lopp bidrar med en kandidat från 2Y Bas. Prognoser april–december 2026 byggs från januari med högst sex tidigare träningsmånader och historik från 2025. Spikmodellen tränas sedan på de tre föregående månadernas kandidater (2 014–2 229 lopp per träning). Målet är att förstahästen vinner, även vid delad seger. Logistisk regression med C=1, standardisering enbart på träningsdata. De två högsta skattningarna väljs. Lika poäng avgörs med Bas och därefter avdelningsordning.

Variabler i viktordning i JSON följer kolumnordningen i koden. De är vinstpoäng, avstånd till tvåan, utökad galopprisk, dämpad spridning i upp till fem senaste normaliserade placeringar, historiktäckning upp till fyra starter och antal andra modeller med samma förstahäst (direkt logistisk och Volt). Kontrollerna använder de två respektive fem första variablerna. Samsyn gav inget tydligt mervärde. Modellerna delar historik och är inte oberoende.

Privat 2Y-matris med slutliga fält, härledd startmetod och namn som provisoriska identiteter. Vinstpoäng, marginal och risk matchade tidigare körning inom 1e-10 för alla 3 955 testlopp, även träffutfallen stämde. Vinnarnas startnummer och Bas-resultat per urval kontrollerades. JSON visar antal och för konstruerade omgångar även parade datumintervall med 3 000 omdragningar för första träff, båda rätt och antal träffar per kort jämfört med Bas.

Kör i separat research-kopia med camaro_reviewed_heats.patch applicerad en gång via patch -p1.

```bash
OPENBLAS_NUM_THREADS=1 python camaro_meta_singles.py "$Y25" "$Y26" > "$P/meta_singles.json"
python -m unittest discover -p 'test_camaro*.py'
```
