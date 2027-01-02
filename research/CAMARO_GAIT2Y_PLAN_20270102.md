# Galopp och villkorad vinst – plan 2 januari 2027

Samma historiska månadsfönster som [Bas](CAMARO_2Y_20270102.md). Bevara alla lås. Ingen marknadsdata. Analysera samtliga lopp, juli–november respektive december separat.

1. Jämför galopprisk från hästens historik, befintlig kontext med spår och startmetod samt utökning med kuskens och ekipagets tidigare galopper. Primärt Brier på känd status. Uppdatera efter hela datum.
2. Skatta vinst givet registrerad felfri start med logistisk regression på Bas relativt fältet och logaritmen av fältstorleken. Jämför med tillägg för tidigare felfria placeringar och vinster. Mät på kända felfria starter.
3. Väg ihop vinst givet felfritt och vinst trots galopp med prognostiserad risk. Normalisera inom loppet. Jämför med direkt logistisk kontroll och Bas. Primärt vinnare rankad etta, även topp tre, log loss och Brier. Okänd status ingår i totaltest men utesluts från villkorad träning. Kontrollera även Bas förstaval per riskgrupp.

Explorativt på redan granskad historik. Ingen automatisk ändring av spikar.
