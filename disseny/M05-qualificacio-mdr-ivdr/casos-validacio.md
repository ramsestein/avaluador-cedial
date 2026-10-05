# M05 — Casos de validació

[Inici](README.md)

Casos sintètics proposats per revisar les taules. **No són expedients reals, precedents aprovats ni tests executats d’un motor.** Els fets descrits com a validats són hipòtesis del cas. Abans de codificar-los cal confirmació experta dels resultats esperats.

| ID | Cas i fets assumits | Resultat esperat | Regles |
|---|---|---|---|
| T01 | **Arxiu pur**. Software confirmat, només arxiu, sense contribució mèdica pròpia ni cap via especial. | NO_MDSW_VIA_ORDINARIA | M05-R09 |
| T02 | **Cerca amb interpretació clínica**. Cerca que interpreta dades individuals per suport diagnòstic; finalitat MDR validada, cap finalitat IVD ni via especial. | MDSW_MDR | M05-R10 M05-R13 M05-R14 |
| T03 | **Agregació epidemiològica**. Analitza dades de persones però el resultat només és poblacional, sense acció individual ni vies especials. | NO_MDSW_VIA_ORDINARIA | M05-R11 |
| T04 | **Benestar general**. Acció individual però únicament finalitat no mèdica verificada; vies especials descartades. | NO_MDSW_VIA_ORDINARIA | M05-R12 |
| T05 | **Interpretació IVD**. MDSW propi validat, finalitat IVD i informació només de dispositius IVD. | MDSW_IVDR | M05-R13 M05-R15 |
| T06 | **Fonts mixtes amb predomini IVD**. Finalitat amb encaix IVD, fonts mixtes; el revisor valida el predomini qualitatiu IVD. | MDSW_IVDR | M05-R16 |
| T07 | **Fonts mixtes amb predomini MDR**. Finalitat MDR, fonts mixtes; predomini de dades de dispositius mèdics no IVD justificat. | MDSW_MDR | M05-R17 |
| T08 | **Fonts mixtes sense justificació**. MDSW confirmat però sense justificació de contribució de les fonts. | REGIM_PENDENT; mantenir qualificació MDSW | M05-R18 |
| T09 | **Entrenament amb analítiques**. S’han usat analítiques només per entrenar; en ús processa una imatge mèdica no IVD per diagnòstic, finalitat MDR validada. | MDSW_MDR; entrenament no activa R15 | M05-R14 |
| T10 | **Accessori sense finalitat pròpia**. Encaix d’accessori verificat, sense finalitat mèdica pròpia, règim del dispositiu MDR conegut. | ACCESSORI_MDR | M05-R06 |
| T11 | **Control sense finalitat pròpia**. Controla equip IVDR, relació de component validada i sense finalitat mèdica pròpia. | SOFTWARE_CONTROL_REGULAT; règim IVDR | M05-R07 |
| T12 | **Control amb finalitat pròpia**. Software amb finalitat mèdica pròpia i control de dispositiu; necessita delimitar el règim de la combinació. | Continuar MDSW i conservar control; revisió del règim si cal | M05-R08 |
| T13 | **Annex XVI possible**. Funció sense finalitat mèdica amb vincle possible a producte Annex XVI. | REVISIO_EXPERTA; no activar exclusió ordinària | M05-R04 |
| T14 | **No software**. Instrument físic sense unitat software delimitada. | FORA_COBERTURA_M05, no fora MDR/IVDR | M05-R03 |
| T15 | **Desenvolupament intern**. MDSW MDR ja qualificat, ús només dins Hospital. | MDSW_MDR i derivació M07; cap exempció automàtica | M05-R19 |
| T16 | **RUO contradictori**. Etiqueta només recerca i documentació amb finalitat diagnòstica IVD específica. | REVISIO_EXPERTA; no excloure IVDR per etiqueta | M05-R01 M05-R05 |
| T17 | **Sense CE ni rendiment acreditat**. Finalitat i funcions MDSW MDR ben documentades; falta CE i evidència de rendiment. | MDSW_MDR; conformitat pendent fora de M05 | M05-R13 M05-R14 |
| T18 | **Classificació prèvia no coincident**. Informe previ d’una altra finalitat o versió sense justificació d’equivalència. | No reutilitzar; executar qualificació amb dades actuals | M05-R02 |
| T19 | **Finalitat desconeguda**. Identitat coneguda però finalitat absent o contradictòria. | PENDENT_INFORMACIO o REVISIO_EXPERTA | M05-R01 |
| T20 | **Plataforma modular**. Funció d’arxiu i funció d’anàlisi diagnòstica, amb límits i dependències identificats. | Resultat separat per funció; conservar interfícies necessàries | M05-R20 |
| T21 | **Combinació integral**. Producte integral amb components mèdics i IVD. | REVISIO_EXPERTA; no aplicar ponderació de dades al producte integral | M05-R04 |
| T22 | **Control amb règim desconegut**. Control regulat confirmat, però falta règim documentat de l’equip. | Control confirmat, règim pendent; no declarar no regulat | M05-R07 |

## Propietats que haurà de provar el motor

- Mateixos fets verificats i mateixes versions: mateixa sortida estructurada.
- Eliminar una dada decisiva genera pendent; no genera una resposta negativa.
- Afegir una afirmació contradictòria exigeix revisió abans de la conclusió afectada.
- Canviar només la ubicació cloud/local no canvia la qualificació.
- Afegir supervisió humana no elimina per si sol la finalitat mèdica.
- Declarar ús intern o manca de CE no converteix un MDSW en no-MDSW.
- Regles de règim només s’avaluen després de qualificar o identificar la via especial.
- Un sol resultat principal per unitat, amb dimensions parcials i derivacions addicionals explícites.
