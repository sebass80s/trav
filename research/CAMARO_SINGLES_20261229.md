# Camaro | Antal spikar och lås, 29 december 2026

**Beslut.** Två spikar kvarstår som jämförelse i simulatorn. Ingen fast regel införs för verkliga omgångar. Tre spikar gav två olika V85-fullträffar för 6p_soft vid taket 400 kr, men alla tre spikarna höll bara 3 av 29 gånger. Ingen av kontrollmodellerna fick åtta rätt med tre spikar. V75 gav ingen sjua.

[Plan före test](CAMARO_SINGLES_PLAN_20261229.md) · [Simulator](camaro_singles.py) · [Resultat](camaro_singles_metrics_20261229.json) · [V75-underlag](CAMARO_V75_20261229.md) · [V85-underlag](CAMARO_V85_20261229.md)

## Jämförelse

Samma 8 svenska V75 och 29 svenska V85 som tidigare, 60 respektive 50 öre per rad. 6p_soft är sex månaders softmax med fartprofil. Converted och extended är tvåmånaderskontroller med ursprungliga frysta decemberparametrar. Historisk återspelning med redan inspekterade perioder, slutliga fält och härledd metod. Ingen insats eller marknadsinformation. Resultat är bäst antal rätt på en rad per system. Vid dött lopp räcker valfri vinnare.

Ranka alla hästar och sortera sedan unika förstahästar efter topppoäng. De fasta strategierna tar de första en, två eller tre. Låset spikar första kandidaten och tar exakt två hästar i andrakandidatens lopp. Övriga garderade lopp får minst två. Dynamisk strategi tar upp till tre med minst 0,40 i normaliserad poäng. Ingen kvalificerad ger avstående. Tröskeln är ett förhandsvalt försök och poängen är inte validerad vinstsannolikhet.

Först därefter maximeras produkten av täckta poängandelar under budgettaket med dynamisk programmering. Garderingarna kan flyttas när budgeten ändras. Budgetar är hypotetiska. Totalt 1 485 systemberäkningar inklusive sammanfallande val och kontrollmodeller. Detta är inte 1 485 oberoende försök.

## Primärmodell

Varje serie anges för 100 / 200 / 400 kr. Nära eller full betyder minst sex på V75 respektive sju på V85. Snitt och kostnad avser endast simulerade omgångar.

| Spel | Regel | Omgångar | Snitt rätt | Nära eller full | Full | Total kostnad kr |
|---|---|---:|---|---|---|---|
| V75 | En | 8 | 3,25 / 3,62 / 3,50 | 1 / 1 / 1 | 0 / 0 / 0 | 758,4 / 1526,4 / 3100,8 |
| V75 | Två | 8 | 3,50 / 3,50 / 3,62 | 1 / 1 / 1 | 0 / 0 / 0 | 762,0 / 1548,0 / 3085,2 |
| V75 | Tre | 8 | 3,25 / 3,25 / 3,62 | 1 / 1 / 1 | 0 / 0 / 0 | 770,4 / 1540,8 / 3089,4 |
| V75 | Lås | 8 | 3,25 / 3,62 / 3,62 | 1 / 1 / 1 | 0 / 0 / 0 | 758,4 / 1524,0 / 3096,0 |
| V75 | Dynamisk | 2 | 2,50 / 3,00 / 3,00 | 0 / 0 / 0 | 0 / 0 / 0 | 192,0 / 386,4 / 772,8 |
| V85 | En | 29 | 3,90 / 4,07 / 4,31 | 1 / 2 / 2 | 0 / 0 / 1 | 2784,0 / 5568,0 / 11264,0 |
| V85 | Två | 29 | 3,79 / 4,03 / 4,41 | 1 / 1 / 2 | 0 / 1 / 1 | 2784,0 / 5632,0 / 11354,0 |
| V85 | Tre | 29 | 3,76 / 4,17 / 4,41 | 1 / 2 / 3 | 1 / 1 / 2 | 2814,0 / 5685,0 / 11359,0 |
| V85 | Lås | 29 | 3,90 / 4,07 / 4,31 | 1 / 2 / 2 | 0 / 0 / 1 | 2784,0 / 5568,0 / 11264,0 |
| V85 | Dynamisk | 18 | 3,83 / 4,00 / 4,44 | 1 / 1 / 1 | 0 / 0 / 1 | 1728,0 / 3464,0 / 7052,0 |

