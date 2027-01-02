# Trädbaserade vinnarmodeller – plan 2 januari 2027

Jämför CatBoost, LightGBM och XGBoost med [2Y Bas](CAMARO_2Y_20270102.md). Samma aktiva hästar, variabler i IDX och historik från januari 2025, sex föregående hela träningsmånader per testmånad juli–december 2026. December till och med 27:e särredovisas. Redan undersökta perioder. Behåll alla lås. Ingen marknadsinformation.

Varje trädmodell får samma fältcentrerade Bas-variabler och logaritmerad fältstorlek som direkt logistisk kontroll utan extra felfri historik. Även Bas jämförs separat med sin ursprungliga skattning. Binär log loss per häst. Delade segrar delas i viktade positiva och negativa rader i träning. Normalisera prognoser till summa ett inom loppet. 200 träd, inlärningstakt 0,05, maxdjup 5 och L2 5, utan teststyrd tidig stoppning, efterjustering eller sökning. Fast frö 20270102. Trädbyggarna har olika standardinställningar i övrigt.

Primärt vinnare rankad etta, sedan topp tre, log loss och Brier. Datumparade 95-procentsintervall mot Bas, månadssiffror och antal ändrade förstaval. Kontrollera dessutom de åtta tidigare verifierade V75-omgångarna separat som litet överlappande urval. Inga spik- eller systemändringar.
