# Camaro | Kapacitet och hastighet, 29 december 2026

**Beslut.** Behåll all_extended som fryst referens i det första framåtblickande testet. Kör [converted](camaro_capacity_frozen_20261229.json) parallellt som separat forskningskandidat om samma underlag kan låsas före start. Den förbättrade topp 1 under samtliga tre utvecklingsmånader, men skillnaden är osäker. Ingen ändring av 0.2c, spikregel eller system. Inga odds, streck eller marknadsbaserade signaler ingår.

[Överlämning 27/12](HANDOVER_2026-12-27_EVENING.md) · [Försöksplan före körningen](CAMARO_CAPACITY_PLAN_20261229.md) · [Samtliga aggregerade mått](camaro_capacity_metrics_20261229.json)

## Datakontroll

Nio privata ZIP-arkiv från Iris gav 846 Excel-filer utan importfel eller konflikter. Fyra helt inställda dagar, tidigare undantag för inställda lopp och Gävle 31 juli lopp 3 i karantän kvarstår. 842 bandagar, 35 banor, 7 500 ordinarie lopp, 82 943 poster, 78 506 starter, 69 763 numeriska tider. 77 439 starter med känd galoppstatus, 16 835 galoppmarkeringar. 10 413 exakta aktiva namn, 171 tvetydiga. Inga ytterligare lopp föll bort i matrisen.

Privat återställningskopia i Trav heter `Camaro_2026_private_20261227.zip`. Den innehåller JSONL, importprotokoll och kontrollsummor för 1 januari–27 december. Bevara originalen. Håll senare historik separat från den här reproduktionen. Permanent häst-ID, ras, disciplin, klass och banförhållanden saknas. Omräknade tider kan därför fortfarande blanda olika förutsättningar. Startfält, strykningar, spår, kusk, tränare och från tider härledd startmetod är retrospektiva proxyuppgifter. Fullständig nationell täckning är okänd.

## Vad vi prövade

[Beräkning](camaro_capacity.py) och [jämförelse](camaro_capacity_replay.py). Alla tillägg ligger ovanpå samma 51 kolumner i all_extended, här kallad extended. Sortering efter startnummer före matrisbygge tar bort resultatordning. Inget nummer används för att avgöra lika poäng. Historik uppdateras efter hela datumet. Tvetydiga namn spärras från upptäcktsdagen och tas bort ur omräkningstabellen.

- **direct** använder felfria numeriska tider i högst 120 dagar, samma metod och distansband (1 640, 2 140, 2 640, 3 140 m ±100 m). Vikten halveras på 45 dagar. För varje häst beräknas viktad median och snabb kvartil (25:e percentilen i s/km). Från fältets median för respektive mått dras hästens värde, begränsat till ±4 s/km och multiplicerat med W/(W+2), där W är summan av vikterna. Minst två mätbara hästar krävs för centrering. Stödet W/(W+2) ingår separat.
- **converted** har samma tre tillägg och tillåter även direkt omräkning mellan två kombinationer av distansband och metod. Varje häst med båda kombinationerna bidrar med skillnaden mellan sina två historiska medianer. Minst 20 olika namn krävs. Medianen av skillnaderna läggs till källtiden. Hela tidigare historiken används för att skatta skillnaden, senaste 120 dagar för den rankade hästens tider. Inga kedjor eller gissade band. Hästens egen tidigare historik får bidra med en röst. Formförändring och urval av hästar som byter startvillkor kan påverka skillnaden.
- **opposition** skalar historisk tidsfördel mot medianen vid samma distans i samma lopp med max(0,5 s/km, 1,4826 × medianabsolutavvikelsen), minst tre rena tider, gräns ±3. Två viktade summor delas med W+2. Den ena använder bara denna avvikelse och den andra lägger till övriga hästars genomsnittliga Elo före det historiska loppet. Även stöd ingår. Det är ett experimentellt index, ingen verifierad klassjustering.
- **full** kombinerar alla nio tillägg. Modeller utan suffix använder villkorad softmax med L2=5. **hist** är scikit-learns histogramgradientboosting, **forest** random forest och **blend** medelvärdet av softmax och hist efter normalisering per lopp. Träden tränas på individuella starter, med viktdelning vid dött lopp. Deras logits normaliseras med softmax inom varje fält. Detta jämför hela metoder inklusive olika träningsmål. LightGBM och CatBoost fanns inte installerade och ingår inte.

## Utveckling och urval

