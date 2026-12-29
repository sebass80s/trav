# Camaro | Träningsperiod och enighet 29 december 2026

**Beslut.** Behåll frysta all_extended och converted för det första framåtblickande testet enligt [protokollet](CAMARO_CAPACITY_20261229.md). Ingen ny spikregel. Den mest intressanta fortsättningen är att jämföra sex månaders softmax med fartprofil på nya lopp. Den hade högst topp 1 och lägst log loss och Brier under utveckling, men är vald bland många försök.

[Försöksplan](CAMARO_WINDOWS_PLAN_20261229.md) · [Kod](camaro_windows.py) · [Alla mått](camaro_windows_metrics_20261229.json)

## Vinnarrankning

Samma 2 014 lopp under september–november. 460 tidigare inspekterade decemberlopp redovisas separat. Varje modell tränas om inför varje månad med två, fyra eller sex hela föregående månader. Hästhistorik börjar i januari och uppdateras efter hela datum. Endast träningsfönstret ändras inom varje modell. Antal träningslopp för september, oktober, november och december var 1 481/1 485/1 425/1 294 vid två månader, 2 954/2 949/2 906/2 779 vid fyra och 4 163/4 355/4 379/4 243 vid sex.

Första siffran anger månader. c står för converted och p lägger till [fartprofilen](CAMARO_INDIVIDUAL_20261229.md). soft avser villkorad softmax, hist histogramgradientboosting och blend deras aritmetiska medel efter normalisering per lopp. Inga nya riskvariabler eller marknadssignaler. December för extended och 2c_soft använder de frysta filerna direkt. Extended, 2c_soft och 2p_soft reproducerade föregående sex rankmått exakt i båda perioderna.

| Modell | Topp 1 % | Topp 3 % | Log loss | Brier | Dec topp 1 % | Dec topp 3 % |
|---|---:|---:|---:|---:|---:|---:|
| 2c_blend | 31,80 | 65,84 | 1,8952 | 0,7974 | 33,91 | 68,15 |
| 2c_hist | 30,71 | 64,95 | 1,9268 | 0,8064 | 31,96 | 66,52 |
| 2c_soft | 31,33 | 64,40 | 1,8990 | 0,7985 | 33,48 | 65,76 |
| 2p_blend | 31,80 | 66,14 | 1,8907 | 0,7961 | 32,83 | 67,50 |
| 2p_hist | 30,71 | 64,50 | 1,9238 | 0,8054 | 32,61 | 65,87 |
| 2p_soft | 31,73 | 64,65 | 1,8959 | 0,7974 | 32,17 | 65,98 |
| 4c_blend | 32,10 | 66,34 | 1,8860 | 0,7943 | 32,83 | 67,83 |
| 4c_hist | 31,68 | 65,42 | 1,9173 | 0,8026 | 32,39 | 66,20 |
| 4c_soft | 31,65 | 66,14 | 1,8827 | 0,7941 | 34,57 | 65,54 |
| 4p_blend | 32,20 | 66,88 | 1,8839 | 0,7938 | 34,57 | 67,72 |
| 4p_hist | 31,68 | 64,82 | 1,9166 | 0,8027 | 34,57 | 65,54 |
| 4p_soft | 32,30 | 66,53 | 1,8806 | 0,7933 | 34,35 | 66,52 |
| 6c_blend | 32,40 | 65,84 | 1,8864 | 0,7950 | 33,70 | 68,48 |
| 6c_hist | 32,00 | 64,52 | 1,9202 | 0,8043 | 33,26 | 67,61 |
| 6c_soft | 32,35 | 66,04 | 1,8787 | 0,7936 | 32,83 | 66,20 |
| 6p_blend | 32,20 | 65,76 | 1,8857 | 0,7946 | 34,35 | 68,26 |
| 6p_hist | 31,75 | 64,65 | 1,9220 | 0,8043 | 33,48 | 67,17 |
| 6p_soft | 32,55 | 66,46 | 1,8766 | 0,7929 | 33,48 | 67,28 |
| extended | 30,69 | 62,54 | 1,9290 | 0,8074 | 31,52 | 65,54 |

