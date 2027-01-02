# Galopp som skiljekriterium vid spikval

2 januari 2027 · [Plan](CAMARO_GAIT_SINGLES_PLAN_20270102.md) · [Kod](camaro_gait_singles.py) · [Tester](test_camaro_gait_singles.py) · [Mått](camaro_gait_singles_metrics_20270102.json)

Behåll den befintliga regeln. Galopprisken kan visas som upplysning. Den ersätter inte vinstpoängen vid spikval. Vinnarrankning, frysta modeller och system är oförändrade. Inga marknadsdata.

## Två spikar

2Y Bas rankar först varje lopp. Lås förstahästen med högst poäng i omgången. Bas spikar sedan den återstående förstahästen med högst poäng. Risk väljer i stället lägst förutsagd galopprisk bland återstående förstahästar som ligger högst tre procentenheter från denna poäng. Marginal väljer störst avstånd till tvåan i sitt eget lopp inom samma urval.

| Urval | Första rätt | Andra Bas / Risk / Marginal | Båda Bas / Risk / Marginal | Riskbyten | Vunna / tappade andraspikar |
|---|---:|---:|---:|---:|---:|
| V75, 8 | 3 | 4 / 3 / 4 | 2 / 2 / 2 | 2 | 0 / 1 |
| V85, 29 | 15 | 9 / 9 / 8 | 6 / 6 / 6 | 4 | 1 / 1 |
| Konstruerade juli–nov, 344 | 163 | 149 / 157 / 156 | 67 / 74 / 73 | 59 | 16 / 8 |
| Konstruerade december, 41 | 20 | 11 / 11 / 12 | 8 / 9 / 9 | 5 | 1 / 1 |

V75 gav samma antal galopper hos andraspiken (1 av 8). V85 gav 3 av 28 med känd status för Bas och 4 av 29 för Risk. Endast sex byten totalt i de verifierade omgångarna. Inget stöd för fler dubbla träffar där. Första spiken missade i fem V75, vilket ingen av varianterna här kan påverka.

## Begränsningar och känslighet

Bredare kontroll använder de första sju giltiga loppen per bana och datum utanför de kända omgångarna. Urvalet kan ha annan klass och fältstorlek än V75. Juli–november gav Risk +2,33 procentenheter för andraspiken (parat 95 % datumintervall −0,30 till +5,00) och +2,03 för båda (0 till +4,13). I december var skillnaderna 0 respektive +2,44 procentenheter. Marginal sammanlagt gav också 168 träffar på andraspiken mot Bas 160 på dessa 385 kort. Inget entydigt stöd för just galopprisken.

Vid en eller fem procentenheters tolerans satt båda spikarna i två av åtta V75-omgångar. På V85 gav en procentenhet sex dubbla träffar och fem procentenheter fem. Ingen efterhandsoptimering. Dött lopp räknas vid träff på valfri vinnare. System, utdelning och lönsamhet ingår inte.

## Reproduktion

[Riskmodellen](CAMARO_GAIT2Y_20270102.md) med kusk och ekipage, sex hela föregående månader per testmånad. Historik från 2025, slutliga fält, härledd startmetod och namn som provisoriska identiteter. Återanvänd privat 2Y-matris. Riskgruppernas storlek, kända status, galopper och förväntade galopper verifierade månadsvis mot föregående analys. Startnummer på samtliga vinnare kontrollerade mot omgångsfilerna för V75 och V85. Redan granskad historik till 27 december 2026. Axevalla 31 december ingår inte.

I separat kopia av research med camaro_reviewed_heats.patch applicerad en gång via patch -p1 används följande.

```bash
OPENBLAS_NUM_THREADS=1 python camaro_gait_singles.py "$Y25" "$Y26" > "$P/gait_singles.json"
python -m unittest discover -p 'test_camaro*.py'
```

JSON visar antal. known och gallop avser andraspiken. ci visar skillnad i träffandel mot Bas för andraspik och båda med 3 000 parade datumomdragningar för konstruerade kort.
