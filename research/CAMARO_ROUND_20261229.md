# Camaro • framåtblickande omgångsrapport 29 december 2026

Den frysta referensen all_extended och jämförelsen Converted är oförändrade. 6M är en separat forskningskandidat vald efter [historiska jämförelser](CAMARO_WINDOWS_20261229.md). Ingen ändring av produktion eller tidigare testprotokoll. Marknadsdata saknas i modell och systemval.

## Reproduktion

Kör i research. Spara alla indata och utdata utanför repot. Använd samma privata historik som i tidigare analyser. PDF kräver ReportLab och DejaVu Sans.

```bash
python camaro_freeze6.py "$HISTORY" > "$PRIVATE/rebuilt6.json"
cmp "$PRIVATE/rebuilt6.json" camaro_6m_frozen_20261229.json
python camaro_round.py lock "$HISTORY" "$PRIVATE/card.json" "$PRIVATE/preview.json"
python camaro_round_pdf.py "$PRIVATE/preview.json" "$PRIVATE/report.pdf"
python camaro_round.py evaluate "$PRIVATE/preview.json" "$RESULTS" "$PRIVATE/evaluation.json"
python -m unittest discover -p 'test_camaro*.py'
```

6M tränades på 4 243 lopp juni–november 2026 med historik från januari. Den separata galoppskattningen använder oktober–november och påverkar inte rankningen. Original och Converted läses från sina frysta filer. Kontrollsummor kontrolleras för alla tre. Ingen träning vid prognos.

Använd kortformatet från camaro_longitudinal_score.validate med sju lopp i stigande loppnummer, individuell startdistans och faktiskt spår. Kontrollera namn, personal, strykningar och tider mot officiellt underlag. Använd tidszon. Varje version får en egen fil. Kontrollsumman upptäcker förändringar om den jämförs med sparat original och utgör ingen oberoende tidsstämpel.

## Ordning och tolkning

1. Ranka hela fältet med varje modell. Poängen summerar till ett per lopp. Rapporten visar dem multiplicerade med 100. Gap under 3, 3 till under 10 och minst 10 är endast beskrivande intervall. Bidrag i rapporten summerar grupper av koefficienter gånger skillnaden i variabelvärde mellan 6M-ettan och tvåan. De fyra största visas efter absolutbelopp.
2. Välj bland unika 6M-ettor efter fallande poäng. Vid samma poäng mellan lopp går lägre avdelningsnummer först. Enighet, marginal och separat risk används endast som diagnostik.
3. Bygg alternativen A, B och C med en, två och tre spikar. D har en spik och två hästar i andra spikkandidatens lopp. Samma fördelning som i camaro_singles, 100 kr och 60 öre per rad. Vid delad plats över streckgränsen utelämnas alternativet. Identiska rader ger bara ett unikt system.

Efter start jämförs fullständiga officiella resultat med låsta nummer och hästnamn. Avvikande fält, saknad vinnare och dubbletter utesluts. Systemträffar rapporteras bara vid sju matchade lopp. Delad seger ger delad vikt i rankmåtten och träff för ett system som täcker minst en vinnare. Utvärderingen räknar täckta lopp, inte utbetalning. Följ topp 1, topp 3, log loss och Brier på samma lopp över flera omgångar.

## Första preliminära kontroll

Axevalla 31 december. Underlag från Veikkaus banprogram och Hästodds startlista den 29 december. Historik till och med 27 december. Tre av 93 namn saknade aktiv träff. Namnmatchning utan stabilt ID och strykningar återstår att kontrollera. Samtliga 93 poäng för vardera Original och Converted matchade separata tidigare beräkningar inom 1e-10. 6M reproducerades byte för byte. 44 tester passerade. A och D gav samma rader.

Den privata förhandsbilden låstes 29 december 21.31 UTC. Den är en provkörning. Vid slutlig kontroll före start sparas en separat version och de tidigare primära låsen enligt [kapacitetsprotokollet](CAMARO_CAPACITY_20261229.md). Ingen version väljs ut i efterhand efter resultat.
