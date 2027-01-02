# Camaro 2Y – kusk, tränare, tillägg och kalibrering

2 januari 2027. [Förhandsplan](CAMARO_INTERPLAY_PLAN_20270102.md) · [Kod](camaro_interplay.py) · [Test](test_camaro_interplay.py) · [Mått](camaro_interplay_metrics_20270102.json)

Behåll Bas som huvudkandidat i forskningen. Följ i första hand voltmodellen separat i framtida tilläggslopp. Ingen ny frysning eller ändring av spikar och system. Inga streck eller odds.

| Variant | Juli–nov topp 1 % | Topp 3 % | Log loss | Dec topp 1 % | Topp 3 % | Log loss |
|---|---:|---:|---:|---:|---:|---:|
| Bas | 34,09 | 68,25 | 1,8453 | 33,70 | 67,83 | 1,8223 |
| Topp tre för kusk och tränare var för sig | 33,62 | 67,78 | 1,8455 | 32,39 | 69,02 | 1,8136 |
| Även samspel | 33,59 | 67,73 | 1,8457 | 32,39 | 68,80 | 1,8126 |
| Volt | 34,09 | 68,18 | 1,8427 | 33,48 | 68,04 | 1,8212 |
| Kalibrerad Bas | 34,09 | 68,25 | 1,8429 | 33,70 | 67,83 | 1,8152 |

## Vad höll?

**Kusk och tränare.** Bas använder redan deras historiska resultat relativt hästarnas Elo. Med två extra indikatorer och deras produkt ändrades 464 respektive 65 förstaval mot Bas, netto −17,5 och −6 rätt. Isolerat mot indikatorerna gav produkten −1 respektive 0. Vikten bytte tecken i november. Att båda hade höga värden hos vissa oväntade vinnare räcker inte för en generell bonus.

**Volt.** Utökningen sänkte log loss i samtliga sex månader. Juli–november var skillnaden −0,00267 (95 % datumintervall −0,00475 till −0,00062), december −0,00108 (−0,00728 till +0,00444). Det gäller samtliga lopp. I 1 139 tilläggslopp steg topp 1 från 32,97 till 33,41 % (+5 vinnare, skillnad i procentenheter +0,44 med intervall −0,63 till +1,48). I 147 tilläggslopp i december föll topp 1 från 33,33 till 32,65 % (−1, intervall −4,52 till +3,60). Inget säkert lyft i vinnarrankningen.

Eftersom alla vikter skattades om ändrades också 21 förstaval utanför tilläggsloppen i första perioden. Efterhandsberäkning med Volt bara i tilläggslopp och Bas i övrigt gav totalt 34,23 respektive 33,48 % topp 1. För varje mått används Bas totalt plus andelen tilläggslopp gånger skillnaden inom dessa lopp. Detta är en ny hypotes på redan studerade data.

**Kalibrering.** Ordningen var oförändrad i alla 3 955 lopp. Log loss förbättrades fyra månader av sex. Båda periodernas intervall omfattar noll. För rank 2–4 flyttades väntade segrar från 1 446,8 till 1 543,0 mot 1 562,5 faktiska och från 194,2 till 202,2 mot 212. Men under juli–november sänktes förstavalets prognos från 1 209,0 till 1 131,1 mot 1 191,5 faktiska. Därför bör kalibreringen inte styra spikval.

## Underlag och reproduktion

3 495 lopp juli–november och 460 till 27 december 2026. Båda perioderna användes för att hitta hypoteserna. Blandade lopp, ingen särskild V75-validering. Slutliga startfält, härledd startmetod och namn som identitet enligt [Bas](CAMARO_2Y_20270102.md). Samma privata tvåårsmatris, alla fyra basmått i båda perioderna reproducerade inom 1e-10. Årsfiler kan användas i separat research-kopia med camaro_reviewed_heats.patch applicerad en gång via patch -p1.

```bash
OPENBLAS_NUM_THREADS=1 python camaro_interplay.py "$Y25" "$Y26" > "$P/interplay.json"
python -m unittest discover -p 'test_camaro*.py'
```

JSON visar topp 1, topp 3, log loss och Brier. Lika rank och delade segrar viktas. changed jämför första maximipositionen. ci anger skillnad mot Bas med 3 000 parade omdragningar av datum utan korrektion för flera tester. vs_people isolerar produkten. bands avser plats 1, 2–4, 5–10 och resten i Bas. handicap avser lopp där minst en startande har tillägg.
