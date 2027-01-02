# Loppstyrd viktning – plan 2 januari 2027

Återanvänd [vintertestets](CAMARO_WINTER_20270102.md) prognoser juli–27 december båda år. Redovisa CatBoost minus Bas separat per år och grupp. Auto/volt, grunddistans under 1900, 1900–2399 eller minst 2400 meter, fält upp till 8, 9–11 eller minst 12, volt med/utan tillägg. Öppen = Bas topppoäng under 25 %, tydlig = minst 40 %, övriga mellan. Kontrollera även tillägg mot alla lopp utan tillägg. Samma tecken båda år är beskrivande. Gruppindelningarna överlappar.

Träna en enda viktfunktion på 2025 års månadsprognoser. CatBoosts andel är sigmoid av intercept plus indikatorer för volt, kort, lång, litet och stort fält, tillägg, öppen och tydlig. Minimera summerad log loss med straff 5/2 gånger summan av kvadrerade koefficienter inklusive intercept för att dämpa osäkra avvikelser från 50/50. Kontroll med enbart intercept. Inga 2026-utfall får styra vikter eller urval. Basmodellerna fortsätter sin normala rullande träning.

Primärt topp 1 under 2026 mot Bas och 50/50. Även topp 3, log loss, Brier, ändrade förstaval, datumparade 95 % intervall och separat de åtta tidigare V75-korten. 75 % CatBoost som ytterligare fast referens. Inga marknadsdata, lås- eller systemändringar. 2026 är redan studerat.
