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
- Minst **en spik** krävs inom den angivna budgeten (200 kr för vår rad).
  En spik märks som godkänd om ettan leder med minst **2 poäng** och både
  ettan och tvåan har minst **60 % datatäckning**. Delad förstaplats
  räknas inte som godkänd. Trösklarna är testvärden, inte validerade mått.
- När budgeten och spikkravet inte kan uppfyllas med enbart godkända spikar,
  tillåts så få **tvingade spikar** som möjligt. Bland lösningar med lika
  många tvingade spikar prioriteras färre delade förstaplatser. Varje
  tvingad spik visas med orsaken (`single_rule`, `single_blockers`).
  Budgeten höjs aldrig. Vid delad förstaplats är lägre startnummer en
  deterministisk skiljeregel, inte ett styrkebesked.
- Resultatet innehåller originalet, försöket och skälet per avdelning.
  `doubling_utility_multiplier` visar vad två hästar ger jämfört med en
  enligt försöksmåttet, inte hur vinstchansen ändras.

För en känslighetskörning kan du ange `--min-single-gap`,
`--min-single-coverage` och `--scale`. Sätt de två miniminivåerna till noll
för att se poängavståndets effekt utan de två trösklarna. Kravet på minst
en spik kvarstår. Frys inställningarna före en blind jämförelse.

## Hur den väljer

Vikterna inom ett lopp är exponentiella i avståndet till topphästen, med
standardfaktorn 8 per 100 poäng. De normaliseras och blandas med jämna vikter
i proportion till den saknade täckningen hos den sämre täckta av ettan och
tvåan. Det jämnar ut skillnaderna när underlaget är tunt, men ändrar inte
hästordningen. Efter prioriteringen av godkända spikar maximerar systemet produkten av
de valda hästarnas sammanlagda vikter per avdelning under samma
radbegränsning som originalet.
Det är en heuristik. Den säger inget om huruvida poäng eller täckning är
kalibrerade mått på sannolikhet.

## Teknisk återkörning: Halmstad 19 december 2026

Samma hash-låsta PDF och lördagsmodellens rekonstruerade **tryckta** startfält
som i [originalkörningen](https://github.com/sebass80s/trav/actions/runs/49883042685).
Originalets alla sju val återskapades exakt. Originalet spikade i avdelning 3
(324 rader). Med kravet på minst en spik garderades avdelning 3 och #14 i
avdelning 4 blev ensam tvingad spik (320 rader, 192 kr på budget 200 kr).
Den spiken hade 11,74 poängs ledning men endast 50 % minsta täckning i
toppduon. Ingen avdelning nådde täckningskravet.
Det är ett känt diagnostikfall, inte en oberoende utvärdering. Inga
resultat användes för att beräkna systemen och inga rådata publicerades.