**Planerad huvudjämförelse.** 6p_blend mot 2c_soft förbättrade topp 1 med 0,87 procentenheter (95 % −0,55 till +2,30). Log loss sjönk 0,0133 (−0,0226 till −0,0035). Utan Solvalla, 1 801 lopp, steg topp 1 från 31,32 till 32,07 %. I december blev det 158 mot 154 träffar. Huvudjämförelsen ändrar flera saker samtidigt.

**Enbart längre träning.** 6c_soft mot 2c_soft höjde topp 1 från 31,33 till 32,35 % (skillnadsintervall −0,14 till +2,18 procentenheter). Topp 3 ökade 1,64 procentenheter (+0,46 till +2,84). December gav tre färre förstahästträffar men lägre log loss. För blandningen med profil gav sex i stället för två månader bara +0,40 procentenheter i topp 1 och något sämre topp 3 under utveckling.

**Bästa observerade topp 1.** 6p_soft slog 2c_soft i september (32,36 mot 31,81 %), oktober (33,26 mot 31,06 %) och november (31,92 mot 31,07 %). December gav lika många rätt, 154 av 460. Blandningen med sex månader och profil hade högre log loss än motsvarande softmax i utvecklingen men lägre i december. Ingen säker generell fördel för blandningar.

## Enighet efter rankning

För 6p_blend valde softmax och boosting samma etta i 1 473 lopp (35,54 % rätt). I 541 lopp med olika ettor träffade blandningens etta 23,11 %. Eniga lopp hade också högre genomsnittlig topppoäng (0,344 mot 0,233) och något färre startande (10,52 mot 10,96). I december var träffarna 35,80 respektive 30,33 %. Gruppskillnaden isolerar inte effekten av att kräva enighet.

Välj en kandidat bland unika blandningsettor per bana och datum med minst sju lopp. Högsta topppoäng jämförs med högsta poäng bland eniga lopp, med ordinarie val om inget lopp är enigt. Lägsta loppnummer avgör lika poäng mellan lopp. Alla 217 bandagar kunde jämföras, inga reservval för 6p. Siffrorna nedan anger antal träffar.

| Variant | Högsta poäng | Enighet först | Byten | Dec poäng | Dec enighet |
|---|---:|---:|---:|---:|---:|
| 2c | 106 | 101 | 9 | 22 | 23 |
| 2p | 111 | 109 | 7 | 23 | 23 |
| 4c | 109 | 110 | 7 | 24 | 24 |
| 4p | 105 | 104 | 5 | 26 | 26 |
| 6c | 110 | 112 | 6 | 23 | 24 |
| 6p | 111 | 110 | 3 | 22 | 23 |

För 6p var 214 av 217 val redan identiska. Tre byten gav en förlust och två oförändrade utfall. På 48 decemberdagar gav två byten en extra träff. För få byten för slutsatser om en särskild regel. Bandagar är inga verifierade V75-avdelningar. Ingen kupong byggdes.

## Begränsningar och reproduktion

Återanvända månader, resultatbaserade proxyfält, härledd startmetod och namn i stället för säkra ID:n begränsar slutsatserna. Delad utfallsvikt vid dött lopp, förväntad träff vid lika rankpoäng. 3 000 parade omdragningar av hela kalenderdatum utan omträning eller korrigering för många försök. Intervallen i resultatfilens contrasts följer topp 1, topp 3, log loss och Brier i denna ordning. Varken vinstsannolikheter eller spelutfall är validerade.

Kör från research med privat historik enligt kapacitetsrapporten. Utelämna --december för enbart utvecklingsdata.

```bash
python camaro_windows.py "$HISTORY" --december
python -m unittest test_camaro_windows test_camaro_individual test_camaro_capacity test_camaro_capacity_shadow
```

16 tester passerade. Inga ändrade frysta filer, produktionsvikter eller systemregler.
