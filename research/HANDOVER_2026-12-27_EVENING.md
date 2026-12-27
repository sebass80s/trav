# Camaro — huvudhandover, söndag 27 december 2026 (kväll)

**Till nästa instans av Shearer:** börja här. Kalle Rosqvist ansvarar för projektet Trav. Iris hjälper till med datainsamling; Shearer med modellutveckling. Repo: `sebass80s/trav`; arbetsbranch `shearer/camaro-speed`. Denna fil ersätter tidigare handover som startpunkt men bevarar historiken. Läs [första handovern från samma dag](HANDOVER_2026-12-27.md) för arbetet före Iris stora dataleverans. Alla detaljerade rapporter och kod nedan är verifierbara källor. Inga produktionsvikter har ändrats, ingen insats har lagts av assistenten, inga råa Excel-filer eller hästnivådata har publicerats i GitHub.

## 1. Målet och Kalles låsta principer

- Hitta hästar som faktiskt vinner, oavsett marknadens uppfattning. **Ingen streckprocent eller odds som features, viktning, ranking, spikval eller gardering.** Eventuell marknadsjämförelse endast separat efteråt.
- **Ranka alla hästar i varje lopp först → välj spikkandidater bland förstahästarna därefter → bygg system sist.** [CAMARO_RANKING_FIRST.md](CAMARO_RANKING_FIRST.md), [CAMARO_DOCTRINE.md](CAMARO_DOCTRINE.md).
- Modellen ska fungera på många banor, inte specialoptimeras för Solvalla, Örebro eller en lyckad historisk spik.
- Endast information som faktiskt finns före start. Strikt datumgräns för historik; frys prognoser före resultat. Håll tränings- och valideringsdata separata. Rapportera missar, datatäckning, jämförbara fält och osäkerhet.
- Budget bestäms per omgång av Kalle; aldrig hårdkodad 100-kronorsgräns. Nästa planerade svenska test har tak 100 kr om inget nytt anges. Ingen automatisk insats eller höjning. Ingen tvingad spik enbart för budgetens skull om tillräcklig tillförlitlighet saknas.
- Lovande historiska resultat är inte en garanti för vinst. Ingen produktionsändring utan verklig framåtblickande validering. Dokumentera löpande i arbetsbranchen.

## 2. Modell- och versionskarta

