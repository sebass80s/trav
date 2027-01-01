# Camaro • resultatarkiv 2025 och jämförelse av historiklängd

**Beslut 1 januari 2027.** Behåll alla frysta referenser. Testa omtränad 6M med längre historik parallellt på nya omgångar. Ändra inte spelregler utifrån historiska resultat. Detta är en efteranalys. Inga streck eller odds användes.

## Import

Nio numrerade arkiv, 843 Excel-filer, inga byte- eller semantiska dubbletter och inga konflikter mellan filer. Delarkivet användes inte. Tre dagar hade enbart kval (Visby 12 april, Östersund 29 juni, Solänget 18 oktober). Gävle 20 november var inställt. Jägersro 4 mars hade två rader med startnummer 2 i lopp 3, varav en utan spår. Hela loppet uteslöts och övriga åtta återlästes. Originalen är bevarade. 364 olika kalenderdatum med ordinarie resultat. [Boden flyttades från 19 till 21 januari](https://bodentravet.com/sport/nyheter/1374--bodens-sondagstavlingar-191-flyttas-till-tisdag-211). Den 21:a finns 99 aktiva starter i Boden. Detta bevisar inte full täckning på varje bana.

| Period | Bana och datum | Lopp | Aktiva starter | Strykningar |
|---|---:|---:|---:|---:|
| 2025 | 839 | 7 620 | 80 564 | 4 915 |
| 2026 till 27 december | 842 | 7 500 | 78 506 | 4 437 |
| Totalt | 1 681 | 15 120 | 159 070 | 9 352 |

2025 per månad från januari, räknat som bana och datum, var 53, 50, 60, 73, 82, 81, 81, 78, 82, 79, 64 och 56. Den äldre karantänen för Gävle 31 juli 2026 lopp 3 kvarstår.

## Identitet

13 895 rånamn, 7 226 gemensamma för åren. Sex par sammanfaller efter lös normalisering. Fem skiljer i stjärnmarkering, ett i mellanslag med olika fäder. Inga sammanslagningar. 186 par skiljer ett redigeringsteg efter normalisering. Häst-ID är fortfarande provisoriska. Av 89 aktiva namn från Axevalla har 73 exakt träff även 2025. De tre som saknade träff 2026 saknar fortfarande exakt träff.

[14 nya evenemang med källor](camaro_heat_days_2025.json). Alla 161 dubbelstarter matchade tidigare lopp och senare fält på samma bana och dag. Alla aktiva i respektive senare lopp fanns i de tidigare loppen. 333 dubbelstarter för båda åren. Kontroll på tävlingsnivå, inte officiell ID-verifiering. Undantagen är retrospektivt valda och används enbart i separat forskning.

## Samma modell, olika historik

[Samtliga mått](camaro_span_metrics_20270101.json). Kolumnordning i means är topp 1, topp 3, log loss, Brier. Första raden använder endast 2026, andra även 2025. Lika rank och delade segrar fördelas proportionellt. Datumparad bootstrap med 3 000 drag. Faktiska aktiva fält och startmetoder härledda från resultat är historiska proxydata. Tidsgränserna gäller även kuskar, tränare, Elo och fartomräkning. Därför kan skillnaden inte isoleras till hästens egen historik.

Med frysta 6M-vikter i de 460 redan granskade decemberloppen blev topp 1 154 mot 144 med ursprunglig dubbelstartsspärr (span). Med granskade evenemang (spanheat) blev det 158 mot 154. Antal starter utan modellhistorik gick från 151 till 114 i det senare testet. Att enbart byta indata till en tidigare tränad modell ger alltså inget tydligt stöd för förbättring.

## Rullande omträning

Jämför samma 6M-specifikation med respektive utan data före januari 2026. För varje testmånad tränas båda på enbart de sex föregående hela månaderna 2026. En tidigare start 2025 ingår bara i variabler, aldrig som träningsmål. Inga parametrar väljs efter månadsutfall.

| Period med granskade dubbelstarter | Lopp | Topp 1, kort / lång | Topp 3, kort / lång | Log loss, kort / lång |
|---|---:|---:|---:|---:|
| Juli–november | 3 495 | 32,66 / 34,09 % | 66,34 / 68,25 % | 1,8770 / 1,8453 |
| December | 460 | 33,91 / 33,70 % | 68,26 / 67,83 % | 1,8452 / 1,8223 |

I juli–november ger lång historik +1,43 procentenheter topp 1 (deskriptivt 95-procentigt intervall +0,22 till +2,66) och +1,92 topp 3 (+0,88 till +2,95). Topp 1 förbättrades i fem av sex månader, log loss i samtliga. December tappade en förstahäst. Med ursprunglig spärr var juli–november 32,40 mot 33,75 % topp 1 och december 33,48 mot 32,72 %. long26refit avser den ursprungliga spärren och longheat26refit de granskade undantagen. Nya lopp behövs för att bedöma generalisering.

## Reproduktion

Arbeta från research. Privata sökvägar. Behåll arbetskatalogen mellan initial import och avstämning. Programmen skriver inga modellvikter.

```bash
python iris_batch_ingest.py "$ARCHIVES"/Camaro_2025_0?.zip --root "$P/raw25" --out "$P/initial.jsonl" --audit "$P/audit25.json"
python camaro_2025_audit.py "$P/audit25.json" "$P/initial.jsonl" "$P/iris_2025.jsonl"
python camaro_two_year_register.py "$P/registry_v1.sqlite" "$P/iris_2025.jsonl" "$P/Camaro_2Y.sqlite"
python camaro_history_span.py "$P/iris_2025.jsonl" "$P/iris_2026_private.jsonl"
python camaro_span_refit.py "$P/iris_2025.jsonl" "$P/iris_2026_private.jsonl"
python -m unittest discover -p 'test_camaro*.py'
```

Enbart i separat kopia av research, applicera camaro_reviewed_heats.patch med patch -p1. Kör sedan camaro_heat_days_2025_loader.py med första argument camaro_history_span respektive camaro_span_refit följt av samma två JSONL-filer. Den körda analysen återanvände de privata 2026-matriserna och utökade händelselistan i en isolerad kopia. Laddaren ger motsvarande urval utan att skriva om listan. Ingen automatisk användning i produktion.
