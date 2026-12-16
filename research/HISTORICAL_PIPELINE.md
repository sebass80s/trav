# Teknisk överlämning till ChatGPT · historiska travdata

16 december 2026 · [arbetsbranch](https://github.com/sebass80s/trav/tree/codex/historical-data-pipeline) · bas `miljontrav-v0.2` vid `b6dd986` · importversion 2

**Resultat.** Kedjan har läst 500 syntetiska lopp från 64 PDF-filer, matchat dem mot lokala ATG-fixturer, kontrollerat signerade testintyg och återupptagit samma import utan dubbletter. **0 verkliga historiska lopp** har i detta arbete fått både matchat utfall och tidsintyg som uppfyller kraven. Prognosmotor, vikter och tidigare forskningsresultat är oförändrade. Inga spel, prognoser eller nya mått på modellens träffsäkerhet har tagits fram.

## Skarp pilot och körkommandon, 16 december 2026

**29 verkliga programlopp, 331 tryckta starter, 1 542 normaliserade historikrader.** Alla tre program motsvarade tidigare publicerade SHA-256 i repot. I den samlade SQLite-databasen fick nio lopp matchade utfall. Inget har verifierad programtid vid brytdagen.

| Bana och dag | PDF-ID | Sulkylopp | Tryckta starter | Historikrader | Matchade utfall |
|---|---:|---:|---:|---:|---:|
| Jägersro 2026-11-04 | [616769](https://cdn.travsport.se/startlists/trot/sport/616769.pdf) | 8 | 84 | 391 | 0 |
| Eskilstuna 2026-11-14 | [616788](https://cdn.travsport.se/startlists/trot/sport/616788.pdf) | 12 | 146 | 715 | 0 |
| Eskilstuna 2026-12-01 | [616824](https://cdn.travsport.se/startlists/trot/sport/616824.pdf) | 9 | 101 | 436 | 9 |

### 1. Slå upp en dag

Kör från repo-roten med Python 3.12 och `python3 -m pip install -r engine/requirements-pdf.txt`.

```sh
python3 engine/program_discovery.py find 2026-10-17 Jägersro
python3 engine/program_discovery.py find 2026-12-01 Eskilstuna
```

[Programkatalogen](../engine/program_catalog.csv) ger 616727 respektive 616824. Vid saknad dag returneras `missing`, kod 1 och en söksträng med svensk veckodag och månad. Verktyget gör ingen nätverkssökning. Tillför nya träffar från en tillåten sökexport som en JSON-lista i följande format.

```json
[{"title":"Jägersro lördag den 17 oktober 2026.","url":"https://cdn.travsport.se/startlists/trot/sport/616727.pdf#page=1"}]
```

```sh
python3 engine/program_discovery.py build hits.json ny.csv --base engine/program_catalog.csv
python3 engine/program_discovery.py find 2026-10-17 Jägersro --index ny.csv
```

Programmet läser datum och bana ur rubriken, kontrollerar veckodag och officiell URL, tar bort sidfragment och slår ihop sidträffar för samma ID. Olika ID för samma dag och bana stoppar bygget. Avvisade radpositioner anges i rapporten. Granska dem före användning. En tom SHA-256 innebär att filinnehållet ännu inte är låst i katalogen.

**Kontroll av metoden.** 29 sökträffar på fem banor gav 13 unika program. Sammanfogning med sex tidigare kända referenser gav 16 katalogposter. En ny exakt sökning på Jägersro 2026-10-17 gav sex sidträffar med samma ID. Ett HEAD-anrop gav HTTP 200, application/pdf, 136 614 byte. Det programmet har ännu inte importerats. Fem andra datumfrågor gav inga användbara träffar. Sportappens kalender, Solvallas förstasida och sundbyholm.com gav HTTP 403. www.eskilstunatravet.se gav DNS-fel. Inga försök att forcera nekad åtkomst. Inga ATG-anrop gjordes.

### 2. Importera en tävlingsdag

```sh
python3 engine/import_day.py 2026-12-01 Eskilstuna "$D/eskilstuna" \
  --permission "$TILLSTANDSREFERENS" --all-sulky \
  --retrieved-at "$PDF_TID" --xlsx "$D/resultat.xlsx" --results-at "$RESULTATTID"
```

Lägg den lokala PDF-filen under `$D/eskilstuna/616824.pdf`. Ange mottagningstid med tidszon, exempelvis `2026-12-16T17:48:49Z`. När hämtning är tillåten kan `--download` ersätta `--retrieved-at` om filen saknas. Kommandot gör då högst ett anrop till den valda CDN-filen. Inga omdirigeringar eller automatiska omförsök. Upprepa samma kommando för återstart. Index, mottagningsuppgift, PDF och manifest är låsta i katalogen. Byt katalog för nytt urval. `--races 1 2 3` är alternativet till `--all-sulky`. Ny katalogfil väljs med `--index ny.csv`.

Utelämna resultatfil och resultattid för ren programimport. Lokala ATG-filer stöds via `--atg` i stället för `--xlsx`. I ett batchmanifest har `xlsx` samma fil- och källfält som `atg`. Källorna är ömsesidigt uteslutande per händelse. `import_day.py` ger osignerad mottagningsmetadata. Använd batchformatets `capture` för oberoende tidsintyg.

Den lokala originalexporten för Eskilstuna matchade [pilotens kontrollsumma](RESULT_XLSX_PILOT.md). Lopp 7 var monté. Kval och monté exkluderades. Alla 101 startnummer och namn matchade, inklusive sex strykningar. 95 faktiska starter, tre ändrade spår, inga distanskonflikter. Nio vinnare och strykningarna stämde med [tidigare kontroll](ESKILSTUNA_RETROSPECTIVE.md). Spårändringar och strykningar ändrade inte PDF-indatan. Arbetsboken saknar inbyggd säker datum- och banidentitet. PDF-huvud och hela fältet används för kontroll. XLSX-lopp får lokala nycklar med prefix `st-local:`.

Vid ett verkligt SQLite-skrivfel i batchen kunde körningen fortsätta från den första sparade dagen. En ny körning återanvände därefter alla tre dagarna. Integritet, kontrollsummor och främmande nycklar verifierades. Använd helst en lokal katalog utan samtidig filsynkronisering under skrivning.

### 3. Generera nästa sökkö

```sh
python3 engine/program_targets.py "$D/trav-pilot.sqlite" --out nya-dagar.csv
```

[Den genererade kön](program_targets.csv) innehåller 186 tävlingsdagar på 21 banor. 1 085 historikrader från svenska banor inom 1–90 dagar före respektive programdag gav 682 unika kombinationer av datum, bana och loppnummer. 90 kombinationer förekom i mer än ett källprogram. Samma kö genererades från separata och sammanslagna databaser. Tre dagar hade ett ID i katalogen vid körningen. De övriga 183 kräver nya träffar.

Kön är en lista över vilka program och lopp som bör sökas upp. En historikrad visar en tidigare prestation för en enskild häst. Den säger inget om hela startfältet eller vilka uppgifter som var kända vid loppet. Årtalet följer PDF-tolkarens antaganden. Behandla ännu obekräftade referenser som sökuppslag. De 682 referenserna räknas inte mot målet 500 verifierade lopp. Endast sökuppgifter och käll-ID:n publiceras här. Pilotens deltagar- och resultatdata finns i den lokala SQLite-filen.

## Vad underlaget räcker till

- [Svensk Travsports volymuppgifter](https://www.travsport.se/arkiv/nyheter/2026/september/anpassad-tavlingsvolym-till-2027) anger omkring 7 600 lopp och 819 dagar före den planerade ändringen. 500 lopp motsvarar cirka 6,6 procent av den volymen. Antalet åtkomliga, matchningsbara sulkylopp med tidsbevis är okänt.
- Med 8 godkända lopp per tävlingsdag behövs minst 63 dagar. Vid 8 kandidater och 20 procent bortfall behövs cirka 79. Planeringsantaganden, ingen skattad bortfallsfrekvens. Bestäm datum, banor, disciplin och kontrollperiod i förväg. Logga även uteblivna dagar och granska bortfall per bana och månad före modellval.
- Repots [tidigare PDF-regression](https://github.com/sebass80s/trav/actions/runs/49812882506) avsåg 25 lopp. Den [tidigare ATG-undersökningen](https://github.com/sebass80s/trav/blob/b6dd986/research/ATG_RESULT_PROBE.md) omfattade bland annat 29 lopp med 346 starter i ett separat urval. Urvalen överlappar och kan inte adderas. Tidigare problem med namnmatchning kvarstår som kontrollpunkt.
- Nästa praktiska steg är en godkänd leverans av numrerade startlistor, tidsstämplade arkivkvitton knutna till filernas SHA-256 och separata slutresultat. Begär uttryckliga villkor för åtkomst, lagring och intern analys. Prova först ett fåtal olika banor och årsskiften. Saknas historiska kvitton kan kommande program tidsförankras när de tas emot under godkända villkor.

## Källor och begränsade kontroller

[Svensk Travsport hänvisar till Sportappens tävlingskalender](https://fraga.travsport.se/org/svensk-travsport/d/var-hittar-jag-banprogram/). Den [officiella uppdateringssidan](https://www.travsport.se/svensk-travsport/om-webbplatsen/aktuella-uppdateringar) dokumenterar Excel-export för startlistor och resultat och innehåller en begränsning av kopiering av hästsportinformation. [ATG:s kontovillkor från 1 maj 2026, s. 4](https://assets.ctfassets.net/hkip2osr81id/7c5JJRG0NewUazFavoPTcN/184a3a14b48633e26b2e3119a58955de/b118e6bd-c982-457f-886f-49d36a126a37.pdf#page=4) förbjuder automatiserad extraktion från webbplatserna. Ingen fri bulklicens eller garanterad lagringstid har verifierats. Inga betaltjänster har använts. Batchmotorn läser lokala filer. Enskild programhämtning är ett separat aktivt val i dagskommandot. Referensen till tillstånd är en uppgift från leverantören eller operatören och granskas separat.

Två direkta HTTP HEAD-kontroller mot kända länkar den 16 december 2026 gav följande metadata. Inget PDF-innehåll hämtades med dessa två anrop. Den senare skarpa piloten ovan använde tre filer. Inga ATG-anrop gjordes.

| Tävlingsdag | PDF-ID | HTTP och innehållstyp | Byte | Last-Modified i UTC |
|---|---|---|---:|---|
| Solvalla 2021-06-30 | [589881](https://cdn.travsport.se/startlists/trot/sport/589881.pdf) | 200 application/pdf | 152 078 | 2021-06-24 12:25:01 |
| Eskilstuna 2026-11-14 | [616788](https://cdn.travsport.se/startlists/trot/sport/616788.pdf) | 200 application/pdf | 164 816 | 2026-11-08 17:15:03 |

Solvallas datum kommer från den indexerade rubriken. Eskilstuna finns i [repots tidigare PDF-kontroll](https://github.com/sebass80s/trav/blob/b6dd986/research/ESKILSTUNA_20261114_RETROSPECTIVE.md). Även en [startlista från 2023](https://cdn.travsport.se/startlists/trot/sport/600654.pdf) är indexerad. Stickproven visar att enskilda länkar finns kvar över fem år senare. Luckor, uppdateringar av filer, publiceringstid, äldre layouter och det tidigaste arkivåret är okända. För ATG rapporterar en [inofficiell undersökning](https://github.com/kjkalliojarvi/sjoden/blob/master/docs/atgracinginfoapireference.md) resultat för 2011-06-18 och två misslyckade prov från 2010. Uppgifterna har inte verifierats här och säger inget om rätt att samla in data.

**Ett konkret tidsankare.** [GitHub Actions 49855526928](https://github.com/sebass80s/trav/actions/runs/49855526928) registrerades 2026-12-16 17:10:08 UTC för `b6dd986`. [Raden med Halmstads SHA-256 för 616862](https://github.com/sebass80s/trav/blob/b6dd986/engine/README.md#L40) fanns där före tävlingsdagen 19 december. Detta ger en oberoende tidpunkt för hashens förekomst. Originalfilen behöver kontrolleras mot hashen. Det är ingen verifiering av offentlig publicering, fryst prognos eller resultat. Exemplet ingår inte i de 500 loppen.

## Identifiera program från datum och bana

`engine/program_index.py` tar en lokal kalender i UTF-8 CSV med `date,track,url` och valfri fjärde kolumn `sha256`. Formatet är projektets eget. Två vägar finns.

1. Använd en tillåten kalender med länk till `https://sportapp.travsport.se/race/raceday/ts<ID>/startlist/all` eller `.../results/<lopp>`. Båda vägarna accepterar loppnummer eller `all`. Nummerdelen efter `ts` är en kandidat till `https://cdn.travsport.se/startlists/trot/sport/<ID>.pdf`. En direkt startlistelänk fungerar också. Ett [publicerat länkpar](https://www.horseplop.com/index.php?topic=83433.0) illustrerar sambandet för 616269. Sambandet är ingen dokumenterad garanti. Kalendern måste innehålla kopplingen mellan länk, bana och datum.
2. Kör `scan` på tillåtna lokala PDF-filer med numeriska originalnamn. Datum och bana hämtas ur programmen och måste stämma på samtliga sidor. Indexet får SHA-256 över de faktiska filerna. En lokalt beräknad hash skyddar efterföljande körningar, men styrker inte ursprung eller tidpunkt.

Uppslagningen bevarar diakritiska tecken, normaliserar Unicode, blanksteg och skiftläge och stoppar motstridiga ID:n. Ingen nummergissning, ingen nätverkssökning. Separata tryckta banprogram under `/racecards/` har annan layout. Om ett eller flera program inte kunde läsas ger `scan` felstatus och redovisar filnamn och felklass. Kontrollera bortfallet innan ett delindex används. Tvetydiga kopplingar stoppar indexbygget.

## Kör privat

Kör från repo-roten med Python 3.12 och projektets PDF-beroende. Signaturkontroll och signaturtester behöver OpenSSL i sökvägen. Förvara även kalender, källdata, kvitton och manifest utanför Git. Exemplet använder en privat katalog som redan finns.

```sh
python3 -m pip install -r engine/requirements-pdf.txt
D=/privat/trav
python3 engine/program_index.py scan "$D/pdf" "$D/index.csv"
python3 engine/program_index.py lookup "$D/index.csv" 2024-03-02 Test
shasum -a 256 "$D/index.csv" "$D/resultat.json"
python3 engine/historical_pipeline.py "$D/manifest.json" "$D/import.sqlite"
```

Syntetisk mall för manifestet. Ange egna verifierade värden och verkliga hämtningstider med tidszon. Sökvägar utgår från manifestkatalogen. Om PDF-hash saknas i indexet måste den anges i `program.sha256`. Alternativet `program.file` anger en specifik fil i stället för `directory`. Filnamnet måste motsvara ID:t. Utelämna hela `atg` för enbart programimport.

```json
{
  "index": {"file":"index.csv","sha256":"ERSÄTT_MED_INDEXETS_SHA256"},
  "events": [{
    "id":"test-1","date":"2024-03-02","track":"Test","as_of":"2024-03-01","races":[4],
    "program":{"directory":"pdf","source":"syntetisk PDF","permission_reference":"egen testfil",
               "retrieved_at":"2025-01-01T10:00:00Z"},
    "atg":{"file":"resultat.json","sha256":"ERSÄTT_MED_FILENS_SHA256",
           "source":"syntetiskt ATG-format","permission_reference":"egen testfil",
           "retrieved_at":"2025-01-01T10:00:00Z"}
  }]
}
```

### Tidsbevis

`as_of` är en kalenderdag före tävlingsdagen. Historikrader måste avse dagar strikt före `as_of`. För programmet används slutet av `as_of` i Europe/Stockholm. Det stödjer analys per dag. En intradagsprognos skulle behöva en exakt tidigare bryttid. `retrieved_at` är deklarerad mottagningstid för det lokala underlaget, `imported_at` registreras av importen. Ingen av dem, PDF-metadata, HTTP-huvuden eller enbart kontrollsumman ger tidsstatus.

Ett frivilligt `capture` i händelsen innehåller `file`, `sha256`, `signature` och `signature_sha256`. Kvittofilen innehåller ett separat JSON-objekt med fyra fält enligt mallen nedan.

```json
{"kind":"trav-program-capture-v1","url":"https://cdn.travsport.se/startlists/trot/sport/1.pdf","sha256":"ERSÄTT_MED_PDF_HASH","captured_at":"2024-03-01T12:00:00Z"}
```

Arkivets fristående binära signatur ska vara verifierbar över exakt filens byte med `openssl dgst -sha256 -verify`. Lägg till `--authority /privat/arkivets-publika-nyckel.pem` vid import. Fastställ nyckelns äkthet, arkivets observation av exakt fil och dess tidsrutiner oberoende av manifestleverantören. Detta är ett lokalt intygsformat. Det finns ingen bekräftad tjänst från källorna som utfärdar dessa kvitton. Egen efterhandssignering kan inte styrka historisk tillgång.

- Utan kvitto sätts `unverified`. Signerat kvitto efter brytdagen ger `attested_after_cutoff`. Båda kan användas för retrospektiv teknisk granskning.
- Giltigt kvitto senast på brytdagen ger `attested_by_cutoff`. Fel signatur, fel URL eller hash, framtida tid, saknad tidszon eller saknad betrodd nyckel vid angivet kvitto stoppar händelsen.
- `attested_with_results` kräver dessutom matchat resultat. `remaining` räknar mot 500. `eligible_for_calibration` är alltid falskt. Tidsbeviset avser programinnehållet och ger ingen garanti om en prognos eller marknadsobservation.

## Återstart och gränssnitt till modellen

Kör exakt samma kommando för att återuppta. SQLite lagrar en transaktion per händelse. Identiska dubblerade händelser räknas en gång. Överlappande lopp, olika innehåll under samma ID och återanvända ATG-lopp-ID:n avvisas. Vid återstart verifieras källfiler, kvitton och kontrollsummor för sparade objekt. Återställ saknade eller skadade källfiler med rätt byte och kör igen. Vid ändrat manifest, index, importversion eller nyckel används ny databas. Bevara den gamla för revision. Databasen är privat och okrypterad.

Utgångskod 0 betyder slutförd import, 1 minst en misslyckad händelse, 2 avvisad körning. Kontrollera alltid den aktuella körningens utgångskod. En tidigare godkänd databas kan ligga kvar vid ett fel före start. Läs endast kompletta körningar. I en avbruten eller ofullständig körning finns tidigare kontrollpunkter kvar.

```sql
SELECT state, fingerprint FROM batch;
SELECT id, stage, error FROM failures ORDER BY id;
SELECT id, sha256, imported_at FROM programs;
SELECT COUNT(*) FROM races;
```

- Läs `programs.payload` som UTF-8 JSON. Verifiera SHA-256 mot kolumnen `sha256`. `model_input` är det normaliserade indataobjektet från `program_adapter.export` och `ingest.normalize`. CSV-referenserna beskriver tillfälliga mellanled. Underlaget är alltid partiellt. Se `adapter.source_warnings`, okända datum, årsskiften och exkluderade historikrader. Alla tryckta deltagare ligger kvar.
- Lås urval och modell separat före utfallsanalys. `results.payload.outcomes` är retrospektivt från `atg_result_adapter.normalize`. Koppla på händelse-ID och därefter datum, bana och loppnummer. Jämför startnummer inom loppet. ATG-filen ska vara ett avslutat spel i formatet V64, V75, V85 eller V86. Svensk bana, disciplin, metod, distans, deltagarnummer och namn måste stämma. Endast en avslutande programasterisk får tas bort utöver normalisering av Unicode, skiftläge och blanksteg. Registeridentitet är inte verifierad.
- Håll strykningar, utfall, slutodds och marknadssummor utanför förhandsdata. Varken inbäddad ATG-statistik eller resultat kompletterar programhistoriken. Importören producerar ingen fryst prognos. Vid eventuell backtest måste program med oklar tid redovisas separat.

## Verifiering

Kör `cd engine && python3 -m unittest discover -v`. Före ändringarna passerade 121 tester. Med 16 nya tester passerade 137 lokalt med Python 3.12 och PyMuPDF 1.26.7. Testerna använder genererade PDF-sidor, lokala resultatfixturer och tillfälliga testnycklar. De provar bland annat fel bana, kollisioner, saknade tillståndsreferenser, skadade filer och kontrollpunkter, tidszonsgräns, signaturfel, avbrott och en fullständig omkörning av 500 lopp. Inga verkliga program eller resultat ingår i testerna. Kommandoradens uppslagning, import och återstart provades även separat.

[GitHub Actions 49860478645](https://github.com/sebass80s/trav/actions/runs/49860478645/job/153643609967) på kodcommit `9613a30` bekräftade 137 godkända tester på 7,377 sekunder, inklusive `test_500_synthetic_races`. Arbetsbranchens testjobb installerar PDF-beroendet och kör enhetstester. Inga insamlingsjobb är aktiverade för grenen.

## GitHub som databasarkiv

I arbetsbranchen finns [SQLite-schemat](../engine/historical_schema.sql) och [verktyget för GitHub Releases](../engine/github_database.py). SQLite körs lokalt. En slutförd import kan lagras versionsvis i det privata repot `sebass80s/trav` som filen `trav.sqlite` i en egen förhandsversion. Git-historiken innehåller bara kod och schema. Verktyget lägger inte upp originalprogram, ATG-filer, nycklar eller manifest. Databasen innehåller däremot bearbetade källuppgifter och ska hållas privat.

Kör från repo-roten med Python 3.12, projektets PDF-beroende och inloggad GitHub CLI. `check` kontrollerar repots identitet och privata synlighet. `save` kräver rätt att skapa en release. Förvara den returnerade taggen separat för återställning.

```sh
python3 engine/github_database.py check
python3 engine/github_database.py save "$D/import.sqlite"
python3 engine/github_database.py restore "trav-db-<SHA256>" "$D/aterstalld.sqlite"
```

- `save` tar en konsekvent SQLite-kopia med färdigskrivna transaktioner, kontrollerar schema, integritet, importstatus, innehållets kontrollsummor och loppindex. Den kontrollerar privat synlighet igen omedelbart före uppladdningen. Filen får taggen `trav-db-<SHA256>` beräknad på kopian. Efter uppladdning hämtas filen igen och verifieras. Befintliga releaser skrivs aldrig över. Kontrollera GitHub Releases vid avbruten överföring eftersom ett utkast eller en uppladdning kan ha sparats.
- `restore` kräver hela taggen, kontrollerar filens hash och databasens struktur och skapar en ny fil utanför Git. För att köra om själva importen behövs även de privata källfilerna och manifestet.
- Ingen synkronisering körs automatiskt. Säkerhetskopian är inte separat krypterad. Alla som har tillgång till releasen kan läsa datan. Håll repot privat så länge det innehåller sådana filer. Kontroll av synlighet och uppladdning är separata anrop. Ändra inte synlighet under överföringen.

Vid införandet var repot offentligt. En läsande kontroll mot GitHub stoppade verktyget. Sju nya tester använder en lokal ersättning för GitHub CLI och riktiga SQLite-filer med syntetiska data. Ingen skarp release skapades. Se GitHubs dokumentation för [skapande](https://cli.github.com/manual/gh_release_create) och [hämtning](https://cli.github.com/manual/gh_release_download) av releaser.

## Senaste verifiering av dagsimporten

Kodcommit `68d830f` klarade 157 tester lokalt och i [GitHub Actions 49865425482](https://github.com/sebass80s/trav/actions/runs/49865425482). De 13 tillkommande testerna täcker bland annat rubriker, kolliderande länkar, nekad åtkomst utan omförsök, ändrat index vid återstart, lokala PDF- och XLSX-filer, namnkonflikt och dubblettkontroll i sökkön. Den verkliga pilotkörningen gjordes lokalt. Inga externa datakällor hämtas i testjobbet.

## Integration with research engine

Merged Codex branch at 50456ed via PR #1 into miljontrav-v0.2 (merge d823ace). Import version raised to 3: ATG label matching now calls the same strict match_label helper as the verified PDF/ATG backtest. Terminal country code is accepted only with matching explicit ATG nationality; an optional preceding program asterisk is allowed. Older version-2 databases must be reimported into a new database from private inputs, not silently migrated. XLSX matching unchanged. Neither signed timestamps nor genuine historical coverage are inferred. Combined tests pending. No new data acquisition, database upload, visibility change or weight change.
