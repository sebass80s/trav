# Camaro – håller decemberlyftet över två år?

2 januari 2027 · [Plan](CAMARO_WINTER_PLAN_20270102.md) · [Kod](camaro_winter.py) · [Tester](test_camaro_winter.py) · [Mått](camaro_winter_metrics_20270102.json)

**Beslut.** Ingen vinterbonus för CatBoost. Behåll Bas och följ redan valda jämförelser på kommande lopp. Inga ändrade frysningar, spikar eller system. Inga marknadsdata.

## Historisk kontroll

| Period | Lopp | Bas etta | CatBoost etta | Netto CatBoost |
|---|---:|---:|---:|---:|
| Juli–nov 2025 | 3 484 | 33,55 % | 34,59 % | +36 |
| 1–27 dec 2025 | 469 | 36,89 % | 32,84 % | −19 |
| Juli–nov 2026 | 3 495 | 34,09 % | 33,59 % | −17,5 |
| 1–27 dec 2026 | 460 | 33,70 % | 37,39 % | +17 |
| 1–27 dec 2026 med historik från januari 2026 | 460 | 33,91 % | 35,87 % | +9 |

December 2025 gav 173 mot 154 förstahandsvinnare, skillnad CatBoost minus Bas −4,05 procentenheter (95 % datumintervall −7,27 till −1,28). December 2026 gav 155 mot 172, +3,70 (+1,21 till +6,35). Log loss var också sämre för CatBoost i december 2025 och bättre 2026. Totalt 328 mot 326 i de två decemberperioderna med all tillgänglig historik. Två år räcker inte för en säker säsongseffekt.

Sista raden är en efterhandskontroll med samma historiklängd som 2025. Den ersätter ordinarie 2026-rad i känslighetsanalysen. Skillnad +1,96 procentenheter (−1,29 till +4,99). Båda modellerna tränas om. Kortare historik påverkar även kusk, tränare, Elo och fartomräkning.

## Var kom de 17 extra vinnarna ifrån?

* Voltstart gav +11 av 171 lopp, auto +6 av 289. I december 2025 var motsvarande netto −6 och −13.
* Kort, medel och lång grunddistans gav +6, +8 och +3. Fält med högst åtta, nio till elva respektive minst tolv startande gav −2, +11 och +8.
* När alla 49 V75-lopp i december 2026 togs bort återstod +12 av 411. Största positiva bidraget från en enskild bana eller ett enskilt datum var tre träffar.
* Om juli–novembers skillnader inom startmetod, distansgrupp och fältstorlek viktas med december månads antal lopp blir nettot −1,8 i stället för observerade +17. Med bana tillagd täcks 451 lopp med beräknat +4,9 och faktiskt +16. Små grupper gör jämförelsen osäker.

## Skor och form

Alla 5 030 decemberstarter 2025 och 4 834 decemberstarter 2026 hade skor runt om. Loppens underlag och väder saknas i den importerade tabellen. Skor används enbart i efteranalysen. Historiken avser föregående registrerade aktiva start i arkivet.

Av 125 oeniga lopp i december 2026 hade båda kandidaterna skor runt om även vid föregående start i 57 lopp. Där vann CatBoosts val 19 gånger och Bas val 11. I motsvarande 52 lopp 2025 vann CatBoosts val 8 gånger mot 18. Ett byte från barfota behövs alltså inte för att se omsvängningen.

När CatBoosts val hade högre placeringstrend gav det +8 på 48 lopp, när Bas val hade högre trend gav CatBoost +9 på 64. Trenden jämför upp till tre senaste placeringar relativt fältet med tre dessförinnan. I 98 lopp där ingen kandidat hade ett registrerat uppehåll på minst 60 dagar kom +14. Dessa grupper överlappar och ger ingen entydig förklaring.

## Reproduktion

Samma [modellinställningar](CAMARO_BOOST_20270102.md) för båda år. Träning på sex hela månader före varje testmånad. Historik från januari 2025 för huvudtestet. Återanvända privata prognoser 2026 verifierade mot tidigare resultat för alla fyra mått. Ny återspelning 2025. Separat ettårsmatris för kontrollen 2026 med samma 7 500 lopp och vinnarutfall. Redan granskade data, slutliga fält, härledd startmetod, granskade heat och provisoriska namn. 3 000 parade datumomdragningar utan korrigering för flera analyser.

JSON anger antal lopp, Bas träffar, CatBoost träffar och netto i counts och groups. mix anger jämförbara lopp, omviktat netto och observerat netto. Grunddistansgränser 1 900 och 2 400 meter. För shoe och rest kommer Bas först. trend avser högre värde. means visar topp 1, topp 3, log loss och Brier för Bas följt av CatBoost. Delade segrar viktas.

I separat research-kopia med samma beroenden och heatpatch som i trädtestet körs följande.

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 python camaro_winter.py "$Y25" "$Y26" > "$P/winter.json"
python -m unittest discover -p 'test_camaro*.py'
```