| Del | Status och källa |
|---|---|
| Produktionsmotor Camaro 0.2c | Oförändrad. `engine/engine.py`; tidigare vikter form 25, hastighet 20, motstånd 20, kusk 10, start/spår 10, distans 5, gångart 5, stall 5. |
| Ordinal systemkonstruktor A / Camaro C | Oförändrad. C är krav på minst en spik ovanpå A, inte en alternativ rankmotor. `engine/premiere.py`, [CAMARO_C.md](CAMARO_C.md). |
| Hastighetsbrygga C | Separat forskningsfeature; förväxla inte med systemkonstruktor C. [camaro_speed_bridge.py](camaro_speed_bridge.py), [CAMARO_SPEED_MULTI_TRACK.md](CAMARO_SPEED_MULTI_TRACK.md). |
| Iris guard / spikregel | Separat experiment, [Iris branch](https://github.com/sebass80s/trav/blob/iris/camaro-spik-rule/research/SPIK_REPLAY.md). Inte validerad som sannolikhetsmodell. |
| **Tidigare forskningsranker** | `iris_rank_replay.py` all-feature conditional softmax (form, speed, gait, spot), frysta jämförelsevikter i [camaro_shadow_baseline_frozen.json](camaro_shadow_baseline_frozen.json). **Inte** produktions-0.2c. |
| **Ny fryst forskningsranker** | `all_extended` i [camaro_longitudinal_research.py](camaro_longitudinal_research.py), frysta vikter [camaro_longitudinal_frozen.json](camaro_longitudinal_frozen.json). Vald på Sep–Nov, fittad Oct–Nov (1294 lopp), inte produktionsmodell. |
| Oberoende spikforskning | [camaro_spike_research.py](camaro_spike_research.py). Behåll enkel högsta rank-1-modellscore; ingen ny risktröskel antagen. |
| Framåtblickande shadow-flöde | [camaro_shadow.py](camaro_shadow.py), två forskningsmodeller, lås före start och utvärdera efter resultat. Syntetiskt testat, inte körd på verklig framtida omgång ännu. |

## 3. Örebro 27/12 — bevara misslyckandena

Kalles rapporterade vinnarserie: **7–5–7–9–7–5–2**. Före-start-rapporter anger olika experimentella rader; officiell slutverifiering och faktisk inlämnad kupong är inte bekräftade. Se [OREBRO_20261227_PRE_RACE.md](OREBRO_20261227_PRE_RACE.md), [OREBRO_20261227_START_REFERENCE.md](OREBRO_20261227_START_REFERENCE.md), [CAMARO_RANKING_FIRST.md](CAMARO_RANKING_FIRST.md). Original C och nationell guard fick enligt rapporterad serie 2/7; rankettor 0/7. Kalle uppgav galopp för några spikar. 

Efter Iris stora import bad Kalle att vi skulle göra en ny hypotetisk rad utan dagens resultat som input. Den senare **retrospektiva** rankaren (all-feature, inte all_extended) fittades Oct–Nov och använde endast tidigare resultat t.o.m. 26/12 plus tidigare sparad Örebro-startsnapshot. Sparad indata var inte oberoende slutverifierad. Rank-1 plus prefixmass-nytta under 100 kr, 0,60 kr/rad; detta är en experimentell konstruktion, ej exakt gamla ordinal C. Låst i chatten innan jämförelse med facit:

| Avd | Hästar |
|---|---|
| 1 | 10,11 |
| 2 | 11 |
| 3 | 7,8,9,12,13 |
| 4 | 5 |
| 5 | 4,5 |
| 6 | 3,5,8,11 |
| 7 | 3,4 |

160 rader, 96 kr. Kalle rapporterade 2 rätt (avd 3 och 6 enligt vinnarserien); båda spikarna missade. Detta var **inte** ett genuint blindtest, eftersom facit redan var känt i samtalet och december redan analyserats. Den privata lokala replayfilen finns inte säkert kvar efter miljöbytet; hästraderna har inte publicerats. Den senare förbättrade modellen ska inte bedömas på en ny efterhandskörning av Örebro.

## 4. Iris data: det stora genombrottet

Iris använde enligt Kalle Svensk Travsports officiella exportfunktion för resultatlistor, med rapporterat tillstånd för eget bruk. Ingen kringgång av robotspärrar ska användas. Original ligger privat i Kalles ChatGPT Library:
- `Arkiv.zip` (100 Excel).
- `Camaro_Arkiv_02.zip` till `Camaro_Arkiv_08.zip` (100 Excel vardera).
- `Camaro_Arkiv_09.zip` (46 Excel).
Sök exakt filnamn i Library och materialisera behöriga privatfiler med Library-arbetsflödet. Flera exemplar kan finnas; välj senast användaruppladdade exemplar eller jämför innehåll. Lägg aldrig rådata, Library-ID:n, hästnivådata eller länk med privat åtkomsttoken i GitHub. Om åtkomst saknas be Kalle bifoga ZIP-filerna igen.

**Viktigt:** kvällens tillfälliga scratchfiler `camaro_private/iris_2026_private.jsonl`, nya ZIP-filer och lokala sammanfattningar saknades vid kontroll inför denna handover. Original-`Arkiv.zip` och tidigare 100-dagarsunderlag fanns kvar, men det räcker inte för nya modellen. GitHub har reproducerbar kod och rapporter — **återskapa privat historik innan ny körning, förutsätt inte att scratch finns kvar**.

### Reproduktion
Hämta branchens forskningsfiler via GitHub eller Codex. Python med openpyxl, numpy, scipy. Alla arkiv i privat mapp, kommandon från repots rot:
```bash
python research/iris_batch_ingest.py /private/Arkiv.zip /private/Camaro_Arkiv_*.zip \
  --root /private/extracted --out /private/iris_2026_private.jsonl \
  --audit /private/iris_2026_import_audit.json
```
Tidigare separata Eskilstuna 1/12 och Solvalla 26/12 Excel var dubbletter i den kompletta samlingen. De kan anges som `--extra` men behövs inte för de unika resultaten. Med båda extra var 848 ingångsfiler, en byte-dubblett och en semantisk dubblett. Kontrollera återuppbyggnadens totalsiffror, inte bara filantal.
- [iris_batch_ingest.py](iris_batch_ingest.py) hanterar ZIP-medlemmar, unicode-normalisering, Mac-metadata, dubbletter och konflikter.
- [travsport_results_import.py](travsport_results_import.py) strikt schema, tolkar numeriska km-tider, okända går inte att gissa, explicit inställda lopp utan starter exkluderas.
- Fyra helt inställda tävlingsdagar, och Gävle 26/2 delvis inställd. Gävle 31/7 lopp 3 i karantän p.g.a. okänd placeringskod r0; övriga lopp behållna. Kval/premielopp exkluderas.
- [CAMARO_IRIS_EXPORT_AUDIT_20261227.md](CAMARO_IRIS_EXPORT_AUDIT_20261227.md), [CAMARO_IRIS_2026_EXPANSION_20261227.md](CAMARO_IRIS_2026_EXPANSION_20261227.md) är facit för audit.

| Slutstatus historik | Antal |
|---|---:|
| Unika genomförda tävlingsdagar (bana × datum) | 842 |
| Genomförda ordinarie lopp | 7 500 |
| Banor | 35 |
| Startlistposter totalt | 82 943 |
| Faktiska starter | 78 506 |
| Registrerade numeriska km-tider | 69 763 |
| Känd galoppstatus | 77 439 |
| Galoppmarkeringar | 16 835 |
| Distinkta exakta aktiva hästnamn | 10 413 |

Period 1 januari–27 december 2026. **Inte bevis för full nationell täckning.** Hästnamn är inte verifierat unikt ID; 171 tvetydiga namnsträngar flaggades av same-day-kontroll. Saknar verifierad klass, ras/disciplin, banunderlag, häst-ID, pre-race-deklarerade ändringar. December: 4 834 starter, 96,9% hade minst en tidigare start, 79,4% minst fem, 88,0% två felfria km-tider, 58,2% två tidigare felfria tider med samma härledda startmetod och ±200 m. Rå exakt-namn-koppling kan överskatta säker identitet.

## 5. Forskningsresultat — vad har faktiskt fungerat?

### Tidiga tester
Före storimporten visade 75-loppsbenchmark svag hastighetsnytta och ingen konsekvent förbättring utanför Solvalla. Galoppshrinkage förbättrade rå frekvens men ej populationsbaslinjen. Se [CAMARO_RANKING_BENCHMARK_20261227.md](CAMARO_RANKING_BENCHMARK_20261227.md) och [CAMARO_GAIT_RESEARCH_20261227.md](CAMARO_GAIT_RESEARCH_20261227.md).
### Efter 100 dagar och senare 842 dagar
[CAMARO_IRIS_REPLAY_20261227.md](CAMARO_IRIS_REPLAY_20261227.md) och [expansion](CAMARO_IRIS_2026_EXPANSION_20261227.md). Exakt samma 282 decemberlopp, alla features och längre tränings-/historikdata: top1 17,14→23,76%, top3 42,26→58,51%. Hela utökade decemberurvalet 460 lopp: form 22,23% top1; form+hastighet 21,90%; alla features 25,00% / 57,72% top1/top3. Hastighet förbättrar log loss även utan Solvalla, men inte ensam en säker förbättring av top1.
### Longitudinal kandidat, nuvarande frysta ranker
[CAMARO_LONGITUDINAL_20261227.md](CAMARO_LONGITUDINAL_20261227.md).
- Lägg till färskhet (45 d halveringstid), trend senaste tre vs föregående tre, kapacitet (senaste fem jämförbara tider inom 120d), parvis Elo-liknande motståndsranking, tillförlitlighet och tidigare kusk-/tränarresidual relativt hästarnas styrka.
- Modellval på 2014 Sep–Nov walk-forward-lopp, två föregående månaders träningsfönster. Vald all_extended, top1 26,76→30,69%, top3 56,93→62,54%; förbättring varje utvecklingsmånad. Personell statistik största individuella featuretillskottet, opposition också värdefullt. Färskhet ensam inte bättre top1.
- Decemberdiagnostik, 460 lopp (fittad Oct–Nov, 1294 lopp):

| Mått | Tidigare forskningsbaslinje | Fryst all_extended |
|---|---:|---:|
| Top1 | 25,00% | 31,52% |
| Top3 | 57,72% | 65,54% |
| Log loss | 2,0365 | 1,9062 |
| Brier | 0,8353 | 0,8011 |
| Top1 ej Solvalla (410 lopp) | 25,61% | 32,44% |
| Top1 leave-track-out koefficienter | 25,22% | 31,52% |
| Auto top1 | 25,61% | 31,49% |
| Volt top1 | 23,98% | 31,58% |

Top1 delta +6,52 procentenheter, deskriptivt klustrat 95%-intervall +2,09 till +10,78. Leave-track-out behåller tidigare häst-/personhistorik från alla banor; inte fullständig banholdout. Retrospektiv final-field/metadata-proxy, december tidigare inspekterad. Inte självständigt bevis för effekt eller vinst. **Modell och vikter är frysta för nya lopp.**
### Spikforskning
[CAMARO_SHADOW_AND_SPIKES_20261227.md](CAMARO_SHADOW_AND_SPIKES_20261227.md). November (63 dagar), en kandidat per dag: högsta score 42,86%, gap 39,68%, omkalibrerad 42,86%, riskmodell 39,68%. Behåll enkel regel enligt förutbestämd enkelhetsregel. På 48 decemberdagar med minst sju ordinarie lopp, gammal vs ny ranker med samma regel: en kandidat 41,67→47,92%; två individuellt 41,67→46,88%; båda rätt 16,67→25,00%. Små urval, inte V75-mappning, inte oberoende validering. Inga nya risktrösklar, ingen påstådd säker spik.

## 6. Nästa omgång (framåtblickande, högsta prioritet)

Kalle avstod Jarlsberg 28/12 (Norge): av 84 anmälda endast 42 möjliga namnmatchningar i svenska arkivet, 22 minst två felfria tider; ingen rad byggdes. Tidigare föreslogs Axevalla 31/12, men Kalles senaste meddelande talar om att vänta till **lördag 2 januari 2027**. Kontrollera vilken omgång och spelform han avser, riktig spelstopptid, radpris och budget (senast 100 kr tak, ej hårdkodat). Ingen faktisk insats i Norge. Ingen schemalagd körning eller framtida automatisk spelinlämning finns.

1. Återskapa komplett privat historik enligt avsnitt 4. Inhämta färska behöriga svenska resultat mellan 28/12 och målomgångens föregående datum om tillgängliga. Registrera alla daterade källor. Frysta modellkoefficienter ska inte refittas för det första genuina testet.
2. Säkra officiellt startunderlag före första relevanta start, med datum, bana, verklig loppnummer→V-avdelning, hästnamn/helst verifierade permanenta ID:n, faktisk deklarerad startmetod, spår, distans, tillägg, kusk, tränare, strykningar samt capture- och starttid. Exakt namn/format krävs för nuvarande scorer; saknat/okänt markeras, ej gissas. Kontrollera täckning per häst. Ta om snapshot när officiella ändringar kommer före start och bevara båda, märk den primära innan facit.
3. Kör båda forskningsmodellerna på samma pre-race-fält och frys resultat i privat **beständig** fil före start (inte bara lokal scratch). Jämför separat med verkliga produktions-0.2c om det går att mata den samma card. Den ena frysta forskningsbaslinjen är inte 0.2c.
```bash
python research/camaro_shadow.py lock /private/iris_2026_private.jsonl \
  /private/card.json research/camaro_shadow_baseline_frozen.json \
  research/camaro_longitudinal_frozen.json /private/new-lock.json
```
Card-schema finns i [camaro_longitudinal_score.py](camaro_longitudinal_score.py); minst två aktiva entrantposter per lopp. Ranker använder endast historik före måldatum. Låsning kräver capture <= verklig wall-clock < first_start och datum >=28/12. SHA256-hashar, exclusive create och tidsstämpel, men inte tredjepartsbetrodd timestamp; spara privat före start. Ingen automatisk betting. Testa förklarbarhet och coverage. Spikkandidater efter rankning, toppscore utan extra riskregel, inga delade rankettor som spikar. Score är inte verifierad vinstsannolikhet.
4. Om Kalle uttryckligen önskar en rad, konstruera ett budgetbegränsat hypotetiskt system efter rankning med verifierat pris och aktuella strykningar. Ingen automatisk insats. Ingen höjd budget; om underlaget är för tunt eller ingen trovärdig spik, avstå eller redovisa osäkerheten.
5. Efteråt: hämta officiell resultatfil privat, importera till JSONL och kör:
```bash
python research/camaro_shadow.py evaluate /private/new-lock.json \
  /private/result-rows.jsonl /private/new-evaluation.json
```
Utvärdera top1/top3/logloss/Brier, träff per spikkandidat, datatäckning, matched/excluded field. Låt sena strykningar/fältändringar ge explicit exklusion, ersätt inte missade hästar i efterhand. Rapportera attrition/selektionsbias. Spara även dåliga omgångar. Samla flera omgångar innan modellpromotion. Låsflödet är testat på syntetiska data (tid, manipulering, ändrat fält), inte än på verkliga nya card.

## 7. Vad vi gör medan vi väntar

Kalle bad om idéer och fick följande rekommendation; **detta är ännu inte implementerat utöver redan angivna features**:
1. Kapacitetsindex: skilj snabbhet från kvaliteten på motståndet, prestationsnivå före senaste placering. Börja med det befintliga Elo-måttet men pröva robust normaliserad fart *villkorat på* distans/startmetod och historiskt motstånd, färskhet. Dra inte slutsatsen att en snabb tid alltid är bättre.
2. Banförhållanden, klass/ras/disciplin och permanent häst-ID är främsta dataluckor. Säkra officiella pre-race-startlistor och tillåtna exportfält. Normalisera tider utan att använda framtida tid på måldagen. Separera kallblod, varmblod, monté, autostart, volt, tillägg och spårtrappa om information finns. Saknad data får inte ersättas med påhittad kategori.
3. Testa kuskbyte och villkorad galopprisk med antal kända starter, utjämning, hästens kapacitetsrisk. Kusk/tränarresidual är prediktiv proxy, inte kausal effekt.
4. Jämför alternativa modellfamiljer (LightGBM, CatBoost, ensemble, enkel softmax) om paketdata finns. Samma pre-race-features, strikta rullande utvecklingsfolds, samma lopp, samma baslinje, inga marknadsfeatures. Välj modeller på utvecklingsdata; december får endast vara tidigare inspekterad diagnostik. Bevara frysta shadow-kandidaten orörd som referens. Inga nya vikter/val för första framåtblickande test efter resultat.
5. Om nya utmanare blir lovande, frys dem separat och testa på framtida omgångar parallellt; inte en ny jakt på efterhandsrader. Utvärdera spikprecision på lika täckning först efter att rankning fungerar.

## 8. Snabb dokumentationsindex

- [HANDOVER_2026-12-27.md](HANDOVER_2026-12-27.md): första delen av dagen, tidiga modeller, Örebro före start.
- [CAMARO_RANKING_FIRST.md](CAMARO_RANKING_FIRST.md): låsta principer och rapporterade Örebro-resultat.
- [CAMARO_DATA_SOURCES_20261227.md](CAMARO_DATA_SOURCES_20261227.md): första exportmetod och åtkomst.
- [CAMARO_IRIS_EXPORT_AUDIT_20261227.md](CAMARO_IRIS_EXPORT_AUDIT_20261227.md), [CAMARO_IRIS_REPLAY_20261227.md](CAMARO_IRIS_REPLAY_20261227.md): första massleveransen.
- [CAMARO_IRIS_2026_EXPANSION_20261227.md](CAMARO_IRIS_2026_EXPANSION_20261227.md): hela materialet och jämförbar replay.
- [CAMARO_LONGITUDINAL_20261227.md](CAMARO_LONGITUDINAL_20261227.md): featuregrupper, resultat och fryst kandidat.
- [CAMARO_SHADOW_AND_SPIKES_20261227.md](CAMARO_SHADOW_AND_SPIKES_20261227.md): spiktest, frysta jämförelsemodeller och framåtblickande protokoll.

**Kortversion:** vi har gått från ~9,4k till ~78,5k starter och från 25% till 31,5% rank-1-träff i en större historisk forskningsjämförelse. Det är lovande, inte färdig validering. Återskapa privat data, behåll frysta ranker, bygg eventuell kapacitets-/ML-utmanare separat, och gör det första riktiga framtidstestet på en svensk omgång. 
