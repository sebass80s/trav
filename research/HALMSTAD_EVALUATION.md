# Halmstad 2026-12-19 – fryst forskningspilot
Datum 2026-12-16. Utvärdering utan ytterligare spelinsatser.
Lokal fil pilot_combined.csv, 92 rader, SHA256 f1a314b43498bf2f74c0c3bb8b84a3bab84b251a31211f52d5aa9d577b833706.
Filen finns som tidigare chattbilaga, inte i publikt repo. Kontrollsumman låser exakt filinnehåll; den bevisar inte källdatans korrekthet.

## Datakontroll
uncertainty.py kördes lokalt på CSV. 92 unika hästnummer inom 7 lopp, kontrollerade antal och konsistens mellan form-, tids-, galopp- och prisfält. 245 aktuella prestationer, 30 galoppmarkeringar. Fördelning av antal aktuella starter: n=0:2, n=1:7, n=2:11, n=3:72.
55 hästar har minst två aktuella starter utan galopp (11 med två, 44 med tre).
95% Wilsonintervall för observerad galoppandel: 0/2 ger övre gräns 65,8%, 0/3 ger 56,1%. Antaganden om oberoende och konstant sannolikhet är förenklingar, inte verifierade.
18 hästar har både form och minst två jämförbara tider; 17 har dessutom minst två prisuppgifter.
Sex syntetiska Wilsonkontroller passerade lokalt.

## Utvärdering
evaluate_pilot.py kördes lokalt med syntetiska testfall för lika värden, lägre tid, saknad vinnardata, felaktiga vinnarnummer och dubbletter. Vid officiellt utfall krävs CSV race,winner och verifierad SHA256. Enskilda features utvärderas genom andelen observerade motståndare som vinnaren överträffar, med halva poäng för lika värden. Medelvärde över utvärderingsbara lopp. 0,5 motsvarar slumpmässig ordning inom observerat fält. Rapporterar täckning; saknade vinnare eller inga jämförbara konkurrenter ger ej utvärderingsbart lopp. Strykningar måste kontrolleras separat och dött lopp hanteras manuellt. Urvalsproblemet gör att resultaten inte kan generaliseras till hela fältet.
Fördefinierade variabler: form och galopp (minst två aktuella starter), median jämförbar km-tid (minst två tider, lägre bättre), median förstapris (minst två priser, högre prisnivå som hypotes). Sistnämnda är en proxy, inte faktisk motståndarkvalitet.
Ingen sammansatt modell eller sannolikhetskalibrering. Inga verkliga utfallsdata ännu.

## Nya källkontroller
https://travlogik.se/banor/halmstad/ redovisar spårstatistik från 700 lopp sedan 2024-12-17. Benämningen andel segrar och summan över autospår är inte entydiga; nämnare per spår saknas. Inte infört som modellvariabel.
https://farsanstrav.se/kuskar/ och /tranare/ visar start- och segertal, men perioden och geografisk täckning är inte verifierad på listnivå. Ej infört.
https://www.halmstadtravet.com/ redovisar championligor för ett fåtal kuskar/tränare men inte komplett aktuell stallform. Officiell bana anger restriktioner för kopiering av hästsportinformationen. Ingen rådata återpubliceras eller automatisk masshämtning.
Inga ändringar av vikter eller main. Nästa empiriska kontroll kräver att loppen faktiskt körts, samt verifierade resultat och eventuella strykningar.
