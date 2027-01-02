# Camaro 2Y – galopprisk och vinst vid felfri körning

2 januari 2027. [Plan](CAMARO_GAIT2Y_PLAN_20270102.md) · [Kod](camaro_gait2y.py) · [Tester](test_camaro_gait2y.py) · [Mått](camaro_gait2y_metrics_20270102.json)

Behåll Bas som huvudkandidat i forskningen. Följ direkt logistisk regression och uppdelad modell med felfri historik separat. Frysningarna, spikvalen och systemen är oförändrade. Inga streck eller odds.

## Vinnarrankning

| Modell | Juli–nov topp 1 % | Topp 3 % | Log loss | Dec topp 1 % | Topp 3 % | Log loss |
|---|---:|---:|---:|---:|---:|---:|
| Bas | 34,09 | 68,25 | 1,8453 | 33,70 | 67,83 | 1,8223 |
| Direkt logistisk | 33,82 | 68,38 | 1,8353 | 34,35 | 69,78 | 1,8003 |
| Uppdelad | 33,42 | 68,00 | 1,8415 | 34,24 | 69,57 | 1,8065 |
| Uppdelad med felfri historik | 34,06 | 68,40 | 1,8405 | 35,11 | 69,78 | 1,8019 |

3 495 lopp juli–november och 460 till 27 december 2026. Full modell bytte 427 och 64 förstaval. Netto −1 och +6,5 viktade segrar. Skillnad i procentenheter mot Bas −0,03 (95 % datumintervall −0,97 till +0,92) och +1,41 (−1,29 till +3,91). Oktober gav +16, november −13. Ingen säker förbättring av förstavalet. Direkt logistisk modell gav lägst log loss och Brier i båda perioderna. Skillnad i log loss mot Bas −0,0100 (−0,0154 till −0,0042) och −0,0220 (−0,0396 till −0,0057). Vinsten i sannolikhetsmått kan därför inte tillskrivas galoppuppdelningen.

## Galopp

Brier för hästens historik, kontext och kontext med kusk och ekipage var 0,15778 / 0,15583 / 0,15543 respektive 0,14433 / 0,14197 / 0,14196. Lägre är bättre. Kusk och ekipage gav liten förbättring alla sex månader men intervallet för december täcker noll. Brier för vinst bland felfria med och utan extra felfri historik skilde mindre än 0,0001 i båda perioderna. Båda intervallen täcker noll.

| Beräknad risk hos Bas förstaval | Lopp | Galopper med känd status | Vinstandel alla lopp |
|---|---:|---:|---:|
| Under 10 % | 459 | 27/456 (5,9 %) | 36,2 % |
| 10 till under 20 % | 1 726 | 247/1 711 (14,4 %) | 35,1 % |
| 20 till under 30 % | 1 086 | 272/1 074 (25,3 %) | 32,8 % |
| Minst 30 % | 684 | 241/680 (35,4 %) | 31,9 % |

Båda perioderna tillsammans. Riskgrupperna skiljer sig även i andra avseenden. Jämför framöver förstaval med liknande vinstprognos och avstånd till tvåan innan risk används för spikbeslut. Ingen automatisk gräns.

## Metod

Historik från 2025, sex föregående hela träningsmånader under 2026. Frys historik under dagen. Hästens tidigare galoppandel och stöd utökas med kontext enligt camaro_individual (bland annat senaste fyra, startmetod, spår, tillägg och kuskbyte). Kusk och häst–kusk får galoppandel med prior 20 % motsvarande 50 respektive 10 starter och separata stödmått. Gäller känd status. Numerisk tid utan g räknas felfri enligt importen. Det är en proxy. 558 okända av 41 886 starter ingår i totaltest och direkt modell. Av 8 916 registrerade galopper gav 91 seger. Fyra segrar hade okänd status.

Direkt kontroll använder logistisk regression med Bas variabler centrerade inom loppet, logaritmerad fältstorlek och hästens tidigare felfria normaliserade placering, segerandel över likformig chans samt stöd. Uppdelningen tränar separat på kända felfria och galopper. Vikta de två vinstprognoserna med estimerad status och normalisera över fältet. Enklare uppdelning tar bort de tre extra variablerna endast i felfria delen. Ingen aktuell galoppstatus i prognosen.

Tidigare studerat urval, blandade lopp, härledd startmetod och slutliga fält. Namn är preliminära identiteter. Återanvänd privat 2Y-matris med kontroller av lopp, vinnare och status. Bas reproducerad inom 1e-10. För ny beräkning i separat research-kopia med camaro_reviewed_heats.patch applicerad en gång via patch -p1 används följande.

```bash
OPENBLAS_NUM_THREADS=1 python camaro_gait2y.py "$Y25" "$Y26" > "$P/gait2y.json"
python -m unittest discover -p 'test_camaro*.py'
```

JSON har topp 1, topp 3, log loss och Brier. Lika rank och delade segrar viktas. changed och leader använder första maximipositionen. leader innehåller antal, viktade segrar, känd status, galopper och förväntade galopper vid känd status. clean anger enklare sedan utökad. ci avser skillnader mot Bas och ci_last_diff sista minus näst sista Brier. 3 000 parade omdragningar av datum utan korrigering för flera försök.
