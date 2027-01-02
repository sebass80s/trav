# Camaro 2Y och CatBoost – plan 2 januari 2027

Återanvänd [samma månadsprognoser](CAMARO_BOOST_20270102.md) och verifiera mot sparade mått. Viktat aritmetiskt medel med 25, 50 respektive 75 % CatBoost och resten Bas. Primärt topp 1 över 3 955 lopp. Särredovisa juli–november, december och överlappande V75. Kontrollera topp 3, log loss, Brier och datumparade intervall. Ingen optimering eller ny frysning.

Jämför Bas förstahäst när modellerna är eniga respektive oeniga. Jämför också inom fem procentenheters intervall av Bas topppoäng med överlappsvikter n0*n1/(n0+n1), både rå träffskillnad och skillnad efter avdrag för prognos. Datumbootstrap. I oeniga lopp redovisas också CatBoosts träffar.

Separat spikdiagnos efter rankning på verifierade V75 och V85. Två högsta förstahästarna per modell. Prova även Bas med förtur för samsyn inom tre procentenheter från högsta återstående poäng vid vardera valet. Ingen häst flyttas inom lopp av spikregeln. Inga streck, odds eller system. Historiken är redan studerad.
