# Camaro | Var hamnar vinnarna när vi missar?

**Prioritera voltlopp med enbart 20 meters tillägg i nästa experiment.** Alla tre modeller gav för mycket sammanlagd poäng åt tilläggshästarna i både utveckling och december. Felet var mindre i loppen med längre tillägg. Det finns inget underlag för ett generellt avdrag på alla tilläggshästar. Rankning, frysta filer, spikval och system är oförändrade.

[Plan](CAMARO_ERRORS_PLAN_20261229.md) · [Körning](camaro_errors.py) · [Samtliga aggregerade mått](camaro_errors_metrics_20261229.json) · [Modelljämförelse](CAMARO_WINDOWS_20261229.md)

## 1. Missarna

Samma sparade rullande prognoser som i modelljämförelsen. 6p_soft är sex månaders softmax med fartprofil, 2c_soft är converted och extended är all_extended. De två senare använder rullande tvåmånadersträning i utveckling och frysta vikter i december. Ingen marknadsinformation. Resultatlistornas slutliga fält, metod och personal är retrospektiva proxyuppgifter. December har redan inspekterats.

| September–november, 2 014 lopp | Etta | 2–3 | 4–5 | 6 eller sämre |
|---|---:|---:|---:|---:|
| extended | 618 | 641,5 | 399,5 | 355 |
| 2c_soft | 631 | 666 | 377,5 | 339,5 |
| 6p_soft | 655,5 | 683 | 343,5 | 332 |

Lika modellpoäng delar rankplatser. Vid dött lopp delas vinnarvikten. Av 1 358,5 viktade missar för 6p_soft hamnade 50,3 % på plats 2–3 och 24,4 % på plats 6 eller sämre. I december var fördelningen 154, 155,5, 72 och 78,5 av 460.

För 413 förstahästar registrerades galopp. De tog 18 viktade vinster. 395 av 1 358,5 missar (29,1 %) sammanföll alltså med galopp. 1 581 förstahästar hade känd felfri status, 20 okänd. Det går inte att avgöra vem som annars skulle ha vunnit. Den faktiska galoppen används bara i efteranalysen.

## 2. Volt och tillägg

I 638 voltlopp där startdistanserna varierade fick tilläggshästarna i snitt 55,55 % av 6p_softs poäng och tog 48,67 % av vinnarvikten. Avvikelsen (utfall minus poäng) var −6,88 procentenheter med deskriptivt 95-procentigt intervall −9,98 till −3,74. Utan Solvalla var den −7,14. Den var negativ i september, oktober och november (−9,72, −7,59 och −2,01). I december var den −8,30. Mönstret fanns även i mindre fält.

**Explorativ uppdelning efter fyndet.** Varje rad avser genomsnittlig andel av loppets poäng respektive vinster för samtliga hästar som startade längre än kortaste aktiva distansen i loppet. Kontroll mot originaldistanserna visade 572 lopp med exakt två distanser och 20 meters skillnad. I övriga tilläggslopp är största tillägget minst 40 meter. Där ingår också eventuella hästar på 20 meter.

| Period och största tillägg | Lopp | extended | 2c_soft | 6p_soft | Utfall |
|---|---:|---:|---:|---:|---:|
| Sep–nov 20 m | 460 | 48,22 % | 47,95 % | 50,16 % | 40,54 % |
| Sep–nov minst 40 m | 178 | 66,54 % | 66,65 % | 69,49 % | 69,66 % |
| Dec 20 m | 112 | 51,31 % | 50,93 % | 52,16 % | 41,52 % |
| Dec minst 40 m | 35 | 66,94 % | 64,91 % | 66,50 % | 65,71 % |

För 6p_soft i 20-metersgruppen var avvikelsen −9,62 procentenheter (−13,15 till −5,86) och i december −10,64 (−20,48 till −1,25). Det är ett gruppfel. Man kan inte subtrahera motsvarande antal procentenheter från varje häst.

När 6p_soft valde en tilläggshäst först i samtliga typer av tilläggslopp blev träffen 28,84 % på 352 lopp mot en topppoäng på 34,31 %. Med förstahäst på grunddistansen blev det 33,92 % på 286 lopp mot 32,06 %. I december blev motsvarande träffar 22,08 % respektive 44,29 %. Det är olika lopp, så siffrorna visar inte vad ett direkt byte hade gett.

