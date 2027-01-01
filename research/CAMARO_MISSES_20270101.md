# Camaro • tre missar på Axevalla och 2 474 historiska lopp

Beslut 1 januari 2027. Behåll de frysta modellerna. Lägg till kontroll av historiktäckning före nästa prognos. Testa därefter om farttrend ska behandlas olika när tiderna är direkt jämförbara respektive enbart omräknade. Inga ändrade spikregler eller system. Ingen marknadsinformation.

[Prognos och utfall](CAMARO_AXEVALLA_20261231.md) · [Analys](camaro_misses.py) · [Historiska mått](camaro_misses_metrics_20270101.json) · [Programkontroll](camaro_program_audit.py)

## Efteranalys av vinnarrankningen

Följande är efterhandsdiagnostik. Endast 2c och 6p i tabellen ingick i den låsta prognosen. Alla fyra använder samma villkorade softmax och omräkning av tider. Siffran anger träningsmånader och p lägger till sex profilvariabler. Modellerna skattas om vid varje ändring. Effekterna på rang är inte additiva.

| Avdelning | 2c | 2p | 6c | 6p | Gap till fyran i 6p, poäng |
|---|---:|---:|---:|---:|---:|
| 3 | 9 | 8 | 9 | 9 | 5,55 |
| 4 | 12 | 10 | 8 | 9 | 7,43 |
| 7 | 4 | 7 | 7 | 9 | 3,39 |

- Avdelning 3. Två direkt jämförbara tider av fem. Samma bana, distans och startmetod gav seger och andraplats i två tidigare starter. Den största negativa skillnaden mot förstahästen var 20 meters tillägg (−0,664 på logaritmisk skala). Spår och segerhistorik drog också ned. Direkt jämförbar råtid bidrog positivt. Samtliga fyra varianter gav mellan 4,88 och 5,03 poäng.
- Avdelning 4. Inga aktiva starter i privatarkivet men 20 starter under året och fyra vinster i programmet, varav två på de senaste tre. Även låg täckning för kusk och tränare bidrog negativt mot ettan. När de två täckningsvariablerna utelämnades vid omträning blev vinnaren sjua. Historisk log loss försämrades i båda perioderna. Ingen generell bonus för saknade uppgifter.
- Avdelning 7. Alla sex tider i 120-dagarsprofilen var omräknade. Den äldre starten över lång distans i volt låg utanför fönstret. Markeringen för känd trend vid minst sex tider gav −0,252 mot ettan, medan näst bästa tid gav +0,125. Tillägget var den största negativa skillnaden även här. Utan markeringen för känd trend blev vinnaren femma efter omträning. Samtidigt sjönk topp 1 från 32,55 till 32,45 procent under utveckling och från 33,48 till 33,26 i december. Ingen grund för att ta bort markeringen nu.

Bidragen är skillnader mellan vinnaren och respektive 6M-etta med övriga koefficienter fixerade. De visar hur modellen räknade och förklarar inte varför hästarna vann.

## Rullande jämförelse

Träna på två eller sex hela föregående månader, använd endast tidigare datum för hästhistorik. September–november är utveckling. December till den 27:e har redan inspekterats. Båda är explorativa och har slutliga startfält och härledda startmetoder. Axevallas syntetiska platsmarkeringar används aldrig i träning eller historiska mått. De 89 poängen per låst jämförelsemodell, Converted och 6M, reproducerades inom 1e-10.

| Period | Modell | Topp 1 % | Topp 3 % | Nia eller sämre % | Log loss |
|---|---|---:|---:|---:|---:|
| Sep–nov, 2 014 | 2c | 31,33 | 64,40 | 4,54 | 1,8990 |
| | 2p | 31,73 | 64,65 | 4,59 | 1,8959 |
| | 6c | 32,35 | 66,04 | 4,54 | 1,8787 |
| | 6p | 32,55 | 66,46 | 4,39 | 1,8766 |
| Dec, 460 | 2c | 33,48 | 65,76 | 4,67 | 1,8920 |
| | 2p | 32,17 | 65,98 | 4,67 | 1,8892 |
| | 6c | 32,83 | 66,20 | 3,04 | 1,8575 |
| | 6p | 33,48 | 67,28 | 3,26 | 1,8523 |

