# Träningsfönster och samstämmighet, 29 december

Utgångspunkt 89b095c. Samma rullande testmånader september–november. December är redan inspekterad diagnostik. Träna på två, fyra och sex hela föregående månader med lika historik för hästvariablerna. Jämför converted med och utan individuell fartprofil. Villkorad softmax och histogramgradientboosting enligt tidigare inställningar, samt lika blandning av deras normaliserade poäng. Inga marknadssignaler.

Jämför topp 1 och 3, log loss och Brier. Primär kontrast är sex månaders blandning med profil mot två månaders converted softmax. Redovisa också utan Solvalla, datumklustrad osäkerhet och jämförelser inom samma modell. Ingen automatisk modelländring.

Efter rankning, pröva om softmax och boosting väljer samma unika etta. Jämför blandningens träffandel vid enighet och oenighet. Kontrollera även vid samma urvalsstorlek på samma bandagar med minst sju lopp. Välj högsta unika blandningsetta mot att först prioritera eniga lopp och därefter högsta poäng. Vid ingen enighet behåll ordinarie val. En kandidat per dag och bana. Mät byten och nettot. Primärt sex månader med profil. Inga V75-anspråk eller ändrade spikregler.