2 014 lopp på 91 datum och 28 banor, 21 424 starter. Historik från januari. Träningsfönstren juli–augusti, augusti–september och september–oktober omfattade 1 481, 1 485 respektive 1 425 lopp. Samma testfält för alla modeller. Dött lopp delar utfallsvikten (sju lopp). Vid lika modellpoäng används förväntad träff, rank och reciprok rank. Lägre är bättre för log loss, Brier och vinnarrank. MRR är medelvärdet av invers vinnarrank.

| Modell | Topp 1 % | Topp 3 % | Log loss | Brier | Vinnarrank | MRR |
|---|---:|---:|---:|---:|---:|---:|
| uniform | 9,87 | 29,61 | 2,3425 | 0,8996 | 5,819 | 0,2877 |
| extended | 30,69 | 62,54 | 1,9290 | 0,8074 | 3,305 | 0,5139 |
| extended_hist | 29,00 | 63,16 | 1,9462 | 0,8123 | 3,346 | 0,5041 |
| extended_forest | 29,72 | 61,54 | 1,9746 | 0,8204 | 3,431 | 0,5026 |
| extended_blend | 30,31 | 63,73 | 1,9209 | 0,8051 | 3,269 | 0,5146 |
| direct | 30,54 | 62,84 | 1,9264 | 0,8067 | 3,305 | 0,5141 |
| converted | 31,33 | 64,40 | 1,8990 | 0,7985 | 3,231 | 0,5215 |
| opposition | 30,54 | 62,64 | 1,9289 | 0,8072 | 3,316 | 0,5133 |
| full | 31,68 | 64,15 | 1,9000 | 0,7989 | 3,234 | 0,5231 |
| full_hist | 30,61 | 64,52 | 1,9267 | 0,8072 | 3,301 | 0,5160 |
| full_forest | 29,52 | 63,01 | 1,9550 | 0,8150 | 3,355 | 0,5068 |
| full_blend | 31,36 | 65,79 | 1,8953 | 0,7979 | 3,208 | 0,5245 |

| Topp 1 | September, 720 | Oktober, 705 | November, 589 |
|---|---:|---:|---:|
| extended | 31,25 % | 30,21 % | 30,56 % |
| converted | 31,81 % | 31,06 % | 31,07 % |
| full | 31,67 % | 31,63 % | 31,75 % |
| full_blend | 31,25 % | 32,13 % | 30,56 % |

Bara converted och full klarade samtliga förhandskrav. Full hade flest vinnare först. Converted valdes enligt regeln om lägst log loss av kvalificerade modeller. Skillnaden i log loss mellan dessa två var bara 0,0010. Full_blend fick bäst topp 3 och log loss men förbättrade förstahästen enbart i oktober. Ingen ändring av urvalsregeln i efterhand.

**Osäkerhet.** Converted gick från referensens 618 till 631 förstahästträffar. 108 förbättringar och 95 försämringar. Skillnad +0,65 procentenheter med deskriptivt 95-procentigt intervall −0,83 till +2,22. Topp 3 ökade 1,86 procentenheter (+0,39 till +3,31). Log loss sjönk 0,0300 (−0,0431 till −0,0171). Parade omdragningar av hela kalenderdatum, 3 000 gånger. Intervallen korrigerar varken för modellurval, flera jämförelser eller samma häst över flera datum. De bygger på befintliga prognoser utan omträning.

**Täckning.** Minst två rena tider inom de nya reglerna fanns för 7 776 starter direkt (36,30 %) och 15 599 efter omräkning (72,81 %). I december var motsvarande 1 648 och 3 575 av 4 834 (34,09 respektive 73,96 %). Detta är en jämförelse mellan två nya varianter med samma tidsfönster. Överlämningens tidigare täckningsmått använde andra gränser.

**Efterkontroll på utvecklingsdata.** Enbart separat stöd gav 30,49 % topp 1 och 1,9291 log loss. De två tidsmåtten utan separat stödkolumn gav 31,53 % och 1,8992. De innehåller fortfarande dämpning vid tunn historik. Förbättringen tycks främst komma från tidsmåtten. Denna analys tillkom efter urval och påverkar inte frysningen.

## December som tidigare inspekterad diagnostik

460 lopp, 27 datum, 17 banor, tre döda lopp. Referensen lästes direkt ur befintlig fryst fil. Utmanaren frystes i e1ce32b före decemberkörningen. Båda frysta filernas resultat reproducerades separat i [kontrollkörningen](camaro_capacity_audit.py). Träningsperiod för övriga modeller och utmanaren var oktober–november, 1 294 lopp.

