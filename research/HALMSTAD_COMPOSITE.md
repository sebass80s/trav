# Halmstad – förregistrerad sammansatt forskningspilot
2026-12-16, före loppen 19 december. Separat från tidigare fryst delvariabelpilot. Ingen spelrekommendation eller ekonomisk simulering.

## Reproduktion och kuskdata
Tidigare pilot_combined.csv SHA256 f1a314b43498bf2f74c0c3bb8b84a3bab84b251a31211f52d5aa9d577b833706 verifierad; lokala features.py och class_features.py kördes om på kopior av råtranskriberingarna. Alla 92 sammanfogade rader och fältvärden exakt lika.
Kuskar matchades manuellt via startlistor https://sulkysport.se/lopp/halmstad-2026-12-19/ och https://www.sverigetravet.se/startlistor/v75-startlista.
Årsstatistik: https://farsanstrav.se/kuskar/ (öppnad vy crawlad 15 dec) och https://farsanstrav.se/kuskligan/ (öppnad vy uttryckligen t.o.m. 14 dec 2026). Överlappande kontrollerade värden lika; exakt slutdatum för hela katalogen inte verifierat. Geografisk täckning och separation mellan monté och sulky inte verifierade. Årssegerandel är inte aktuell kuskform eller kausal kuskeffekt. Ole Johan Östre och Østre visas separat i källan; exakt stavningsmatchning, inte summering. Namnmatchning inte oberoende dubbelgranskad.
38 olika kuskar, 25 matchade, 77/92 ekipage med statistik. Per lopp: 11,13,10,11,8,11,13.
Ny fil pilot_drivers.csv SHA256 fb3ca3e3ce2de0942d42ffc5497c859094267dee066daefc8ad914cbca7de8c8.

## Prototyp
Oförändrade vikter. Form och galopp enligt tidigare pilot. För fart (lägre tid bättre), klassproxy (högre medianförstapris) och kuskens årssegerandel används percentil mot övriga observerade hästar i samma lopp, lika värde ger halv poäng. Minst tre observerade hästar per lopp för respektive transformering. Minst två tider, två prisuppgifter respektive 20 kuskstarter. Ingen start-, distans- eller stallformspoäng: saknas. Förstapris är proxy, inte faktisk motståndarkvalitet.
Saknade modellvikter imputeras neutralt med 50/100 i separat experimentell mittpunktsberäkning. Samtidigt rapporteras nedre/övre gräns vid alla möjliga saknade poäng 0–100; inte statistiskt konfidensintervall. Fyra hästar saknar samtliga operationaliserade variabler och har enbart neutral imputation. Ingen sannolikhetskalibrering. Gränser täcker inte fel i observerade data eller modellval.
Täckning i antal hästar per variabel: form 83, fart 15, klassproxy 79, kusk 77, galopp 83. 18 hade minst två tider, men tre fall saknade tillräckligt antal jämförbara hästar i loppet. Täckningsfördelning (%: antal): 0:4, 10:5, 40:3, 50:9, 60:57, 70:2, 80:12. Medel 55,869565%. 71/92 minst 60%, 12/92 minst 80%. Ingen strikt dominans av någon häst över samtliga övriga inom gränserna i något lopp.
partial_model.csv SHA256 fc50535eca3cb707c9eeffc07db786c247c21b1c05adec589d0913033b603344.
Kuskjoin och prototyp körda lokalt inklusive syntetiska tester. En felaktigt formulerad aggregerad dominansdiagnostik upptäcktes och rättades; CSV oförändrad efter omkörning.

## Marknadsreferens
Efter lokal kompositberäkning hämtades offentliga heltalsavrundade streck från https://www.sverigetravet.se/startlistor/v75-startlista (hämtad 16 dec, exakt marknadstidpunkt ej angiven, visad omsättning 361222 SEK). Summa per avdelning 99,100,99,99,101,101,100. Används som ordningsreferens, inte sannolikheter. Ingen oddsdata i modellen. Manuell transkribering, ej oberoende verifierad.
pilot_comparison.csv SHA256 d4a80e67134f404f231a2be23d19461855c907a4c4776c3099ce6e90b276044d.
compare_pilot.py körd lokalt inklusive syntetiska tester: lika värden, saknade vinnare i täckningsurval, strykningar, ogiltiga vinnare. Efter loppen: jämför vinnarens percentil och top-1-kredit (1/k för k delade förstaplatser), lika vikt per utvärderingsbart lopp. Redovisa fulla fält och identiska delurval med minst 60% modelltäckning separat. Strykningar tas bort från utvärderingsfältet utan att räkna om förhandspoäng. Dött lopp kräver separat dokumentation. Ingen validering ännu.
Råtranskriberingar och CSV publiceras inte i det publika repot; chattbilagor och temporär arbetsmiljö, kontrollsummor för exakt identifiering. Main oförändrad. Utfall saknas; nästa faktiska utvärdering efter 19 december.
