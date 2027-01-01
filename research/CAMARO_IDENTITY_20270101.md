# Camaro • hästidentitet och datainsamling 1 januari 2027

[Kontroll](camaro_identity.py) · [Tester](test_camaro_identity.py) · [Separat försök](camaro_heat_experiment.patch) · [Tidigare datatäckning](CAMARO_MISSES_20270101.md)

## Resultat

Arkivet 1 januari–27 december 2026 innehåller 78 506 aktiva starter med 10 413 olika namn och noll ifyllda häst-ID. Importen behåller originalnamn efter NFC och trimning. Modellerna använder exakt namn som historiknyckel. Strykningar räknas inte som starter.

Inga två skilda rånamn fick samma jämförelsenyckel när versaler, accenter, skiljetecken, mellanslag, stjärnor och avslutande landskod jämnades ut. 116 namnpar skilde ett tecken genom tillägg, borttagning, utbyte eller intilliggande omkastning efter normalisering. Åtta par hade gemensam tränare, 15 startade samma dag och två i samma lopp. Inga automatiska sammanslagningar. Större namnbyten, homonymer och andra stavfel kan fortfarande förekomma.

Av 89 aktiva namn från Axevallas program utan land och stjärna matchade 73 exakt. 13 krävde formatkontroll och var redan kopplade i den låsta prognosen. Tre saknades. För dessa tre gav inte ens upp till två teckenborttagningar på vardera sidan en gemensam sträng med något arkivnamn. Inget belägg för att de 139 starternas differens orsakades av de undersökta namnformaten. Differensen är en jämförelse av årsantal, inte 139 verifierade utlandsstarter.

## Dubbelstarter

Alla fyra historikbyggarna spärrar namn permanent från första datum med fler än en aktiv start. 171 namn, 172 dubbeldagar, 868 efterföljande starter efter första spärrdagen. Alla dubbeldagar hade två olika lopp på samma bana. 169 hade också samma kända tränare. Två deltagare på Axevalla hade historik i arkivet men spärrades i modellen. Detta är separat från de tre utan arkivträff. [Exempel på försök och final](https://www.rattvikstravet.se/arkiv/nyhetsarkiv/2026/juni/hastagarcupen-till-goop/).

I en isolerad kopia tilläts de 169 fallen som möjliga försöks- och finalstarter. Samma dags resultat förs in först när alla lopp det datumet fått sina variabler. Identiteten är inte verifierad i alla fall. Försöket är en känslighetsanalys med oförändrade 6M-vikter. På samma 460 redan studerade decemberlopp steg topp 1 från 154 till 158, topp 3 från 309,5 till 316 och log loss sjönk från 1,85230 till 1,84474. Delade placeringar ger bråkdelar. Vid omräkning av Axevalla med 200 kr som tak blev B 324 rader och tre rätt. Låst prognos och referenser orörda. Ingen slutsats om framtida förbättring.

## Arbetsgång

1. Spara tidsstämplat originalprogram och resultat separat. Behåll källa, ursprungligt namn och land. Koppla officiellt registreringsnummer eller annat verifierat beständigt ID när det finns. Behåll den ursprungliga källans ID separat.
2. Jämför aktiv startlista med arkivet. Markera saknade namn, namnkonflikter, formatavvikelser och spärrade historiker. Kontrollera mot registreringsnummer, födelseår och härstamning före manuell koppling. Spara belägg och tid för varje alias. Tränare eller likhet ensam räcker inte.
3. Jämför programmets årsantal och senaste starter med arkivet, oberoende av hästens land. Prioritera helt saknad historik och luckor senaste 120 dagarna. Hämta kompletteringar via tillåtna officiella resultatkällor. Kontrollera datum, bana, lopp och startnummer mot dubbletter. Låt okända tider och galopper vara okända. För årsskiftet behövs separat årsavgränsning i programkontrollen innan den återanvänds.
4. Verifiera dubbla starter via försöks- och finalprogram. Ändra ingen fryst referens. Testa framåt separat med information som fanns före prognosen.

Kör från research med privat JSON-lista av namn. Spara rapporten privat.

```bash
python camaro_identity.py "$HISTORY" "$NAMES" > "$PRIVATE/identity.json"
python -m unittest discover -p 'test_camaro*.py'
```

För reproduktion av dubbelstartstestet, kopiera research utanför repot, kör patch -p1 < camaro_heat_experiment.patch enbart där och bygg om features från samma historik plus validate av låst startkort. Använd camaro_round.SIX och IDX för december till och med 27:e, sedan plans för 31:e med 200 kr. Använd inte lock efter start. Ingen träning på utfallet.
