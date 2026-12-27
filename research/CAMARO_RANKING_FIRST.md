# Camaro — ranking först, spikval därefter (2026-12-27)

Kalle godkände efter Örebro-omgången följande arbetsordning: **ranka vinnarna i varje lopp, välj sedan de bästa kandidaterna som spikar.** Detta är en konkretisering av [låsta principer](CAMARO_DOCTRINE.md), inte en ändring av modellvikter eller produktionskod.

## 1. Örebro: varför vi byter forskningsfokus

Vinnare rapporterade av Kalle i chatten (officiell resultatlista ännu ej verifierad här). Jämförelse med frysta pre-race-poäng, ursprunglig 0.2c och nationell startreferens + bridge-median:

| Avd | Vinnare | Ursprunglig rank | Ny rank | Original C hade med | Nationell guard hade med |
|---|---:|---:|---:|---|---|
| 1 | 7 | 3 | 7 | Ja | Nej |
| 2 | 5 | 7 | 3 | Nej | Nej |
| 3 | 7 | 7 | 4 | Nej | Ja |
| 4 | 9 | 3 | 3 | Nej | Ja |
| 5 | 7 | 2 | 3 | Ja | Nej |
| 6 | 5 | 6 | 6 | Nej | Nej |
| 7 | 2 | 8 | 11 | Nej | Nej |

Båda systemkandidaterna 2/7, båda rankningarna 0/7 rankettor och 3/7 topp tre. Detta enda utfall kan inte validera eller förkasta en feature. Nationell guard: 0/3 spikar. Kalle observerade att spikarna i avd 1 och 5 galopperade; ingen slutsats om hur de skulle ha placerat sig felfria.

- Avd 1: #11 hade 2 galopper på 4 kända starter inom 90 dagar, #7 hade 0 på 3. Båda hade samma bästa normaliserade tid; medianhastigheten gav #11 fördel.
- Avd 5: #6 hade 0 galopper på endast 2 kända starter (100 gångartspoäng); #7 1 på 4. Samma normaliserade medianhastighet. En rå andel på 100% är inte bevis för låg risk.
- Avd 4: vinnaren #9 hade 3 galopper på 5 kända starter. Riskfaktorer ska undersökas, inte ge ett automatiskt generellt diskvalificeringskrav.
- Avd 7: vinnaren #2 var sist i uppdaterad rank, trots bästa normaliserad tid 72,3 s/km i förhandsunderlaget; median 73,0 s/km. Undersök valet av hastighetsmått, jämförbarhet, täckning och motstånd.

Frysningarna [före start](OREBRO_20261227_PRE_RACE.md) och [spårreferens](OREBRO_20261227_START_REFERENCE.md) ska inte skrivas om. Officiell slutverifiering och faktisk kupong/utdelning kvarstår.

## 2. Steg A — vinnarrankning per lopp (prioritet nu)

- Ranka samtliga aktiva hästar oberoende av spelform, budget, odds och streck.
- Jämför först oförändrad 0.2c med frysta experiment: med/utan bridge-hastighet och med/utan startreferens. Testa därefter nya featurehypoteser på träningsdata, inte genom att anpassa till Örebro.
- Redovisa top-1/top-3, vinnarrank, mean reciprocal rank, täckning, urvalsstorlek, uniform jämförelse och osäkerhet; hantera delade placeringar explicit och redovisa alla lopp inklusive saknade data. Jämför samma lopp/aktiva fält.
- Prioritera djupare auktoriserad historik, stabila ID:n och olika banor; kronologiskt orört holdout samt separat verklig banholdout. Marknadsdata eventuellt separat extern benchmark, aldrig input.
- Undersök bästa tid, median, robust övre kapacitet, färskhet/trend, jämförbara distanser/metoder och klass. Ingen metod väljs för att den hade hittat just dagens vinnare.
- Separera kapacitet och tillförlitlighet som hypotes. Testa galoppsannolikhet med antal kända starter (t.ex. empirisk Bayes/shrinkage mot uppskattad population), typ av start, tillägg och osäkerhet. Undvik att tolka 0 av 2 som riskfrihet. Galopp är inte nödvändigtvis samma sak som förlust; skatta relationen empiriskt.
- Först efter oberoende stöd: kalibrera vinstsannolikheter per lopp med rimlig sannolikhetssumma och utvärdera held-out log loss/Brier, kalibrering och undergrupper. Ordinalpoäng är dessförinnan inte sannolikheter.

## 3. Steg B — spikkandidater efter rankning

Ranka loppens topphästar som möjliga spikkandidater separat från hästrankningen. Forskning om stabilitet: marginal mot nästa häst, tillgängliga och jämförbara observationer, tillförlitlighet och osäkerhet, robusthet mot rimliga modellvarianter. Utfallet jämförs med befintliga Iris guard- och ordinal C-regler på fryst, oberoende holdout; samma antal valda spikar och redovisa också andel lopp som kvalificeras. Inga nya numeriska trösklar beslutade idag. En kvalificerad kandidat är inte säker. Välj inte en tvingad spik enbart för att få systemet att passa budget; om ingen kandidat uppfyller en framtida validerad regel redovisa det uttryckligen.

## 4. Steg C — kupong sist

Först när A och B har oberoende stöd: välj gardering och antal rader inom användarens explicit angivna budget och radpris. Bevara frysta varianter och datum. Ingen automatisk insats eller höjning. Ingen produktionsändring genom denna arbetsplan.

**Nästa arbetsuppgift:** samla och validera ett större historiskt underlag med tillräcklig galopp- och hastighetshistorik, bygg reproducerbar rankningsbenchmark och jämför oförändrade baslinjer. Avvakta ny kupongoptimering.

## Första benchmark klar
[75-lopps jämförelse av sex rankningsvarianter](CAMARO_RANKING_BENCHMARK_20261227.md). Medianhastighet höjer top1 i hela urvalet, men inte utanför Solvalla. Ingen produktionsändring; nästa gate är ny oberoende data.

## Galopprisk: första diagnostik klar
[Antalsmedveten galopprisk, 515 historiska pseudo-mål och 75 lopps rankreplay](CAMARO_GAIT_RESEARCH_20261227.md). Utjämning förbättrade den råa galoppfrekvensens Brier, men slog inte populationsbaslinjen och förbättrade inte vinnarrankningen konsekvent. Ingen adoption. Djupare, oberoende data med verifierade galoppflaggor och ID:n är nästa gate.
