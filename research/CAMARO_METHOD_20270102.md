# Camaro – auto och volt, 2 januari 2027

[Plan](CAMARO_METHOD_PLAN_20270102.md) · [Kod](camaro_method.py) · [Test](test_camaro_method.py) · [Mått](camaro_method_metrics_20270102.json)

Behåll Bas som referens. Testa framöver gemensamt tränad Bas i auto och gemensamt tränad CatBoost i volt som separat kandidat. När startmetoden saknas används Bas. Separat träning per metod motiveras inte av utfallet. Inga ändrade frysningar, spikar eller system. Inga streck eller odds.

## Vinnaren rankad etta

| Modell | 2025, 3 953 lopp | 2026, 3 955 lopp | V75 2026, 56 lopp |
|---|---:|---:|---:|
| Bas | 33,95 % | 34,05 % | 14 |
| CatBoost | 34,38 % | 34,03 % | 18 |
| Bas auto, CatBoost volt | 34,48 % | 34,45 % | 16 |
| Bas tränad per metod | 33,77 % | 33,15 % | 15 |
| CatBoost tränad per metod | 34,10 % | 33,57 % | 15 |
| Bas auto, CatBoost volt, tränade per metod | 34,61 % | 33,78 % | 17 |

Den enkla regeln bytte 443 förstaval 2025 och 409 år 2026. Netto +21 och +16 vinnare. Skillnad mot Bas i procentenheter +0,53 (95 % datumintervall −0,25 till +1,33) och +0,40 (−0,41 till +1,16). Dessa siffror följer direkt av de tidigare observerade voltresultaten. Regeln valdes efter att båda årens utfall var kända. V75 ingår i 2026 och sju av åtta kort låg i december.

Under 2026 blev det fler förstaträffar i fem av sex månader, men september gav −18. Topp tre sjönk från 68,20 till 67,70 % (−20 viktade träffar). Log loss ökade från 1,8427 till 1,8443 medan Brier sjönk från 0,7869 till 0,7861. Vinsten på första plats kan inte överföras direkt till garderingar.

## Vad gav separat träning?

Specialiserad Bas i auto tappade 2 respektive 9,5 förstaträffar mot gemensam Bas. Specialiserad CatBoost i volt vann 7 respektive tappade 17 mot gemensam CatBoost. Kombinationen av specialister gav därmed +5 och −26,5 mot den enkla regeln. Det mindre träningsunderlaget kan spela roll, men orsaken är inte isolerad.

## Reproduktion

Juli–27 december respektive år. Startmetod från resultatdata är en historisk approximation. Vid framtida test ska metoden finnas före start. Samma slutliga startfält, provisoriska namn och granskade heat som tidigare. Modellträningen begränsas till aktuell metod i de sex föregående hela månaderna, medan historiska egenskaper räknas från januari 2025 med båda metoderna. Samma parametrar som i [trädtestet](CAMARO_BOOST_20270102.md). Tre lopp 2025 och två 2026 saknade metod. Den rena gemensamma CatBoost-referensen använder alltid CatBoost.

Privata månadsprognoser återanvändes för gemensamma modeller. Alla fyra mått verifierades mot [vintertestet](CAMARO_WINTER_20270102.md) för juli–november och december båda år. Specialisternas loppnycklar, startmetod och vinnarvektorer kontrollerades. JSON anger topp 1, topp 3, log loss och Brier. Lika rank och delade segrar viktas. changed jämför första maximipositionen mot ref. ci visar skillnad mot samma referens med 3 000 parade omdragningar av datum. Ingen korrektion för flera tester.

I separat research-kopia med samma beroenden och heatpatch som i trädtestet körs följande.

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 python camaro_method.py "$Y25" "$Y26" > "$P/method.json"
python -m unittest discover -p 'test_camaro*.py'
```
