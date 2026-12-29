# Camaro | Historisk ekonomi 29 december 2026

**Ingen stabil lönsamhet påvisad.** Bland 45 kombinationer per spelform gick två plus på V85 och 15 på V75. Alla 45 på V85 gick minus utan Jägersro 21 november. En separat efterkontroll visade att samtliga 45 på V75 gick minus utan Bollnäs 23 december. Inga ändrade budgetar, vikter eller spikregler.

[Försöksupplägg](CAMARO_SINGLES_20261229.md) · [Källor per omgång](camaro_payouts_20261229.json) · [Samtliga summeringar](camaro_returns_20261229.csv) · [Kod](camaro_returns.py)

Omgångsvisa kostnader, antal rader och utbetalningar per rättnivå finns för [6p_soft](camaro_returns_6p_soft_20261229.csv), [converted](camaro_returns_converted_20261229.csv) och [extended](camaro_returns_extended_20261229.csv).

## Resultat för sexmånadersmodellen

Tabellen visar netto i kronor för hela perioden per alternativ. Varje kolumn är ett separat budgettak per omgång. Kostnaden bygger på faktiskt radantal. V85 omfattar 29 omgångar och V75 åtta. Den dynamiska regeln avstod från elva V85 och sex V75, utan kostnad eller intäkt.

| Spel och strategi | 100 kr | 200 kr | 400 kr |
|---|---:|---:|---:|
| V75  en spik | +590,60 | +36,60 | -1 249,80 |
| V75  två spikar | +683,00 | +207,00 | -1 042,20 |
| V75  tre spikar | -89,40 | -795,80 | -2 280,40 |
| V75  lås | +590,60 | +17,00 | -1 245,00 |
| V75  dynamisk | -192,00 | -386,40 | -772,80 |
| V85  en spik | -1 710,00 | -1 476,00 | -4 412,00 |
| V85  två spikar | -1 891,00 | -2 805,00 | -5 124,00 |
| V85  tre spikar | -766,00 | +659,00 | +161 859,00 |
| V85  lås | -1 710,00 | -1 443,00 | -4 412,00 |
| V85  dynamisk | -1 261,00 | -2 937,00 | -4 111,00 |
| V85 utan 21/11 en spik | -1 698,00 | -1 396,00 | -4 140,00 |
| V85 utan 21/11 två spikar | -1 907,00 | -2 725,00 | -5 500,00 |
| V85 utan 21/11 tre spikar | -1 046,00 | -2 749,00 | -1 119,00 |
| V85 utan 21/11 lås | -1 698,00 | -1 363,00 | -4 140,00 |
| V85 utan 21/11 dynamisk | -1 277,00 | -2 857,00 | -4 487,00 |

## Jägersro och andra utbetalningar

Tre spikar vid V85-taket 400 kr gav följande med full insats och [publicerad utdelning 21 november](https://statyr.com/sv-se/v85/2026-11-21).

| Rätt | Rader 21/11 | Kr per rad | Kr 21/11 | Rader alla 29 | Kr alla 29 |
|---|---:|---:|---:|---:|---:|
| 5 | 241 | 7 | 1 687 | 871 | 3 680 |
| 6 | 87 | 32 | 2 784 | 253 | 4 757 |
| 7 | 15 | 1 063 | 15 945 | 37 | 20 736 |
| 8 | 1 | 142 962 | 142 962 | 2 | 144 045 |
| Summa | | | 163 378 | | 173 218 |

- Hela perioden kostade 11 359 kr. Netto +161 859 kr.
- Utan enbart åttan 21/11, med samtliga insatser och lägre utbetalningar kvar, blev nettot +18 897 kr.
- Utan hela omgången återstod 9 840 kr i utbetalning och 10 959 kr i kostnad. Netto −1 119 kr (−10,21 %). Även åttan den 25 augusti ingår här.
- Med 200 kr i tak gav tre spikar +659 kr, vilket blev −2 749 kr utan 21/11. Övriga 43 modell-, strategi- och budgetkombinationer gick minus redan med alla omgångar.

## V75 och Bollnäs

För 6p_soft med två spikar och tak 100 kr kostade åtta omgångar 762 kr. Totalt 23 femmor gav 716 kr och tre sexor gav 729 kr. Ingen sjua. Netto +683 kr. [Bollnäs 23 december](https://xn--ntcasinot-v2a.net/resultat/v75/2026-12-23-bollnas/) gav 1 401 kr på 21 femmor och tre sexor, till kostnaden 97,20 kr. Utan den omgången återstod 44 kr på 664,80 kr i kostnad. Netto −620,80 kr. Kontrollen av alla varianter görs genom att i respektive omgångsfil filtrera bort 2026-12-23 och summera net_ore per V75-strategi och budget.

## Avgränsning och verifiering

Tidigare kända resultat, tävlingsdagens slutliga fält och modellval på delvis samma historik. Ingen verklig inlämning. Varje alternativ utvärderas separat till publicerade utdelningar utan omräkning för hur ett extra spel skulle påverka poolen. Ingen Boost, reducerad insats, avgift eller reservsimulering. Ingen marknadsinformation eller utdelning används för rankning eller systemval. Rangordningen är oförändrad. Ordinarie system med 60 öre per V75-rad och 50 öre per V85-rad. Jackpot eller överförd utdelning räknas som noll i berörd grupp. Samtliga rader med minst fem rätt räknas även när gruppen saknar kontantutdelning.

Varje avdelning bidrar med antalet täckta vinnare och antalet felalternativ. Kombinationerna räknas per träffnivå och verifieras genom separat uppräkning av alla 649 561 enkelrader, även vid dött lopp. 1 485 hypotetiska system. Varianter överlappar och är inte oberoende försök. Kostnad, antal system och fördelning av bästa antal rätt stämmer med tidigare simulator. Omkörning från privat JSONL och från sparade prognoser gav byteidentiska CSV-filer. 38 tester passerade.

Summeringens all avser alla valda omgångar, exclude_card tar bort hela 21/11 inklusive kostnaden och exclude_eight tar bara bort åttan den dagen. cost_ore och net_ore är ören. gross_sek och sek_5 till sek_8 är kronor. roi_pct är netto dividerat med faktisk kostnad i procent. Slå inte ihop alternativa scenarier.

Kör från research med privat historik och en ny utdatakatalog utanför Git. Programmet skapar summary.csv och en samlad ledger.csv som i repot delats efter modell.

```bash
python camaro_returns.py "$HISTORY" "$OUT"
python -m unittest test_camaro_returns test_camaro_singles test_camaro_v85 test_camaro_v75 test_camaro_offset test_camaro_errors test_camaro_windows test_camaro_individual test_camaro_capacity test_camaro_capacity_shadow
```
