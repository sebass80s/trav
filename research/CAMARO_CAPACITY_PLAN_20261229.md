# Camaro | Försöksplan 29 december 2026

Utgångspunkt a291b73. Planen sparas före nya modellresultat. Iris nio arkiv gav 846 Excel-filer, 842 genomförda bandagar, 7 500 lopp, 78 506 starter och 35 banor. Inga importfel eller konflikter. Fyra inställda dagar och tidigare karantän kvarstår. Endast aggregerat i Git. Inga marknadssignaler. Endast vinnarrankning i försöket. Spikval och system kommer senare.

## Hypoteser

1. Bredare tidsunderlag kan ge bättre kapacitetsskattning. Använd rena tider inom 120 dagar, avtagande vikt med 45 dagars halveringstid. Mät typisk och snabb prestation (viktad median och nedre kvartil i s/km). Centrera inom målfältet och dämpa tunn historik. Jämför samma metod och distansband med omräkning mellan band och metoder. Skatta direkt skillnad per häst utifrån egna medianer, sedan median över minst 20 olika hästar, enbart tidigare datum. Inga gissade kategorier eller kedjade länkar.
2. Relativ fart i ett starkt fält kan vara mer värd. Skatta robust tidsavvikelse inom historiskt lopp och distans, kombinera med övriga hästars Elo före historisk start. Utvärdera separat och tillsammans med omräknad kapacitet.
3. Jämför villkorad softmax med histogramgradientboosting, random forest och en lika viktad blandning av softmax och boosting. Samma startfält och featurematris inom jämförelsen, både ordinarie all_extended och samtliga tillägg. Fasta inställningar, ingen sökning. Trädens individuella logits normaliseras per lopp. Inkludera uniform referens.

## Protokoll

- Identiska tvåmånadersfönster som tidigare inför september, oktober och november. Ingen träning på testmånaden. Historik får växa dagligen. Startfält, personal och härledd metod är retrospektiva proxyuppgifter. Inget aktuellt utfall i hästvariablerna. Inga verifierade ID:n, banförhållanden, klasser, raser eller discipliner.
- Jämför mot all_extended med samma rullande träning. Oktober–novembervikterna får inte användas för att bedöma tidigare månader. Kräv högre sammanlagd topp 1, minst lika bra topp 3, lägre log loss samt förbättrad topp 1 minst två av tre månader för separat framtida forskningskandidat. Vid flera väljs lägst log loss. Ingen automatisk befordran.
- Redovisa också Brier, vinnarrank, MRR, täckning, auto/volt, utan Solvalla, parade intervall med hela datum som kluster. Dela utfallsmassan vid dött lopp och använd förväntat utfall vid lika poäng. Studera träffar som vinns och tappas. Flera tester och återanvända månader begränsar bevisvärdet.
- December till och med 27/12 är redan granskad diagnostik. Använd exakt fryst all_extended som referens där. Inga ändringar av befintliga frysningar, första framtidstest, produktionsmotor eller spikregler.
