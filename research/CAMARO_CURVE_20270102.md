# Individuell fartkurva – 2 januari 2027

[Plan](CAMARO_CURVE_PLAN_20270102.md) · [Kod](camaro_curve.py) · [Tester](test_camaro_curve.py) · [Mått](camaro_curve_metrics_20270102.json)

Behåll Bas. Ingen bonus eller bestraffning för stigande fart efter svaga placeringar. Inga ändrade frysningar, spikar eller system. Ingen marknadsinformation.

## Vinnarrankning

| Modell | 2025 etta | 2026 etta | 2026 topp tre | 2026 log loss | V75 etta |
|---|---:|---:|---:|---:|---:|
| Bas | 33,95 % | 34,05 % | 68,20 % | 1,8427 | 14/56 |
| Kurva | 33,80 % | 33,62 % | 67,99 % | 1,8427 | 12/56 |
| Kurva med dold förbättring | 33,95 % | 33,62 % | 67,81 % | 1,8428 | 12/56 |

Juli till 27 december, 3 953 respektive 3 955 lopp. Full modell bytte 242 respektive 187 förstaval och gav netto 0 respektive −17 viktade segrar. Skillnad 2026 −0,43 procentenheter mot Bas (95 % datumintervall −0,91 till +0,05). Mot enbart kurva 0,00 (−0,13 till +0,12). Ingen påvisad förbättring. De åtta verifierade V75-korten ingår i 2026.

## Dold förbättring

| År | Flaggade starter | Segrar | Bas förväntade | Snabbare vid mätbar jämförelse | Kontroll |
|---|---:|---:|---:|---:|---:|
| 2025 | 2 565 | 161 | 179,6 | 657/1 756 | 1 555/3 250 |
| 2026 | 2 603 | 169 | 167,3 | 633/1 743 | 1 455/3 141 |

En start flaggas när den tidigare trenden är minst 0,25 sekunders förbättring per km och 30 dagar utan topp tre i de tre senaste aktiva starterna. Galopper kan ingå i placeringsvillkoret. Årsvisa intervall för faktisk minus förväntad segerandel täcker noll. Starter avser observationer, inte unika hästar.

När aktuell start var felfri med mätbar tid och det fanns tidigare jämförbar tid inom 180 dagar var 36,9 % snabbare än senast i samma startmetod och distansgrupp. Medianen var 0,3 s/km långsammare båda år. Efterhandskontroll bland starter med samma placeringsvillkor och mätbar kurva under tröskeln gav 47,1 % snabbare och medianförändring noll. Urval på stigande fart kan välja ut tillfälligt snabba prestationer. Skillnaden visar inte ett orsakssamband eller att hästen nått sin kapacitetstopp.

## Metod

Kurva fanns för 20 237 av 42 045 starter 2025 och 20 273 av 41 886 under 2026. Högst åtta rena tider på 180 dagar. Minst fyra tider och tre par inom samma startmetod och distansband, minst sju dagar mellan tiderna. Banden ligger inom 100 m från 1 640, 2 140, 2 640 eller 3 140 m. Median av parvisa lutningar begränsade till ±2 sekunder per km och 30 dagar. Dämpning n/(n+6) för n par. Relativ fart mot loppets median på exakt samma distans kräver minst tre rena tider i loppet och tre jämförbara par. Förändring av lutning jämför parens medianer före och efter tidsfönstrets mitt utifrån parens mittdatum, minst två per del. Stöd och tillgänglighet ingår. Full modell lägger till flaggan och dess produkt med dämpad lutning.

Endast historik före tävlingsdatum används i prognosen. Aktuell tid används separat i uppföljningen. Sex föregående hela träningsmånader, privata årsdata med historik från januari 2025. De befintliga Bas-måtten verifierades inom 1e-10 för juli–november och december båda år. Slutliga startfält, härledd startmetod, granskade heat, provisoriska namn och tidigare studerade utfall. JSON visar topp 1, topp 3, log loss och Brier. Lika rank och delade segrar viktas. changed jämför första maximipositionen. Datumintervall med 3 000 parade omdragningar utan korrigering för flera analyser.

I separat research-kopia med camaro_reviewed_heats.patch applicerad en gång via patch -p1 används följande.

```bash
OPENBLAS_NUM_THREADS=1 python camaro_curve.py "$Y25" "$Y26" > "$P/curve.json"
python -m unittest discover -p 'test_camaro*.py'
```
