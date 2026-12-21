# Jämför Camaro-vikter offline

Från repo-roten, med en färdig privat SQLite-import från `historical_pipeline.py`:

```sh
python3 engine/weight_backtest.py /privat/trav/import.sqlite
```

Ändra en kopia av `engine/weight_variants.json` och ange den med `--config`.
Varje variant måste ha alla åtta vikter, med summan 100. Baslinjen läses
alltid från den befintliga motorn. Inga ändringar görs i motorn, databasen,
startlistorna eller facit. Inget nätverk, inga odds och ingen streckprocent.
Programdata används för poängen; resultat används bara för utvärderingen.
Strykningar tas bort ur testfältet utan att poängen räknas om.

- **Top1-kredit:** 1 om vinnaren rankades ensam först, delad kredit vid lika.
- **Vinnarpercentil:** hur stor del av fältet som vinnaren rankades före
  (delad placering ger halv kredit; 50 % är den neutrala referensen).
- **Tillgänglighet:** hur många aktiva hästar som hade respektive faktor,
  hur mycket vikt som saknade data för alla, och hur många lopps rangordning
  som faktiskt ändrades jämfört med baslinjen. Saknad faktor bidrar neutralt.

Standardkörningen visar bara lopp **före** konfigens brytdatum. Det är
utveckling, inte oberoende validering. Historik utan tidsintyg märks i
rapporten. Behåll valt brytdatum och frys exakt en kandidat innan du tittar på
kontrollperioden. Kör sedan samma konfig med `--holdout-candidate NAMN`.
Den kör bara på eller efter brytdatumet med importerade tidsintyg, och lämnar
inga resultatmått om färre än 50 lopp på fem skilda dagar kvalificerar sig.
Gränsen är en spärr mot mycket små stickprov, inte en valideringsgaranti.
Konfigens kontrollsumma följer med rapporten. Skriptet kan inte avgöra om
perioden har inspekterats tidigare; återanvänd inte en öppnad kontrollperiod
för att finjustera och sedan göra anspråk på oberoende resultat.

Exempelvarianterna är små omfördelningar mellan form, motstånd och
galoppsäkerhet. Inga viktförslag aktiveras automatiskt. Resultaten är
rangmått, inte vinstsannolikheter.
