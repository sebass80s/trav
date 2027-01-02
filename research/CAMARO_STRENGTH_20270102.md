# Camaro 2Y – motstånd och kapacitetstak, 2 januari 2027

Behåll Bas som huvudkandidat i forskning och Bana som separat jämförelse. Ingen ändring av frysta modeller, spikar eller system. Inga streck eller odds användes.

[Förhandsplan](CAMARO_STRENGTH_PLAN_20270102.md) · [Kod](camaro_strength.py) · [Tester](test_camaro_strength.py) · [Mått](camaro_strength_metrics_20270102.json)

## Vinnare först

| Tillägg till Bas | Juli–nov topp 1 % | Topp 3 % | Log loss | Dec topp 1 % | Topp 3 % | Log loss |
|---|---:|---:|---:|---:|---:|---:|
| Inget | 34,09 | 68,25 | 1,8453 | 33,70 | 67,83 | 1,8223 |
| Rå kontroll | 33,75 | 68,07 | 1,8447 | 32,83 | 67,61 | 1,8244 |
| Justerad fart | 33,86 | 67,97 | 1,8451 | 32,83 | 68,04 | 1,8221 |
| Klassförändring | 33,75 | 68,45 | 1,8445 | 33,26 | 67,83 | 1,8230 |
| Kapacitetstak | 33,72 | 68,23 | 1,8451 | 33,04 | 68,26 | 1,8255 |
| Tre tillsammans | 33,78 | 67,91 | 1,8440 | 33,70 | 68,15 | 1,8242 |

3 495 lopp juli–november och 460 till 27 december 2026. Bas reproducerade alla fyra tidigare periodmått inom 1e-10. Kombinationen bytte förstahäst i 184 respektive 15 lopp och gav netto −11 respektive 0 rätt. Skillnad i procentenheter −0,31 (95 % intervall −0,80 till +0,18) och 0 (−1,34 till +1,10). Något bättre log loss i första perioden höll inte i december.

Kapacitetstak och klassförändring försämrade topp 1 alla sex månaderna. Takets skillnad juli–november var −0,37 procentenheter (−0,67 till −0,08). Flera hypoteser testades utan korrigering. Resultatet gäller denna konstruktion ovanpå befintliga fartmått.

Justerad fart slog rå kontroll med fyra vinnare i första perioden (+0,11 procentenheter, intervall −0,09 till +0,33) och noll i december. December gav lägre log loss mot rå kontroll men ingen säker förbättring mot Bas. Klassmåttet hittade netto sju fler inom topp tre juli–november men tappade tolv förstaval.

## Metod och begränsningar

Samma historik, granskade heat och sex föregående hela träningsmånader som [2Y](CAMARO_2Y_20270102.md). Underlaget omfattar flera typer av lopp. Båda perioderna har studerats tidigare. Slutliga startfält, härledd startmetod och namn som identitet begränsar jämförbarheten med skarpa prognoser. Officiell klass saknas. Motståndets tidigare fart kan också spegla banor, väder och andra skillnader.

Inom startmetod och distansband används 365 dagar. Varje annan häst bidrar med medianen av upp till fem senaste galoppfria tider. Minst tre sådana hästar krävs. Klasslättnad är dagens median i sekunder/km minus medianen av upp till tre tidigare motståndsnivåer. För tidigare rena prestationer adderas halva skillnaden mellan väntad motståndstid och faktisk median hos minst tre andra rena på exakt samma distans. Grupperna kan skilja sig åt vid tillägg eller saknad historik. Rå och justerad kontroll använder antal, median och bästa tid från samma upp till fem starter. Taket använder snittet av två bästa tiderna, avstånd till medianen av upp till tre senaste, rekordets ålder och dämpat antal. Inget uppdateras förrän datumet stängts.

Av 37 052 starter hade 25 934 matchad fart, 28 538 klassmått och 22 037 tak. Motsvarande i december var 3 387, 3 744 och 2 851 av 4 834. JSON ordnar måtten som topp 1, topp 3, log loss och Brier. Lika rank och delade segrar viktas. changed räknar första maximipositionen. Intervall bygger på 3 000 parade omdragningar av datum mot Bas eller uttryckligen mot rå kontroll.

Körningen återanvände den privata 2Y-matrisen före bantillägg och kontrollerade loppnycklar, dimensioner och vinnare. För ombyggnad från årsdata i separat research-kopia med camaro_reviewed_heats.patch applicerad en gång via patch -p1 körs följande.

```bash
OPENBLAS_NUM_THREADS=1 python camaro_strength.py "$Y25" "$Y26" > "$P/strength_results.json"
python -m unittest discover -p 'test_camaro*.py'
```