### V85

En spik höll 15 gånger, två höll 4 och tre höll 3. På 400 kr gav tre jämfört med två spikar fler rätt i sju omgångar, färre i åtta och lika i fjorton. Båda strategierna fick 128 rätt sammanlagt. Två fullträffar för tre spikar förklaras av två omgångar på samma bana.

| Omgång | En spik | Två spikar | Tre spikar | Lås | Dynamisk |
|---|---|---|---|---|---|
| [Jägersro 25 augusti](https://statyr.com/sv-se/v85/2026-08-25) | 7/7/8 | 7/8/8 | 8/8/8 | 7/7/8 | 7/7/8 |
| [Jägersro 21 november](https://statyr.com/sv-se/v85/2026-11-21) | 5/5/5 | 5/5/6 | 6/7/8 | 5/5/5 | 5/5/6 |

Tre spikar på Jägersro den 21 november låg i avdelning 1, 2 och 4. Vid 100 kr missades avdelning 3 och 6. Vid 200 kr täcktes även avdelning 3. Vid 400 kr blev bredderna 1 × 1 × 4 × 1 × 2 × 4 × 5 × 5 = 800 rader, med alla vinnare täckta. Båda Jägersrofallen kontrollerades dessutom genom fullständig uppräkning av alla tillåtna garderingsbredder för tre spikar vid samtliga tre tak. Samma lösning som i simulatorn. Historisk utdelning är inte en beräkning av vad ett extra system hade gett.

Låset räddade andrakandidatens lopp åtta gånger. Förstaspiken och låset höll samtidigt nio gånger mot fyra med två spikar. På andra avdelningar vann/förlorade låset 0/5, 1/8 och 1/12 träffar vid respektive budget. Netto +3, +1 och −3 träffar över 29 omgångar. Låset och vanlig enspiksstrategi gav samma antal rätt omgång för omgång för 6p_soft.

Dynamisk regel valde en spik nio gånger, två nio gånger och avstod elva gånger. På samma 18 omgångar gav den 69/72/80 rätt sammanlagt jämfört med 69/74/80 för två spikar. Ingen tydlig fördel.

### V75

En spik höll i tre omgångar och två i två. Tre spikar höll aldrig för någon av de tre modellerna. Dynamisk regel för 6p_soft valde en spik i två omgångar och avstod sex. På dessa två gav den 5/6/6 sammanlagda träffar mot 6/7/8 för två spikar. Den avstod bland annat Bollnäs där samtliga fasta alternativ nådde sex rätt. Låset räddade andrakandidatens lopp en gång men gav aldrig fler än sex rätt.

## Kontroll och reproduktion

Converted fick en V85-åtta med två spikar vid 400 kr, extended ingen oavsett regel. Resultattabellerna i JSON innehåller samtliga modellers fördelningar och parade jämförelser med två spikar. För primärmodellen ingår dessutom omgångarnas utfall per tak i stigande budgetordning. Saknad dynamisk post betyder avstående.

Kör från research med samma privata historik som i V75-rapporten.

```bash
python camaro_singles.py "$HISTORY"
python -m unittest test_camaro_singles test_camaro_v85 test_camaro_v75 test_camaro_offset test_camaro_errors test_camaro_windows test_camaro_individual test_camaro_capacity test_camaro_capacity_shadow
```

34 tester passerade. Alla system höll budget. Alla 333 jämförelser med två spikar reproducerade tidigare radantal och rätt. Full omkörning från privat JSONL gav identiskt resultat med sparade prognoser. Frysta filer är oförändrade. Nästa prövning bör logga varianterna sida vid sida före start på nya omgångar utan att justera budget eller välja strategi efter facit.
