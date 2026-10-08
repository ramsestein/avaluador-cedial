# M05 — Casos de validació

Versió 0.2.0; estat: `casos_sintetics_pendents_validacio_experta_no_executats`. Casos sintètics de disseny, no aprovació jurídica.

| ID | Cas | Fets | Resultat esperat | Regles |
|---|---|---|---|---|
| T01 | Arxiu pur | Software confirmat, només arxiu, sense contribució mèdica pròpia ni cap via especial. | NO_MDSW_VIA_ORDINARIA | M05-R09 |
| T03 | Agregació epidemiològica | Analitza dades de persones però el resultat només és poblacional, sense acció individual ni vies especials. | NO_MDSW_VIA_ORDINARIA | M05-R11 |
| T04 | Benestar general | Acció individual però únicament finalitat no mèdica verificada; vies especials descartades. | NO_MDSW_VIA_ORDINARIA | M05-R12 |
| T08 | Fonts mixtes, finalitat MDR confirmada | MDSW amb fonts mixtes; la qualificació es limita a la finalitat MDR documentada. | MDSW_MDR |  |
| T10 | Accessori sense finalitat pròpia | Encaix d’accessori verificat, sense finalitat mèdica pròpia, règim del dispositiu MDR conegut. | ACCESSORI_MDR | M05-R06 |
| T12 | Control amb finalitat pròpia | Software amb finalitat mèdica pròpia i control de dispositiu; necessita delimitar el règim de la combinació. | Continuar MDSW i conservar control; revisió del règim si cal | M05-R08 |
| T13 | Annex XVI possible | Funció sense finalitat mèdica amb vincle possible a producte Annex XVI. | REVISIO_EXPERTA; no activar exclusió ordinària | M05-R04 |
| T15 | Desenvolupament intern | MDSW MDR ja qualificat, ús només dins Hospital. | MDSW_MDR i derivació M07; cap exempció automàtica | M05-R19 |
| T17 | Sense CE ni rendiment acreditat | Finalitat i funcions MDSW MDR ben documentades; falta CE i evidència de rendiment. | MDSW_MDR; conformitat pendent fora de M05 | M05-R13, M05-R14 |
| T18 | Classificació prèvia no coincident | Informe previ d’una altra finalitat o versió sense justificació d’equivalència. | No reutilitzar; executar qualificació amb dades actuals | M05-R02 |
| T19 | Finalitat desconeguda | Identitat coneguda però finalitat absent o contradictòria. | PENDENT_INFORMACIO o REVISIO_EXPERTA | M05-R01 |
| T20 | Plataforma modular | Funció d’arxiu i funció d’anàlisi diagnòstica, amb límits i dependències identificats. | Resultat separat per funció; conservar interfícies necessàries | M05-R20 |
| T22 | Control amb règim desconegut | Control regulat confirmat, però falta règim documentat de l’equip. | Control confirmat, règim pendent; no declarar no regulat | M05-R07 |
| T23 | Finalitat mèdica fora de MDR | Software amb finalitat mèdica documentada que no queda dins l’abast MDR d’aquesta eina. | FORA_ABAST_MDR; no assignar classe MDR | M05-R13, M05-R21 |