| Modell | Topp 1 % | Topp 3 % | Log loss | Brier | Vinnarrank | MRR |
|---|---:|---:|---:|---:|---:|---:|
| uniform | 9,94 | 29,82 | 2,3314 | 0,8973 | 5,754 | 0,2896 |
| extended | 31,52 | 65,54 | 1,9062 | 0,8011 | 3,208 | 0,5225 |
| extended_hist | 30,65 | 65,65 | 1,8881 | 0,7978 | 3,100 | 0,5251 |
| extended_forest | 31,30 | 64,24 | 1,8984 | 0,8010 | 3,126 | 0,5248 |
| extended_blend | 32,17 | 65,22 | 1,8811 | 0,7945 | 3,120 | 0,5304 |
| direct | 31,30 | 64,89 | 1,9043 | 0,8012 | 3,212 | 0,5210 |
| converted | 33,48 | 65,76 | 1,8920 | 0,8020 | 3,145 | 0,5382 |
| opposition | 32,39 | 66,63 | 1,9020 | 0,7998 | 3,165 | 0,5289 |
| full | 32,17 | 67,07 | 1,8873 | 0,8007 | 3,125 | 0,5348 |
| full_hist | 33,26 | 66,63 | 1,8871 | 0,7994 | 3,115 | 0,5368 |
| full_forest | 29,78 | 64,46 | 1,9059 | 0,8049 | 3,186 | 0,5139 |
| full_blend | 33,48 | 68,37 | 1,8704 | 0,7949 | 3,057 | 0,5421 |

Converted satte 154 mot 145 förstahästar, 30 förbättringar och 21 försämringar. Skillnaden var +1,96 procentenheter (−1,07 till +4,97). Topp 3 ökade med bara en viktad träff. Log loss förbättrades med 0,0142 men Brier försämrades med 0,0009. December avgör inget modellval. Ingen effekt på V75 specifikt, lönsamhet eller spiksäkerhet har påvisats.

| Urval | Lopp | Extended topp 1 | Converted topp 1 |
|---|---:|---:|---:|
| Sep–nov auto | 1262 | 30,94 % | 31,02 % |
| Sep–nov volt | 751 | 30,29 % | 31,89 % |
| Sep–nov utan Solvalla | 1801 | 30,82 % | 31,32 % |
| Dec auto | 289 | 31,49 % | 34,26 % |
| Dec volt | 171 | 31,58 % | 32,16 % |
| Dec utan Solvalla | 410 | 32,44 % | 34,63 % |

Ett utvecklingslopp hade okänd metod. Skillnaden var störst vid volt i utvecklingen och auto i december. Undergrupperna ger inget stabilt skäl att specialisera per metod. Utan Solvalla avser bara testurvalet, historik och träning kan innehålla Solvalla.

## Reproduktion och nästa framåtblickande test

Från repots rot, Python 3.12, numpy 2.3.5, scipy 1.17.0, scikit-learn 1.8.0. Sätt P till en privat katalog utanför Git. Första kommandot förutsätter uppackad och verifierad återställningskopia. Utelämna --december för enbart utvecklingsdata.

```bash
python research/camaro_capacity_replay.py "$P/iris_2026_private.jsonl" --december
python research/camaro_capacity_audit.py "$P/iris_2026_private.jsonl"
(cd research && python -m unittest -v test_camaro_capacity test_camaro_capacity_shadow)
```

Nio syntetiska tester godkända. Kontrollerna omfattar bland annat samma dags utfall, framtida data, marknadsfält, dött lopp, minsta stöd för omräkning, tidpunkt för låsning, ändrade startfält och ändrad historik. Två utvecklingskörningar gav samma urval och samma träffmått. Parallell skog gav flyttalsskillnader under 5 × 10⁻¹⁶ i några förlustmått.

Följ fortfarande avsnitt 6 i överlämningen. Uppdatera behörig historik fram till dagen före målomgången och säkra ett officiellt tidsstämplat startfält. Skapa först ordinarie primärlås med oförändrad camaro_shadow.py. Behåll tillräcklig tidsmarginal för extra beräkning och privat beständig lagring. Följande tillägg kontrollerar samma kort, samma historik och samma referenspoäng och skriver en separat fil. Om tiden går ut avstå från tillägget. Låsningarna har ingen oberoende tidsstämpel.

```bash
python research/camaro_capacity_shadow.py lock "$P/history.jsonl" "$P/card.json" "$P/primary.json" "$P/converted.json"
# Efter officiella resultat, utöver ordinarie utvärdering
python research/camaro_capacity_shadow.py evaluate "$P/primary.json" "$P/converted.json" "$P/results.jsonl" "$P/converted-evaluation.json"
```

Samma exkludering av ändrade fält för båda modeller. Spara även missar. Inga spikval i tillägget. Ingen framtida omgång är låst ännu. Ranka först, bedöm därefter spikar från primärmodellen och bygg system sist om det efterfrågas.