## 3. Övriga hypoteser

Andel per start för 6p_soft i utveckling. Varje grupp omfattar även hästar som förlorade. Positiv skillnad betyder att hästarna vann oftare än modellens genomsnittliga poäng antydde.

| Grupp | Starter | Poäng | Utfall |
|---|---:|---:|---:|
| Ingen tidigare identifierad start | 997 | 11,72 % | 11,13 % |
| 1–3 tidigare | 3 266 | 10,92 % | 11,36 % |
| Minst 4 tidigare | 16 676 | 8,92 % | 8,92 % |
| Spärrat tvetydigt namn | 485 | 10,87 % | 9,18 % |
| Enstaka farttopp | 5 172 | 9,08 % | 9,34 % |
| Upprepad farttopp | 7 265 | 9,21 % | 8,81 % |
| Stigande fart | 1 142 | 8,20 % | 8,76 % |
| Fallande fart | 707 | 6,94 % | 5,80 % |
| Bättre placeringsform | 3 462 | 9,26 % | 8,94 % |
| Sämre placeringsform | 3 689 | 8,51 % | 8,89 % |

Ingen stabil generell underskattning av tunn historik. December gav 14,57 % mot 11,29 % för noll tidigare och 13,79 % mot 11,99 % för 1–3, med breda intervall. Historiken börjar i januari och bygger på exakta namn. Noll innebär inte säkert debut.

Enstaka topp kräver minst tre rena omräknade tider under 120 dagar och mer än 0,5 s/km till näst snabbaste. 8 987 starter hade färre än tre. Bland 504 förstahästar med enstaka topp var poängen 33,82 % och utfallet 34,62 %. Inget stöd för automatiskt avdrag.

Farttrend kräver sex tider och jämför senaste tre mot föregående tre med minst 0,5 s/km skillnad i median. 18 361 starter saknade tillräckligt underlag. Placeringsform jämför samma antal starter med minst 0,20 i förändrad genomsnittlig relativ placering. 7 428 saknade underlag. I december bytte farttrendens avvikelser tecken. De här måtten fångar redan synliga förändringar, inte plötsliga vändningar på tävlingsdagen.

## 4. Säkerhet och nästa test

6p_softs genomsnittliga topppoäng var 32,40 % mot 32,55 % träff. Auto gav 33,28 % träff i 1 262 lopp, volt 31,36 % i 751 och ett lopp saknade metod. I fält med minst 13 hästar var poängen 28,84 % mot 24,29 % träff (245 lopp). I december var relationen omvänd (25,96 mot 29,51 % i 61 lopp).

Vid minst 60 % topppoäng fick vi 48 av 81 rätt (59,26 % mot 70,08 %). I december 9 av 18 (50 % mot 66,30 %). Denna sammanslagning av höga intervall är explorativ. Små urval och överlappande historik ger inget stöd för en ny spikgräns.

Nästa test bör jämföra oförändrad modell mot en separat skattad effekt för tillägg i lopp med två distanser och 20 meters skillnad, med samma fält och strikt tidigare träning. Mät både gruppfel och faktiska ändrade förstahästar. Behåll även lopp med längre tillägg och auto som kontroller. Uppgifter om klass, ras och propositioner saknas och kan förklara delar av mönstret. Bevara ordinarie framtidstest.

## Reproduktion

Från research med tidigare privat JSONL i HISTORY. Utelämna --december för endast utvecklingsdata.

```bash
python camaro_errors.py "$HISTORY" --december
python -m unittest test_camaro_errors test_camaro_windows test_camaro_individual test_camaro_capacity test_camaro_capacity_shadow
```

20 tester passerade. Topp 1 och 3 stämde mot föregående rapport i samtliga sex modell- och periodkombinationer. JSON innehåller residual_ci för utfall minus poäng, baserat på 3 000 omdragningar av hela datum, utan omträning eller korrigering för många jämförelser. För race avser actual förstahästträff och winners_by_rank samtliga vinnare. För back_share avser actual tilläggsgruppens vinnarandel och rankfördelningen enbart dess vinnare. För entry avser actual vinster per start och för leader per förstahäst. after är enbart efterhandsdiagnostik.
