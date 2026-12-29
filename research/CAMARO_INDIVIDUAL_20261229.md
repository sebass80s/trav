# Camaro | Individuell fart och galopprisk 29 december 2026

**Beslut.** Behåll all_extended och converted oförändrade för det planerade testet före start. Den nya galoppmodellen förbättrar prognosen för galopp. Dess bidrag till vinnarrankningen är litet. Ingen ny spikregel eller systemändring. Inga odds eller streck.

[Försöksplan](CAMARO_GAIT_PLAN_20261229.md) · [Föregående jämförelse och framtidstest](CAMARO_CAPACITY_20261229.md) · [Aggregerade resultat](camaro_individual_metrics_20261229.json)

## Metod

Samma privata januari–27 decemberhistorik med 7 500 lopp. Samma startfält och utfall som tidigare. September–november är återanvänd utveckling, december tidigare inspekterad diagnostik. Två hela föregående månader tränar varje modell. Även vinnarmodellens träningsrader får galoppskattningar från tidigare månader, med början i juli utifrån maj–juni. Hästhistorik uppdateras efter hela datumet. Frysta vikter läses direkt för decemberreferenserna. Samtliga sex centrala mått för båda referenserna reproducerades exakt för utveckling och december.

- Fartprofilen kompletterar converted med näst snabbaste rena omräknade tid relativt dagens fältmedian, spridning kring egen median, andel inom 0,5 s/km från eget bästa samt trend (median av föregående tre minus senaste tre). Minst två rena tider inom 120 dagar för profil, sex för trend. Dämpning n/(n+3) och separata stödvariabler. 15 599 av 21 424 starter hade profil, 3 063 hade trend. Det senare måttet täcker bara 14,3 %. Omräkningen återanvänder tidigare direkta bryggor mellan startmetoder och distansband.
- Galoppbaslinjer är träningsandel och (galopper + 2)/(kända starter + 10). Logistisk regression med historik totalt, senaste fyra och samma metod, mängd känd historik, metod, metodspecifikt spår, distanstillägg samt observerbart kuskbyte. Fartvarianten lägger till omräknad fart och profilen. Okänd status ingår aldrig i galoppmålet. Rangordningen omfattar alla aktiva.
- Risktillägget i vinnarmodellen innehåller både skattad galopprisk med fart och dess produkt med relativ näst snabbaste tid. Det är alltså inget rent test av en ensam risksiffra. Alla varianter har redan tidigare galopphistorik via converted. Ingen automatisk bestraffning av en häst.
- Resultatlistornas fält, personal, spår och härledda startmetod är retrospektiva proxyuppgifter. Verifierade ID:n, banförhållanden, klass, ras och disciplin saknas. Ingen kausal tolkning av kuskbyte, fart eller startspår. Galoppmålet avser registrerad galopp vid känd status. Okänd status kan vara systematiskt avvikande.

## Galopp per start

4 524 galopper bland 21 143 kända starter i utveckling, 281 okända. December hade 937 av 4 782 kända och 52 okända. Lägre är bättre för båda måtten.

| Modell | Brier sep–nov | Log loss sep–nov | Brier dec | Log loss dec |
|---|---:|---:|---:|---:|
| Träningsandel | 0,16827 | 0,51940 | 0,15797 | 0,49598 |
| Utjämnad individuell | 0,15852 | 0,49147 | 0,14660 | 0,46227 |
| Startvillkor och historik | 0,15605 | 0,48490 | 0,14408 | 0,45462 |
| Även fart | 0,15601 | 0,48485 | 0,14400 | 0,45430 |

Startvillkor och historik förbättrade Brier mot individuell andel varje månad. Sammanlagd skillnad −0,00247, parat 95-procentigt datumintervall −0,00331 till −0,00165. Farten gav bara ytterligare 0,000045 lägre Brier och försämrade november något.

### Explorativ efterkontroll

Med en grupp i taget borttagen från modellen utan fart gav senaste fyra starter och tillägg små förbättringar i båda perioderna när de ingick. Kuskbyte gav ingen mätbar fördel här. Spår och metodspecifik historik hjälpte lite under utveckling men försämrade december. Effekterna är villkorade på övriga variabler.

| Skattad risk | Starter sep–nov | Prognos | Utfall | Starter dec | Prognos | Utfall |
|---|---:|---:|---:|---:|---:|---:|
| Under 10 % | 2 190 | 8,6 % | 8,4 % | 424 | 8,6 % | 5,0 % |
| 10 till under 20 % | 9 698 | 14,9 % | 14,7 % | 2 193 | 14,8 % | 12,1 % |
| 20 till under 30 % | 5 406 | 24,5 % | 25,3 % | 1 274 | 24,4 % | 23,6 % |
| 30 till under 40 % | 2 263 | 34,2 % | 34,4 % | 500 | 34,2 % | 31,8 % |
| Minst 40 % | 1 586 | 50,2 % | 48,3 % | 391 | 50,3 % | 48,8 % |

Modellen skiljer riskgrupper men överskattar december i samtliga fem. Ingen riskgräns för spikar införs.

## Vinnarrankning

| Modell | Topp 1 sep–nov | Topp 3 | Log loss | Brier | Topp 1 dec | Topp 3 dec |
|---|---:|---:|---:|---:|---:|---:|
| all_extended | 30,69 % | 62,54 % | 1,92904 | 0,80736 | 31,52 % | 65,54 % |
| converted | 31,33 % | 64,40 % | 1,89899 | 0,79854 | 33,48 % | 65,76 % |
| converted + profil | 31,73 % | 64,65 % | 1,89588 | 0,79744 | 32,17 % | 65,98 % |
| converted + risk | 31,43 % | 64,35 % | 1,89925 | 0,79859 | 33,48 % | 65,76 % |
| converted + båda | 31,78 % | 64,60 % | 1,89566 | 0,79738 | 32,61 % | 65,98 % |

På 2 014 lopp gav båda tilläggen 45 förbättringar och 36 försämringar i topp 1 mot converted. Nettot +0,45 procentenheter har intervall −0,44 till +1,30. Utan Solvalla steg topp 1 från 31,32 till 31,98 %. September och oktober förbättrades, november tappade en vinnare. I december gav båda tilläggen 150 mot 154 av 460 vinnare. Enbart risktillägget gav +2 i utveckling och ±0 i december. Nästan hela förbättringen i utveckling kommer alltså redan med fartprofilen.

Förväntad träff vid lika poäng och delad utfallsvikt vid dött lopp. 3 000 parade omdragningar av datum. Deskriptiva intervall utan omträning eller korrigering för flera försök och återkommande hästar. Ingen särskild V75-validering.

## Reproduktion

Från research med privat sökväg i HISTORY och samma miljö som föregående jämförelse.

```bash
python camaro_individual.py "$HISTORY" --december
python camaro_gait_diagnostic.py "$HISTORY"
python -m unittest test_camaro_individual test_camaro_capacity test_camaro_capacity_shadow
```

Utelämna --december i första kommandot för enbart utvecklingskörning. Andra kommandot ger efterkontrollen. 13 tester passerade. Nästa jämförelse bör pröva längre träningsfönster för vinnarrankningen med och utan fartprofil, samtidigt som ordinarie framtidstest lämnas orört.
