# M06 — Casos sintètics de validació

Casos de disseny amb resultat esperat, ara executats contra el prototip M06 mitjançant fixtures sintètiques. Vegeu la [verificació tècnica](verificacio-tecnica.md). No acrediten validesa jurídica. El JSON original es conserva com a registre de les expectatives de disseny.

Per fer les fixtures breus, s’assumeixen M05 resolt, mateixa unitat, fets revisats i evidenciats, cribratge complet i altres regles descartades. Tots els booleans no indicats són falsos **només en aquestes fixtures**. En una entrada real, absència = desconegut. Les hipòtesis de cada cas substitueixen aquests valors. «Resolt» significa proposta de classe, no conformitat ni aprovació.

| Cas | Escenari | Estat esperat | Classe | Regles principals |
|---|---|---|---|---|
| M06-C01 | Qualificació encara pendent | pendent_informacio | — | M06-G01 |
| M06-C02 | Fora MDR/IVDR | no_aplicable | — | M06-G02 |
| M06-C03 | Versió o finalitat canviada | revisio_experta | — | M06-G03 |
| M06-C04 | Decisions sense impactes de classe superior | resolt | IIa | M06-D01, M06-G09, M06-G11 |
| M06-C05 | Impacte greu amb cirurgia | resolt | IIb | M06-D01, M06-D03, M06-G09 |
| M06-C06 | Mort o deteriorament irreversible | resolt | III | M06-D01, M06-D02, M06-G09 |
| M06-C07 | Gravetat desconeguda no baixa a IIa | pendent_informacio | — | M06-G04, M06-D01 |
| M06-C08 | Monitoratge sense perill immediat | resolt | IIa | M06-D04, M06-G09 |
| M06-C09 | Monitoratge vital amb perill immediat | resolt | IIb | M06-D04, M06-D05, M06-G09 |
| M06-C10 | Monitoratge i decisió amb impacte mortal | resolt | III | M06-D02, M06-D05, M06-G09 |
| M06-C11 | Finalitat residual documentada | resolt | I | M06-D09, M06-G11 |
| M06-C12 | Software anticonceptiu | resolt | IIb | M06-D06, M06-G09 |
| M06-C13 | Només control de dispositiu IIb | resolt | IIb | M06-G06, M06-G11 |
| M06-C14 | Finalitat pròpia IIa i control de dispositiu III | resolt | III | M06-G07, M06-D01, M06-G09 |
| M06-C15 | Possible Regla 9 sense valoració completa | revisio_experta | — | M06-D08 |
| M06-C16 | Sistema tancat amb límit de producte pendent | revisio_experta | — | M06-D07, M06-G03 |
| M06-C17 | IVD per idoneïtat de donacions | resolt | D | M06-V01, M06-G09 |
| M06-C18 | Compatibilitat immunològica sense marcador D | resolt | C | M06-V04, M06-G09 |
| M06-C19 | Compatibilitat ABO | resolt | D | M06-V04, M06-V05, M06-G09 |
| M06-C20 | Proves genètiques humanes | resolt | C | M06-V14, M06-G09 |
| M06-C21 | Cribratge de càncer | resolt | C | M06-V13, M06-G09 |
| M06-C22 | Autodiagnòstic general | resolt | C | M06-V19, M06-G09 |
| M06-C23 | Autodiagnòstic de glucosa en orina sense altra regla | resolt | B | M06-V20, M06-G09 |
| M06-C24 | Excepció d’autodiagnòstic no elimina altra regla C | resolt | C | M06-V20, M06-V16, M06-G09 |
| M06-C25 | Prova prop del pacient amb finalitat D | resolt | D | M06-V21, M06-V02, M06-G09 |
| M06-C26 | IVD residual amb exclusió documentada de regles 1–5 | resolt | B | M06-V23, M06-G11 |
| M06-C27 | IVD amb cribratge incomplet | pendent_informacio | — | M06-G04, M06-G11 |
| M06-C28 | Només controla instrument classe A | resolt | A | M06-G06, M06-G11 |
| M06-C29 | Interpretació pròpia i control d’instrument IVD | revisio_experta | — | M06-G08, M06-V13 |
| M06-C30 | Al·legació Regla 5 per a software | revisio_experta | — | M06-V22 |
| M06-C31 | Al·legació de material de control | revisio_experta | — | M06-V24 |
| M06-C32 | Classe prèvia discrepant | revisio_experta | — | M06-G10, M06-D01 |
| M06-C33 | Classe prèvia concordant | resolt | IIa | M06-G10, M06-D01 |
| M06-C34 | Fet només declarat | pendent_informacio | — | M06-G04 |
| M06-C35 | Accessori independent no hereta classe del producte | resolt | I | M06-G05, M06-D09 |
| M06-C36 | Determina càrrega infecciosa d’una malaltia mortal amb monitoratge crític per a la gestió del pacient | resolt | D | M06-V03, M06-G09, M06-G11 |
| M06-C37 | Detecta presència o exposició a agent de transmissió sexual | resolt | C | M06-V06, M06-G09, M06-G11 |
| M06-C38 | Detecta agent infecciós en sang o líquid cefalorraquidi sense risc alt o presumptament alt de propagació | resolt | C | M06-V07, M06-G09, M06-G11 |
| M06-C39 | Detecta agent infecciós i un resultat erroni comporta risc significatiu de mort o discapacitat greu per a individu, fetus, embrió o descendència | resolt | C | M06-V08, M06-G09, M06-G11 |
| M06-C40 | Cribratge prenatal de dones per determinar estat immunitari respecte d’agents transmissibles | resolt | C | M06-V09, M06-G09, M06-G11 |
| M06-C41 | Estat infecciós o immunitari amb risc que un resultat erroni generi decisions amb perill vital per al pacient o descendència | resolt | C | M06-V10, M06-G09, M06-G11 |
| M06-C42 | Diagnòstic d’acompanyament (companion diagnostic), amb qualificació específica documentada | resolt | C | M06-V11, M06-G09, M06-G11 |
| M06-C43 | Estadificació de malaltia amb risc que un resultat erroni generi decisions amb perill vital per al pacient o descendència | resolt | C | M06-V12, M06-G09, M06-G11 |
| M06-C44 | Monitoratge de medicaments, substàncies o components biològics amb risc que un resultat erroni generi decisions amb perill vital per al pacient o descendència | resolt | C | M06-V15, M06-G09, M06-G11 |
| M06-C45 | Cribratge de trastorns congènits en embrió o fetus | resolt | C | M06-V17, M06-G09, M06-G11 |
| M06-C46 | Cribratge de trastorns congènits neonatals quan no detectar-los i tractar-los pot causar perill vital o discapacitat greu | resolt | C | M06-V18, M06-G09, M06-G11 |
