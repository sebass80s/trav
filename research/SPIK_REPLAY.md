# Spikregel för offlinejämförelse

Kör från repo-roten på en sparad `experimental_rank_input`-fil:

```sh
python3 engine/spik_replay.py /privat/trav/sparad-omgang.json
```

Samma startfält, hästpoäng, budget och radpris som originalet. Ingen
uppkoppling, inget facit, inga odds eller streck. Varken hästmodellen eller
originalets systembyggare ändras.

- Lägger vikt vid poängavståndet: en stark tvåa bidrar mer till en gardering
  än en svag tvåa. Spelvärde eller vinstsannolikhet beräknas inte.
- En ensam häst kräver som **teststandard** minst **2 poängs ledning** och
  **60 % datatäckning hos både ettan och tvåan**. Vid lika toppscore blir det
  aldrig spik. Det är tillåtelse att spika, inte ett krav.
- Om budgeten inte räcker med spärrarna visas minsta kostnad enligt regeln,
  utan att gränserna sänks eller budgeten höjs automatiskt.
- Resultatet innehåller originalet, försöket och skälet per avdelning.
  `doubling_utility_multiplier` visar vad två hästar ger jämfört med en
  enligt försöksmåttet, inte hur vinstchansen ändras.

För en känslighetskörning kan du ange `--min-single-gap`,
`--min-single-coverage` och `--scale`. Sätt de två miniminivåerna till noll
för att se poängavståndets effekt utan de hårda spärrarna (delad förstaplats
spikas fortfarande inte). Frys inställningarna före en blind jämförelse.

## Hur den väljer

Vikterna inom ett lopp är exponentiella i avståndet till topphästen, med
standardfaktorn 8 per 100 poäng. De normaliseras och blandas med jämna vikter
i proportion till den saknade täckningen hos den sämre täckta av ettan och
tvåan. Det jämnar ut skillnaderna när underlaget är tunt, men ändrar inte
hästordningen. Systemet maximerar produkten av de valda hästarnas
sammanlagda vikter per avdelning under samma radbegränsning som originalet.
Det är en heuristik. Den säger inget om huruvida poäng eller täckning är
kalibrerade mått på sannolikhet.

## Teknisk återkörning: Halmstad 19 december 2026

Samma hash-låsta PDF och lördagsmodellens rekonstruerade **tryckta** startfält
som i [originalkörningen](https://github.com/sebass80s/trav/actions/runs/49883042685).
Originalets alla sju val återskapades exakt. Originalet spikade i avdelning 3
(324 rader). Med teststandarden blev det ingen spik (320 rader): alla sju
avdelningarnas topp två låg på 50 % minsta täckning. Avdelning 3 föll också
på poängmarginalen (0,565). Utan de två minimispärrarna flyttades spikarna
till avdelning 4 och 5 (324 rader); avdelning 3 garderades även då.
Det är ett känt diagnostikfall, inte en oberoende utvärdering. Inga
resultat användes för att beräkna systemen och inga rådata publicerades.