Profilens skillnad i topp 1 vid sex månader var +0,20 procentenheter i utveckling (parat 95-procentigt bootstrapintervall −0,45 till +0,84) och +0,65 i december (−1,07 till +2,49). 3 000 drag med datum som enhet. Inga säkra förbättringar. Lika rank och delade segrar fördelas proportionellt. Nia eller sämre påverkas av fältstorlek. I fält med minst tolv hästar var andelen för 6p 8,45 respektive 5,41 procent.

## Volt och omräkning

I volt med tillägg (638 respektive 147 lopp) var 6c mot 6p på topp 1 30,96 mot 31,11 procent och 33,33 mot 32,65 procent. Andel vinnare nia eller sämre var 5,56 mot 5,72 respektive 2,72 mot 4,08. Med högst 20 meter tillägg var den sistnämnda andelen 5,11 mot 5,33 och 2,68 mot 3,57. Vid längre tillägg 6,74 mot 6,74 och 2,86 mot 5,71, med bara 35 sådana lopp i december.

Totalt fick tilläggshästar 354,4 förväntade vinster mot 310,5 observerade under utveckling, 81,7 mot 69,5 i december. Att minska alla tilläggsavdrag vore därför svårt att motivera. Hästar med noll direkta och minst tre omräknade tider vann 251 mot 240,1 förväntade i utveckling och 58,5 mot 70,0 i december. Riktningen skiftar.

## Datatäckning och nästa försök

[Program före start](https://msa.veikkaus.fi/totopdf/ohjelmatiedot_ruotsi.AX_31.12.2026.pdf). Av 89 aktiva namn hade 65 samma årsantal, 24 färre i arkivet och ingen fler. Skillnaden summerade till 139 starter, varav 54 för de tre helt utan träff. Det är en differens mellan källor. Länder, tävlingsurval, datumgränser och namnmatchning kan alla påverka. Även svenskregistrerade hästar kan ha tävlat utomlands.

Historiskt vann hästar med noll modellhistorik och landskod i namnet 46 av 372 starter mot 41,5 förväntade samt 11 av 72 mot 8,3 i december. Noll modellhistorik kan även bero på tvetydiga namn. Landskod är inget mått på tävlingsland. Inga generella poängjusteringar.

Nästa test bör samla program före start för samtliga deltagare, verifiera identitet och tävlingsdatum och hålla kompletteringar åtskilda från officiella svenska resultat. Testa separat om trendens bidrag varierar med antal direkta tider. Jämför samma lopp mot fryst 6M på topp 1, topp 3 och log loss innan spikval eller system ändras.

## Reproduktion

Kör privat i research. Programkontrollen kräver text i läsordning från detta årsskiftesprogram med Yht-rad följd av hästnamn. Matchning underkänns vid saknade eller tvetydiga namn. Den läser endast årsantal och vinster. Ingen automatisk import i modellen.

```bash
python camaro_misses.py "$HISTORY" "$LOCK" > "$PRIVATE/diagnostic.json"
python camaro_program_audit.py "$LOCK" "$PROGRAM_TEXT" > "$PRIVATE/coverage.json"
python -m unittest discover -p 'test_camaro*.py'
```

I aggregerad JSON följer medelvärden ordningen models och metrics. Intervallen gäller 6p minus 6c samt 6p minus 2p. coverage anger starter, vinnarvikt, summerad 6p-poäng och vinnarvikt med minst åtta strikt högre poäng. sensitivity anger 6p, utan markering för känd trend, utan täckning för kusk och tränare. Inga individposter ingår.
