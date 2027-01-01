# Camaro • hästregister och kontrollerade dubbelstarter

## Identiteter

[Registret](camaro_register.py) indexerar 78 506 aktiva starter i det privata arkivet till och med 27 december 2026. De 10 413 olika rånamnen har fått deterministiska lokala UUID. Antalet avser namn, inte säkerställt unika hästar. Källa och ursprunglig stavning bevaras. Alla officiella ID är ännu tomma. Ett verifierat ID och eventuella alias anges via attest med belägg och verifieringsdatum. resolve väljer endast alias kända vid angivet datum. Inget rånamn skrivs om. Kontrollerna från [namngranskningen](CAMARO_IDENTITY_20270101.md) gäller fortfarande.

I en privat SQLite-fil finns horse, start, heat, observation, candidate och alias samt vyerna review och profiles. Den senare är en nutida uppslagstabell och får inte användas som historiskt tillgänglig modellinformation. Tränings- och prognoskoden använder fortfarande originalhistoriken. Importera kompletta väldefinierade dagsfält, inte enstaka rader från samma tävlingsdag i flera körningar.

## Startlistor

Tio startlistor från Svensk Travsport, juli–december 2025, gav 1 305 namnrader med ålder, kön och härstamning. PDF-nummer 610054, 610070, 610121, 610201, 610213, 610248, 610283, 610316, 610369 och 610412. Läs i källans ordning. Tre extraherade modernamn rensades från sammanfogade kusknamn. Kontrollera alltid avvikande släktuppgifter manuellt. Indata per dokument är JSON med id, dt (första rubrikraden) samt pages (listor med textrader från loppnummer, tid, startnummer och namn till härstamning i kolumnordning, med avgränsaren U+0002 uppdelad).

910 unika exakta namnträffar utan motstridigt födelseår eller föräldrar, varav 145 från flera program. Ytterligare 64 namnformer för manuell kontroll och 139 utan kandidat. Dessa räknas inte som nya starter. Även kval, premier och strykningar kan finnas i program. Inga 2025-resultat importerades. Förberedda kalenderdatum avser alla banor juli–december följt av januari–juni. Använd officiell Excel-export och [batchimporten](iris_batch_ingest.py) till separat privat fil. Kontrollera fel, luckor, dubbletter och karantän före sammanslagning. Tidigare rullande testkod för 2026 använder månadstal och måste avgränsas eller anpassas innan flera år används.

## Dubbelstarter

[Evenemang med källor](camaro_heat_days.json) och [kontrollfunktion](camaro_heat_days.py). Samtliga 172 fall på 15 dagar matchade identifierade heat eller försök och final. Varje senare fält bestod helt av deltagare från tidigare lopp. I 169 fall stämde tränaren, i tre saknades uppgift i det senare loppet i Oviken. Kontroll på tävlingsnivå, inte bevis för enskilt registreringsnummer. Inga automatiska undantag för nya evenemang. Åby 8 juli var ett dubbelheat med omvänd startordning. Datum, bana, tidigare och senare loppnummer och tidsordning måste stämma. Kända motsägande ID eller tränare blockerar undantaget.

[Forskningspatch](camaro_reviewed_heats.patch) ersätter den tidigare generella testheuristiken i en separat kopia av oförändrad research. Kör patch -p1 endast i kopian. Som tidigare uppdateras variabler först efter hela dagen. Urvalet av tävlingsdagar är gjort i efterhand. Ursprunglig referens och inlämnat spel lämnas oförändrade.

| 460 decemberlopp, samma frysta 6M-vikter | Originalkörning | Granskade dubbelstarter |
|---|---:|---:|
| Topp 1 | 154 | 158 |
| Topp 3, viktat | 309,5 | 316 |
| Log loss | 1,85230 | 1,84475 |
| Brier | 0,79158 | 0,78850 |

Axevalla med 200 kr i budget gav 324 rader och tre rätt i efteranalysen. Ingen förbättring av den faktiska kupongen. Fortsätt med separat framåtblickande test.

## Körning

```bash
python camaro_register.py "$PRIVATE/Camaro.sqlite" "$HISTORY" "$PRIVATE"/clean_programs/*.json
python -m unittest discover -p 'test_camaro*.py'
```

Även körning utan programfiler stöds. Kontroll genom återimport gav oförändrat antal poster. SQLite-integritet och främmande nycklar kontrollerade. 59 tester passerade. Endast kod, aggregerade mått och evenemangskällor ligger i Git.
