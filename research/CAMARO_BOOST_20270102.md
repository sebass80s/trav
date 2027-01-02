# Camaro 2Y – tre trädmodeller, 2 januari 2027

[Plan](CAMARO_BOOST_PLAN_20270102.md) · [Kod](camaro_boost.py) · [Tester](test_camaro_boost.py) · [Mått](camaro_boost_metrics_20270102.json)

Behåll Bas som huvudkandidat i forskning. Följ CatBoost parallellt inför nya svenska omgångar. Inga ändringar av frysta modeller, spikar eller system. Inga streck eller odds.

## Vinnare rankad etta

| Modell | Juli–nov 3 495 lopp | Dec 460 lopp | Samtliga 3 955 | V75 inom urvalet |
|---|---:|---:|---:|---:|
| 2Y Bas | 34,09 % | 33,70 % | 34,05 % | 14/56 |
| Logistisk kontroll | 33,62 % | 34,35 % | 33,70 % | 14/56 |
| CatBoost | 33,59 % | 37,39 % | 34,03 % | 18/56 |
| LightGBM | 32,63 % | 36,30 % | 33,06 % | 16/56 |
| XGBoost | 32,89 % | 36,96 % | 33,36 % | 14/56 |

CatBoost bytte förstahäst i 879 lopp juli–november och 125 i december. Netto −17,5 och +17 viktade segrar. Skillnad i procentenheter mot Bas −0,50 (95 % datumintervall −1,75 till +0,65) respektive +3,70 (+1,21 till +6,35). Sammantaget −0,013 (−1,11 till +1,08). CatBoost slog Bas i augusti, oktober och december. Alla tre trädmodeller förbättrades relativt Bas i december. Orsaken är okänd.

V75 är ett överlappande urval. Den 28 november fick Bas och CatBoost 3 respektive 2 rätt. I december den 5, 12, 19, 23, 25, 26 och 27 fick Bas 3, 1, 0, 3, 1, 1, 2 och CatBoost 3, 2, 2, 4, 2, 2, 1. Båda hade vinnaren bland de tre främsta i 33 av 56 lopp. Ingen självständig bekräftelse av decemberresultatet. Axevalla 31 december ingår inte.

## Övriga mått på samtliga lopp

| Modell | Topp 3 % | Log loss | Brier |
|---|---:|---:|---:|
| Bas | 68,20 | 1,8427 | 0,7869 |
| Logistisk | 68,47 | 1,8326 | 0,7835 |
| CatBoost | 68,07 | 1,8489 | 0,7879 |
| LightGBM | 67,46 | 1,8500 | 0,7896 |
| XGBoost | 67,50 | 1,8488 | 0,7897 |

Den logistiska kontrollen gav lägst sannolikhetsfel över hela perioden. Den använder samma variabler som trädmodellerna utan galoppstudiens extra felfria historik. Detta gäller de testade inställningarna och säger inget om bästa möjliga inställningar.

## Reproduktion

Historik från januari 2025 påverkar hästprofilerna. Vikterna och träden skattas på sex föregående hela månader inför varje testmånad 2026 enligt planen. Den privata 2Y-matrisen återanvändes. Bas reproducerades inom 1e-10 på alla fyra mått i båda perioderna. Startnummer och vinnare kontrollerades för alla 56 V75-lopp. Slutliga fält, härledd startmetod, granskade dubbelstarter och namn som provisoriska identiteter. Alla perioder tidigare granskade. Ingen justering för flera jämförelser.

I separat research-kopia med camaro_reviewed_heats.patch applicerad en gång via patch -p1, Python 3.12, scikit-learn 1.8.0, CatBoost 1.2.10, LightGBM 4.7.0 och XGBoost 3.5.0 på CPU körs följande.

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 python camaro_boost.py "$Y25" "$Y26" > "$P/boost.json"
python -m unittest discover -p 'test_camaro*.py'
```

JSON visar topp 1, topp 3, log loss och Brier. Lika rank och delade segrar viktas. changed jämför första maximipositionen. ci och vs_logistic är skillnader mot Bas respektive kontroll med 3 000 parade omdragningar av datum. Totaler beräknas genom att vikta perioderna med loppantal. För sammanlagt intervall används report på sammanfogade månadsprognoser i datumordning.
