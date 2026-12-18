# Manual del projecte Avaluador CEDIAL

**Versió del manual:** 0.1.0  
**Estat del projecte:** aplicació completa i funcional; regles pendents d’aprovació institucional  
**Data de redacció:** 2026-09-27

Aquest document explica què és l’Avaluador CEDIAL, com està construït, com s’utilitza, com es verifica, com es podria desplegar i com s’ha de mantenir quan canvia una font jurídica, una guia o un criteri intern. És alhora manual d’arquitectura, manual d’operació i manual de governança.

L’aplicació és completa i funcional: tot el circuit, del formulari a l’avaluació, es fa al navegador; el servidor de l’aplicació només en serveix les pàgines i en desa l’expedient ([portal/README.md](portal/README.md#les-carpetes-de-lexpedient)). Les regles que aplica, però, no estan aprovades: no és un producte regulador en producció ni substitueix el CEDIAL, els assessors jurídics, els responsables clínics, els òrgans d’ètica, els responsables de protecció de dades o els organismes notificats. Els resultats actuals són propostes de classificació i registres de revisió. La decisió institucional continua fora del càlcul automàtic.

## 1. Què resol el projecte

L’objectiu és convertir una sol·licitud d’avaluació d’una solució digital, un producte sanitari, un component de software o un sistema d’IA en un expedient estructurat i reproduïble. El motor separa preguntes que sovint es barregen:

1. Quina és exactament la unitat que s’està avaluant?
2. És producte sanitari, software sanitari, accessori o component?
3. Li és aplicable MDR i quina classificació proposa el conjunt de regles?
4. És un sistema d’IA segons la definició aplicable?
5. L’AI Act és aplicable i hi ha alguna exclusió acreditada?
6. Hi ha indicis d’una pràctica prohibida?
7. Hi ha una via d’alt risc per la relació amb un producte o pel cas d’ús?
8. Quins disparadors de transparència, GPAI o altres revisions s’han d’estudiar?
9. Quins rols tenen els actors, en quin règim i en quina fase?
10. Quines obligacions són aplicables, quines evidències les cobreixen i quines qüestions s’han de derivar?
11. Hi ha prou informació per preparar una proposta?
12. Qui ha adoptat la decisió institucional i com es farà el seguiment?

El motor no redueix aquestes preguntes a una puntuació global. Una classificació MDR, una categoria d’alt risc de l’AI Act, un nivell de risc clínic i el compliment d’una obligació són dimensions diferents i tenen sortides separades.

## 2. Principi central: determinisme amb governança

El càlcul és determinista quan rep la mateixa entrada, el mateix codi i el mateix paquet de regles. Això significa que:

- no consulta una web durant l’execució;
- no demana a un model d’IA que decideixi una categoria jurídica;
- no interpreta text lliure com si fos un fet verificat;
- no tracta una dada desconeguda com un “no”;
- no converteix una declaració del sol·licitant en una prova;
- no actualitza fonts, regles o obligacions automàticament;
- conserva la traça de l’entrada, del paquet i del codi utilitzats.

La determinació no prové només del codi Python. Es construeix amb quatre capes que s’han de conservar coordinades:

1. **Font documental:** text legal, guia o criteri intern identificat, amb versió, procedència i estat.
2. **Regla o taula de decisió:** traducció explícita de la font a condicions, excepcions, estats i efectes.
3. **Codi:** implementació que valida l’entrada, executa la taula i produeix una sortida estable.
4. **Casos de prova i decisió:** exemples positius, negatius, desconeguts, contradictoris i de frontera, juntament amb l’ADR que explica el criteri.

Si canvia una capa material, el paquet deixa de ser el mateix. Els fitxers `paquet-mXX.lock.json` contenen empremtes SHA-256 i fan que el motor s’aturi si el paquet ha canviat sense revisió.

## 3. Estat actual i què encara no està aprovat

Els mòduls M00–M18 i M19, la revisió del software comercial amb IA, tenen contractes, prototips i proves en diferents graus de maduresa. El projecte marca tots els resultats com a prototip no aprovat perquè encara falta l’aprovació jurídica i institucional de les regles i del procediment CEDIAL.

En particular:

- M05–M13 disposen de regles de prova i fonts verificades parcialment per a les seves cobertures concretes.
- M14 té la porta de seguretat implementada, però encara no conté una taula institucional aprovada d’obligacions.
- M15 verifica evidències que li arribin d’una matriu M14; no crea obligacions.
- M16 prepara una proposta només si política, plantilla i M15 ho permeten; no emet una conclusió institucional.
- M17 registra una decisió que ja ha adoptat el CEDIAL; no la recomana ni la substitueix.
- M18 obre tasques de revisió davant canvis, incidents o fonts noves; no recalcula cap resultat.
- M19 prepara l’esborrany d’un dictamen o d’una orientació per al software comercial amb IA (secció 6.6). El dictamen necessita la firma interna de la persona responsable, i aquesta firma no és una firma electrònica qualificada ni una decisió aprovada del CEDIAL.

La base documental es troba a [`referencies/`](referencies/README.md). El catàleg canònic és [`referencies/cataleg-fonts.json`](referencies/cataleg-fonts.json). La guia de l’AI Act Service Desk — Guideline Explorer és una font web interpretativa registrada com a `REF-WEB-001`; no es consulta automàticament durant l’execució.

## 4. Estructura del repositori

Les carpetes tenen funcions diferents:

| Carpeta | Funció |
|---|---|
| `referencies/` | Fonts, fitxes, PDFs locals, eines aportades i notes de verificació. |
| `disseny/` | Mapa del motor, formularis, taules de decisió, casos i decisions. |
| `disseny/decisions/` | ADR i decisions de política, implementació i governança. |
| `motor_cedial/` | Codi executable, contractes d’entrada i locks de paquets. |
| `formulari/` | Formulari HTML per preparar declaracions i evidències. |
| `revisor/` | Revisor de fets i evidències, que avalua M04, M05 i M06. |
| `motor/` | Pàgina de l’expedient: executa el motor al navegador amb Pyodide. |
| `pipeline/` | Orientació del pas següent: a l’aplicació, el recorregut de l’expedient i l’enllaç per avaluar els mòduls següents; amb un fitxer del motor, els mòduls que segueixen i l’ordre per executar-los. |
| `demo/` | Pàgina de l’expedient d’exemple, generada en construir el lloc. |
| `marca/`, `index.html` | Identitat del Clínic i pàgina d’entrada. |
| `portal/` | Construcció del lloc, servidor que desa l’expedient, còpia, comprovació del desplegament i obtenció de Pyodide. |
| `scripts/` | Comprovacions de qualitat i llista de components. |
| `exemples/` | Entrades sintètiques per provar cada mòdul. |
| `tests/` | Proves unitàries i de regressió. |
| `sortides/` | Resultats locals: entrada conservada, JSON de resultat i informe Markdown. |
| `docs/`, `tareas/` | La capa de l’estàndard Kodex: especificacions, documentació, auditories, registres i tauler de tasques (en castellà). |

Els documents de `referencies/02_eines/` són material pendent d’auditoria. No són criteris aprovats pel simple fet d’estar al repositori.

## 5. Arquitectura M00–M18

Els mòduls són una cadena d’informació, no una cadena de respostes positives. Un mòdul pot concloure “no aplicable” i permetre continuar; també pot retornar “pendent” o “revisió experta” i bloquejar només els descendents que necessitin aquella dada.

### Graf funcional simplificat

```text
M00 → M01 → M02
              ├→ M03 → M05 → M06 → M07
              ├→ M04 ────────────────┘
              └→ M08 → M09 → M10
                              ├→ M11
                              ├→ M12
                              └→ M13

M07 + M11 + M12 + M13 → M14 → M15 → M16 → M17 → M18

Connexió entre branques: M07 → M11 (via de producte i necessitat de tercer).
```

El graf mostra que M00, M01 i M02 formen la base comuna de l’expedient: primer es fixa el context reproduïble, després se’n delimita l’abast i finalment s’estructuren els fets i les evidències. A partir de M02, el recorregut es ramifica: M03, M05, M06 i M07 analitzen la qualificació i la via MDR del software, mentre que M04 aporta els actors i rols i M08, M09 i M10 analitzen el sistema d’IA, el seu àmbit i les pràctiques prohibides; aquesta informació alimenta les tres comprovacions específiques M11, M12 i M13. M14 reuneix els resultats necessaris per compondre les obligacions i, a partir d’aquí, M15, M16, M17 i M18 formen una seqüència de verificació, proposta, validació institucional i seguiment. És una vista simplificada de les relacions entre mòduls: el mapa tècnic complet pot requerir entrades addicionals o fer explícites dependències de dades entre branques.

| Mòdul | Funció | Control principal |
|---|---|---|
| M00 | Fixar data, versions, expedient i empremtes | Fa reproduïble l’avaluació. |
| M01 | Admetre i delimitar l’expedient | Separa preparació tècnica d’admissió institucional. |
| M02 | Estructurar fets i evidències | Distingeix verificat, declarat, desconegut i contradictori. |
| M03 | Revisar classificacions prèvies | Només reutilitza dimensions comparables i acreditades. |
| M04 | Inventariar actors i rols | No infereix automàticament el rol jurídic. |
| M05 | Qualificar software dins MDR | Treballa per funció i finalitat prevista. |
| M06 | Classificar software MDR | Manté regla aplicada i informació pendent. |
| M07 | Determinar via reguladora | Estudia ús intern, recerca, comercialització i tercers. |
| M08 | Identificar sistema d’IA i models | Separa sistema final dels models integrats. |
| M09 | Determinar àmbit de l’AI Act | Comprova connexió territorial i exclusions limitades. |
| M10 | Cribrar pràctiques prohibides | Un indici no resolt deriva a revisió experta. |
| M11 | Examinar alt risc per producte | Aplica la via vinculada a un producte regulat. |
| M12 | Examinar alt risc per cas d’ús | Revisa la via de l’annex III i el filtre corresponent. |
| M13 | Identificar transparència i GPAI | Genera disparadors de revisió, no obligacions finals. |
| M14 | Compondre obligacions | Només treballa amb un paquet normatiu aprovat. |
| M15 | Verificar evidències | Comprova cobertura documental i derivacions. |
| M16 | Preparar proposta | No adopta una conclusió institucional. |
| M17 | Registrar validació institucional | La decisió pertany al CEDIAL. |
| M18 | Fer seguiment | Obre reavaluació quan hi ha canvis, incidents o fonts noves. |
| M19 | Revisar el software comercial amb IA | Ruta pròpia, fora de la cadena: contrasta la via declarada amb els fets revisats i prepara el dictamen o l’orientació (secció 6.6). |

El mapa complet i les dependències es troben a [`disseny/mapa-motor.json`](disseny/mapa-motor.json) i [`disseny/mapa-general-motor-cedial.md`](disseny/mapa-general-motor-cedial.md).

## 6. Com es tramita un expedient

### 6.1. Preparació

La persona sol·licitant descriu la solució, versió, mòdul, funcionalitat, finalitat prevista, context d’ús, fase, actors i documents disponibles. El formulari HTML és una ajuda per recopilar declaracions; no és el motor regulador.

La unitat d’avaluació mínima és:

```text
solució + versió + funció/mòdul + finalitat prevista
+ context d’ús + fase + actors + data d’avaluació
```

Si una mateixa solució té funcions reguladores diferents, s’han d’obrir unitats o subunitats separades. No s’ha d’aplicar una conclusió d’una funció a tota la plataforma sense justificar-ho.

La resposta Q01 alimenta la identitat estructurada de la unitat (`id`, `solucio`, `versio`, `funcio`, `finalitat` i `context_us`). Aquesta identitat no és un fet booleà ni s’ha de tornar a escriure a M06. M06-Q01 hereta aquesta identitat i només comprova la continuïtat amb M05: es marca coincident si els camps rellevants descriuen la mateixa unitat, encara que variï la redacció; es marca discrepància si canvien versió, funció, finalitat, població o context; i queda pendent si no hi ha prou informació. El fet executable `unitat_delimitada` es conserva separat i no es deriva del text literal de Q01.

### 6.2. Revisió de fets

Q02 té un editor d’actors i rols jurídics revisats per règim. El text original es conserva i cada actor/rol té estat, evidència i justificació. El botó «Exporta actors i rols per a M04» genera una entrada executable d’inventari; M04 retorna dades per a M07/M09/M13/M14 i els punts que falten per completar aquests contractes. Vegeu [connexions formulari–revisor–motor](disseny/connexions-formulari-revisor-motor.md).

Per a la identitat, el revisor conserva les declaracions de Q01 i M06-Q01, però revisa una sola identitat estructurada heretada de M05. La pantalla mostra els camps d’identitat en mode de lectura i ofereix la decisió `coincident`, `discrepància` o `pendent`; no tracta el text com una nova descripció ni el converteix automàticament en un valor booleà.

Cada fet material ha d’anar acompanyat de:

- valor o valor desconegut;
- estat (`verificat`, `declarat`, `desconegut` o `contradictori`);
- evidència i localitzador;
- revisor;
- data de revisió;
- justificació.

Una dada desconeguda no és una dada negativa. Una contradicció no és una dada negativa. Totes dues impedeixen tancar les branques que depenen d’aquella dada.

### 6.2.1. Preguntes, fets i mòduls

Les preguntes del formulari (`Q01`, `Q02`, `M06-Q01`, etc.) són punts de recollida d’informació i conserven la declaració original del peticionari. No són, per si soles, variables del motor.

El revisor transforma una o diverses preguntes en fets estructurats. Els fets tenen identificadors conceptuals estables, normalment en `snake_case`, com `finalitat_medica_propia`, `control_dispositiu`, `regim_dispositiu` o `benefici_individual`. El mateix fet pot provenir de diverses preguntes i una pregunta pot alimentar diversos fets.

```text
Q03 + Q11 ─────────────→ finalitat_medica_propia
Q12 ───────────────────→ control_dispositiu
Q12 + Q13 ─────────────→ regim_dispositiu
Q05 + Q10 ─────────────→ benefici_individual
```

Un fet no és només un text. És un valor estructurat amb validació i traçabilitat. El valor pot ser:

- booleà (`true`, `false` o desconegut);
- objecte estructurat, com la identitat d’una unitat o un dispositiu;
- llista d’objectes, com models, fonts o actors;
- matriu de valors, com el cribratge de regles MDR.

La forma general és:

```json
{
  "finalitat_medica_propia": {
    "valor": true,
    "estat": "verificat",
    "evidencies": ["E03"],
    "revisor": "R01",
    "data_revisio": "2026-10-04",
    "justificacio": "La documentació revisada confirma la finalitat declarada."
  }
}
```

La validació comprova el nom del fet, el tipus del valor, el domini d’opcions i les metadades de revisió. Un valor `verificat` exigeix evidència, revisor, data i justificació; `declarat` conserva la informació del peticionari sense donar-la per confirmada; `desconegut` i `contradictori` impedeixen aplicar automàticament les branques que en depenen.

Els mòduls consumeixen fets, no textos lliures. M05 utilitza els fets de qualificació MDR; M06 utilitza els fets de classificació i la seva matriu de regles; M07 utilitza la classificació i els rols; i els mòduls M08–M13 utilitzen els seus propis fets d’IA. Cada motor rebutja camps desconeguts o valors incompatibles amb el seu contracte.

### 6.3. Classificació separada

M05–M07 treballen la branca MDR de software. M08–M13 treballen la branca IA. Les branques només es connecten quan la norma ho exigeix: per exemple, en la via d’alt risc vinculada a producte, en la identificació de rols o en la composició d’obligacions.

### 6.4. Obligacions i evidències

M14 no pot inventar una obligació a partir de l’etiqueta “alt risc”. Cada fila d’obligació futura haurà d’indicar, com a mínim:

- identificador estable;
- font, article, apartat i versió;
- subjecte obligat;
- condicions d’aplicabilitat;
- fase i dates;
- evidència esperada;
- efecte de cert, fals, desconegut o contradictori;
- cas de prova i decisió que l’ha aprovada.

M15 només pot declarar conformitat quan existeix aquesta matriu i les evidències compleixen els criteris registrats.

### 6.5. Proposta, decisió i seguiment

M16 prepara un esborrany quan no hi ha bloquejos, hi ha plantilla i política aprovades i M15 és conforme. Si l’entrada porta la revisió del software comercial, M16 hi afegeix la clàusula interna d’ús hospitalari (`M16-R01`) i, a la via de l’annex III, la condició de comprovar el registre del sistema (`M16-R02`). M17 conserva acta, participants, abstencions, justificació, signatura o mecanisme equivalent. M18 controla les condicions i obre reavaluacions; no modifica el dictamen antic.

### 6.6. Software comercial amb IA (M19)

M19 és una ruta pròpia per al software **comercialitzat amb IA**: no passa per la cadena M00–M18 ni per M16 i M17, i l’hospital hi actua sempre com a responsable del desplegament. Contrasta la via que declara la persona sol·licitant (annex I, annex III o baix risc) amb la documentació revisada i en registra una sola classificació final; no requalifica ni reclassifica el producte. El codi obert en queda fora.

1. **Formulari.** La persona sol·licitant tria la ruta de software comercialitzat i n’omple les preguntes.
2. **Revisor.** La persona revisora contrasta la documentació del proveïdor (declaració UE de conformitat, instruccions d’ús, certificat de l’organisme notificat, EUDAMED o el registre d’IA d’alt risc), l’adequació a l’ús hospitalari i els actors de la Llei d’IA, i en desa la revisió comercial a l’expedient.
3. **Expedient.** «Avalua M19» porta la revisió al motor. La pàgina mostra l’estat, la traça (les regles que s’hi han aplicat, les condicions, els pendents i el que demana revisió manual) i el document que correspon al resultat.

Els estats de sortida són:

| Estat | Quan | Document |
|---|---|---|
| `dictamen_favorable` | Totes les comprovacions exigibles són favorables i no hi ha condicions prospectives | `dictamen.md`, per signar |
| `dictamen_favorable_condicionado` | Totes les comprovacions exigibles són favorables i hi ha condicions prospectives (articles 4, 26, 27 i 49, i l’inventari institucional) | `dictamen.md`, per signar |
| `orientacion_favorable` | Resultat favorable d’una consulta inicial: mostra la classificació i les condicions, sense dictamen | `orientacio.md` |
| `pendiente_subsanacion` | Una comprovació exigible té un «no» que es pot esmenar | `informe.md` |
| `revision_manual` | Hi ha una resposta pendent, buida o indeterminada, o un fet que el motor no pot confirmar; preval sobre la subsanació | `informe.md` |
| `fuera_de_ambito` | La petició és de codi obert | `informe.md` |

**La firma interna.** Només un dictamen favorable es pot signar. A la pàgina de l’expedient, la persona responsable n’informa el nom, el càrrec, la data de firma i una confirmació o identificador intern, i prem «Signa el dictamen». El motor comprova les empremtes de `resultat.json` i `dictamen.md`, conserva l’esborrany i escriu `dictamen-signat.md` i `signatura.json` a la carpeta `M19/`. Fora del navegador, el mateix pas és:

```sh
python3 -m motor_cedial exemples/M19/baix-risc.json --modul M19 --sortida sortides/prova-M19
python3 -m motor_cedial --signar-m19 sortides/prova-M19 --nom-signant="Persona Signant Sintètica" \
  --carrec-signant="Responsable sintètic" --data-firma=2026-12-17 --firma=CONF-SINT-001
```

La firma interna no és una firma electrònica qualificada: el nom l’escriu la mateixa persona i l’aplicació no té comptes. Tampoc no és una decisió aprovada del CEDIAL: les regles de M19 estan pendents d’aprovació (es revisen a la pàgina de regles), i la integració amb un certificat electrònic queda per a una fase posterior. Si es torna a avaluar M19 amb una entrada diferent, la firma es perd; amb la mateixa entrada es conserva.

## 7. Com utilitzar-lo

### 7.1. Requisits

L’aplicació web només necessita un navegador (secció 9.1). La línia d’ordres, que serveix per reproduir i auditar una avaluació, funciona amb Python 3.9 o posterior i la biblioteca estàndard. No necessita xarxa ni un compte extern per executar el motor.

Les ordres d’aquest manual s’executen des de la carpeta del projecte, la que conté aquest fitxer:

```sh
cd "CARPETA-DEL-PROJECTE"
```

### 7.2. Executar un mòdul

La forma general és:

```sh
python3 -m motor_cedial ENTRADA.json \
  --modul MXX \
  --sortida CARPETA_NOVA
```

A Windows l’ordre sol ser `python` en lloc de `python3`.

La carpeta de sortida ha de ser nova. El programa no sobreescriu una sortida existent. Hi escriu:

```text
entrada.json     còpia de l’entrada utilitzada
resultat.json    resultat estructurat i traça
informe.md       resum llegible per una persona revisora
```

Si l’entrada no es pot avaluar (no és un JSON vàlid, té més de 100 nivells niats, no compleix el contracte del mòdul o el paquet de regles ha canviat), el programa no escriu cap fitxer, mostra una sola línia que comença per «No s’ha completat l’avaluació:» i acaba amb el codi de sortida 2. Quan el missatge parla d’un tipus de valor inesperat, l’opció `--depura` repeteix l’execució mostrant la traça de Python.

### 7.3. Proves ràpides

Hi ha exemples executables a [`exemples/M14-18-README.md`](exemples/M14-18-README.md):

```sh
python3 -m motor_cedial exemples/M14/obligacions-pendent.json \
  --modul M14 --sortida sortides/prova-M14

python3 -m motor_cedial exemples/M15/evidencies-pendent.json \
  --modul M15 --sortida sortides/prova-M15

python3 -m motor_cedial exemples/M16/proposta-pendent.json \
  --modul M16 --sortida sortides/prova-M16

python3 -m motor_cedial exemples/M17/validacio-pendent.json \
  --modul M17 --sortida sortides/prova-M17

python3 -m motor_cedial exemples/M18/seguiment-sense-canvis.json \
  --modul M18 --sortida sortides/prova-M18
```

Els primers quatre casos queden pendents expressament. M18 retorna `seguiment_actiu` perquè no hi ha canvis, incidents ni fonts noves.

En acabar, mostra una línia amb l’estat i la conclusió i una altra amb l’**empremta del resultat** (sha256). Els mòduls que incorporen aquest resultat com a antecedent (M06, M07, M09–M13, M15 i M16) l’han de declarar a la seva entrada, juntament amb l’entrada del mòdul anterior: el motor torna a calcular l’antecedent i rebutja una empremta que no coincideixi. El [pipeline](pipeline/index.html) indica, per a cada mòdul següent, quins antecedents i quin camp d’empremta calen. Per a M06, el revisor munta aquesta entrada a partir dels fitxers de l’execució de M05 (vegeu 7.3.1); per als altres mòduls encara s’ha de preparar segons el contracte.

### 7.3.1. De M05 a M06 sense editar JSON

L’entrada de M06 incorpora l’entrada M05 completa (`entrada_m05`) i l’empremta del resultat que el motor n’ha calculat (`resultat_m05_sha256`). El revisor la munta a partir dels dos fitxers de l’execució de M05; no cal copiar cap empremta ni editar cap fitxer:

1. Al [revisor](revisor/index.html), carrega la preparació del formulari, contrasta els fets de M05 i prem «Exporta entrada del motor M05».
2. Executa-la amb el motor:

   ```sh
   python3 -m motor_cedial EXPEDIENT-M05-entrada.json --modul M05 --sortida sortides/EXPEDIENT/M05
   ```

3. Al revisor, a «Entrada M06 a partir de M05», tria l’entrada M05 que has executat (el fitxer exportat o la còpia `entrada.json` de la carpeta de sortida) i el `resultat.json` de la mateixa carpeta, indica l’expedient i prem «Munta l’entrada M06».
4. Revisa els fets de M06 —la comparació d’identitat de M06-Q01 i els fets de M06-Q02 a M06-Q11—. Si el software controla un dispositiu o hi influeix, omple’n els camps a M06-Q03; si hi ha una classificació anterior, a M06-Q37. Prem «Exporta entrada del motor M06».
5. Executa-la:

   ```sh
   python3 -m motor_cedial EXPEDIENT-M06-entrada.json --modul M06 --sortida sortides/EXPEDIENT/M06
   ```

El revisor comprova que el resultat correspon a l’entrada carregada (`reproduccio.entrada_sha256`) i, si no, el rebutja i explica per què. L’empremta que hi incorpora és la que el motor mostra a «Empremta del resultat»: el càlcul del navegador (`revisor/antecedents.js`) es contrasta a les proves, byte a byte, amb el de Python sobre tots els exemples i sortides del repositori. En aquest camí, amb el revisor obert des del repositori, el motor s’executa per la línia d’ordres; a l’aplicació construïda, el revisor avalua M05 i M06 al navegador mateix (secció 9.1). Quan executa M06, el motor torna a calcular M05 i rebutja qualsevol empremta que no sigui la del seu propi resultat; per això el `resultat.json` ha de ser de la mateixa còpia del motor i del mateix paquet de regles amb què s’executarà M06.

Si la sessió del revisor és de la mateixa unitat (la preparació del formulari o un registre de supervisió), se’n conserven les declaracions i les revisions; si no, la sessió comença només amb els fets de M06 i les evidències de l’entrada M05. La decisió «coincident» o «discrepància» de M06-Q01 s’exporta com el fet `mateixa_unitat` del motor, amb l’estat, les evidències i la justificació d’aquella fila. Un resultat M05 que no està resolt es pot incorporar, amb un avís: M06 quedarà igualment aturat. Si després es canvia un fet de M05, cal tornar a exportar M05, executar-la i muntar M06 de nou, perquè l’entrada incorporada és la que es va executar.

Els dos objectes opcionals de l’entrada M06 tampoc no s’escriuen com a JSON. A M06-Q03 (`dispositiu_controlat`) i a M06-Q37 (`classe_previa`) el revisor mostra els camps que el contracte defineix: la identitat de la unitat (sis camps), el règim, la classe i, per a la classificació anterior, l’autor, la data i les regles aplicades, una per línia. L’estat, les evidències i la justificació de la fila s’exporten com la `revisio` de l’objecte, amb la resposta (Sí o No) a la pregunta de si la documentació l’acredita; el revisor i la data són els de la capçalera. Amb tots els camps buits l’objecte no s’exporta. Un objecte a mig omplir es conserva al registre de supervisió, però no es pot exportar a M06 fins que es completa o es buida, i el missatge diu què hi falta. La identitat de la classificació anterior ha de coincidir exactament amb la de la unitat avaluada —hi ha un botó per copiar-la—: si no, el motor la tracta com a no comparable. Quan es carrega una entrada M06 o un registre que ja porta aquests objectes, es mostren en els mateixos camps; si porten camps que el contracte no defineix, es conserven i s’avisa fins que la persona revisora demana treure’ls.

### 7.4. Formulari HTML

Es pot obrir `formulari/index.html` directament en un navegador. El formulari:

1. recull les declaracions del sol·licitant;
2. permet conservar un esborrany local;
3. permet descarregar o importar un JSON de preparació;
4. no calcula qualificacions ni risc;
5. no substitueix les evidències verificades;
6. no envia dades a un servei extern.

Això val per al formulari obert des del repositori. A l’aplicació construïda i servida per `portal/serveix.py` (secció 9.1), el botó «Continua al revisor →» desa les respostes a la carpeta `formulari` de l’expedient, al servidor de la mateixa aplicació; no les envia a cap altre servei.

No s’hi han d’introduir dades identificatives de pacients. En un desplegament real caldran autenticació, permisos, xifrat, retenció i registre d’accés.

Una pregunta sense resposta no s’exporta: el formulari no assigna cap valor per defecte. Importar un expedient substitueix el que hi havia, i el formulari avisa de les respostes que no corresponen a cap pregunta o opció. Les respostes de preguntes condicionals que queden ocultes es conserven a l’esborrany però no s’exporten.

El [revisor](revisor/index.html) i el [pipeline](pipeline/index.html) són també fitxers HTML locals, i [index.html](index.html) és la pàgina d’entrada que els enllaça (vegeu [portal/README.md](portal/README.md)).

### 7.4.1. Revisió de les regles

La [revisió de les regles](regles/README.md) (`regles/index.html`) és el quart pas de la pàgina d’entrada. Explica cada regla de les taules de decisió (M05–M13, les clàusules de M16 i M19) a una persona jurista, sense termes tècnics: què diu, d’on surten les dades que fa servir des que s’introdueixen, què ha de revisar la persona revisora, què en fa el motor i què passa després, amb les fonts i la redacció literal de la taula.

Les regles de M19 hi tenen la fitxa de la pàgina de revisió de M19 de la branca de l’equip (`revisor/regles.html`, commit `d424dba`): l’objectiu, «Com s’aplica» (les dades d’entrada amb el seu camp, què contrasta, què activa i la branca de risc), el «Límit explícit», la branca i la naturalesa. El recorregut comú a totes es llegeix una vegada, a la capçalera de M19, amb les fonts i els límits de la revisió. Les deu condicions de la taula de M19 (articles 4, 26, 27 i 49 del Reglament d’IA i la condició interna de l’inventari) tenen una secció pròpia, «Condicions prospectives a contrastar», amb la classificació que les activa, quan s’incorporen al dictamen i la font.

Qui revisa hi escriu el seu nom i, a cada regla i a cada condició de M19, l’aprova amb un tic o hi deixa un comentari. També hi pot proposar regles noves: text lliure, variables d’entrada (de zero o a partir d’una pregunta del formulari) i un marc lògic dibuixat en blocs, amb grups de condicions «totes» o «alguna» fins a tres nivells. Cada acció es desa com un fitxer md (`regles/canvi-0001.md`…) amb qui, quan i què, al servidor de l’aplicació (ADR-011); l’historial els conserva tots, i recuperar un punt anterior és un canvi més. La correcció es descarrega en md o pdf, d’ara o d’un punt anterior, i el md es torna a carregar.

Aprovar una regla en aquesta pàgina és la revisió jurídica de la seva redacció, i una regla nova és una proposta: cap de les dues no canvia el motor ni les taules (secció 10, pas 4). Com l’expedient, la correcció es perd a cada desplegament de l’entorn de validació.

### 7.5. Executar la suite

```sh
python3 -m unittest discover -s tests -v
```

La suite cobreix els 20 mòduls (M00–M19), els exemples publicats, les pàgines de l’aplicació (el formulari, el revisor, l’expedient, el pipeline i la revisió de les regles, executades amb `node`), el servidor i la construcció del portal. Abans d’acceptar una modificació s’han d’executar totes les proves, no només les del mòdul modificat.

## 8. Punts de control obligatoris

Els controls no són una llista decorativa; són portes del procés.

### Control 1 — Identitat i abast

Comprovar solució, versió, funció, finalitat, context, fase, actors i data. Si l’abast és ambigu, M01 o M02 ha de deixar l’expedient pendent.

### Control 2 — Evidència dels fets

No n’hi ha prou amb un camp booleà. Cal saber qui declara, quin document ho sustenta, quin localitzador s’ha revisat i amb quina data.

### Control 3 — Integritat del paquet

Els locks han de coincidir amb els documents, taules i contractes. Una discrepància és un error de paquet i s’ha d’aturar el càlcul.

### Control 4 — Cobertura de regles

Cada regla ha de tenir font, localitzador, estat d’aprovació, cas de prova i comportament davant informació desconeguda o contradictòria.

### Control 5 — Derivació experta

Els casos de frontera, especials, contradictoris o fora de cobertura han de sortir com a `revisio_experta` o `pendent_informacio`. No s’han de forçar a “no” o “baix risc”.

### Control 6 — Separació de compliment

L’aplicabilitat d’una obligació i el seu compliment són estats diferents. M14 pot dir que una obligació sembla aplicable; M15 ha de comprovar l’evidència.

### Control 7 — Decisió institucional

M16 només prepara una proposta. Només M17 pot registrar que el CEDIAL ha deliberat i adoptat una decisió, i aquesta decisió ha d’arribar de l’òrgan corresponent.

### Control 8 — Seguiment

Canvis de versió, incidents, canvi d’ús, canvi d’actor o canvi normatiu han d’obrir una tasca M18. No s’ha de modificar silenciosament un resultat anterior.

## 9. Com es podria desplegar

El desplegament actual és un únic entorn de validació amb dades fictícies a Sliplane, que construeix el servei des del repositori amb Railpack: vegeu [Desplegar-la a Sliplane](portal/README.md#desplegar-la-a-sliplane). El que segueix és la recomanació original per a una implantació institucional.

### 9.1. Fase inicial recomanada: ús local controlat

La primera implantació hauria de ser offline o en una màquina controlada:

- repositori versionat;
- Python fixat i verificat;
- còpia local de fonts i paquets;
- carpetes de sortida amb permisos restringits;
- revisió humana de cada resultat;
- cap dada identificativa de pacients en exemples o proves.

És la forma més senzilla de provar el circuit sense convertir encara l’aplicació en un servei assistencial.

L’aplicació web (`portal/`, vegeu [portal/README.md](portal/README.md)) es construeix com un lloc estàtic amb la pàgina d’entrada, el formulari, el revisor, l’expedient i un expedient d’exemple. El càlcul es fa al navegador de qui la visita, també el motor, amb el mateix codi i el mateix resultat que la línia d’ordres ([motor/README.md](motor/README.md)). El seu servidor, `portal/serveix.py`, serveix aquestes pàgines i desa l’expedient en carpetes del servidor, una per a cada part del circuit ([portal/README.md](portal/README.md#les-carpetes-de-lexpedient)); no executa el motor ni consulta cap altre servei. El circuit sencer es fa sense baixar fitxers ni fer servir la línia d’ordres: el formulari desa les respostes a l’expedient, el revisor les hi recull i avalua M04, M05 i M06, i la pàgina de l’expedient encadena la resta de mòduls. Servida per un altre servidor de fitxers, com GitHub Pages, no hi ha carpetes i l’expedient es queda a la pestanya del navegador. Un lloc de GitHub Pages és públic encara que el repositori sigui privat, i publicar l’aplicació comporta publicar el codi del motor i les fonts; `python portal/construeix.py --sense-motor` construeix un lloc sense el motor.

### 9.2. Servei intern

Quan el procediment estigui aprovat, es pot encapsular el motor en un servei intern. La separació recomanada és:

1. **Interfície de captura:** formulari autenticat i validació de camps.
2. **Repositori d’expedients:** entrada immutable, documents, revisions i permisos.
3. **Worker determinista:** executa un paquet de motor concret en una versió concreta.
4. **Repositori de resultats:** JSON, informe, traça i empremtes.
5. **Cua de revisió:** tasques M15, M17 i M18.
6. **Panell de governança:** fonts, versions, ADR, aprovacions i canvis pendents.

El servei no hauria de descarregar normativa durant una petició. La normativa es prepara en un procés separat de curació, revisió i publicació de paquets.

### 9.3. Contenidor o paquet instal·lable

Un desplegament reproduïble pot empaquetar:

- versió de Python;
- codi del motor;
- `disseny/` necessari;
- `referencies/` utilitzades pel paquet;
- locks;
- casos de prova;
- identificador de compilació.

La imatge o paquet ha de ser immutable. Un canvi de fonts no s’ha d’aplicar sobre una imatge ja utilitzada per avaluacions anteriors. Cada expedient ha de conservar l’identificador del paquet que el va processar.

### 9.4. CI/CD i promoció entre entorns

Una pipeline institucional hauria de fer, com a mínim:

1. validar JSON i locks;
2. executar proves unitàries i casos de regressió;
3. comprovar que no hi ha dependència de xarxa;
4. comparar resultats amb la versió anterior;
5. generar un informe de canvis;
6. requerir revisió de la persona responsable;
7. requerir aprovació jurídica o institucional quan el canvi afecta una regla;
8. publicar el paquet com a `proposat`, `aprovat`, `retirat` o `substituït`.

No s’ha de promocionar automàticament una nova versió perquè una web hagi canviat.

## 10. Què fer quan entra una nova llei, modificació o guia

Una nova font no és una actualització de dades ordinària. És un canvi de governança que pot modificar resultats antics i nous. El procediment recomanat és el següent.

### Pas 1 — Registrar la font

Afegir-la a `referencies/cataleg-fonts.json`, crear o actualitzar la fitxa de `referencies/fitxes/`, conservar la còpia local si és possible i registrar:

- identificador;
- títol oficial;
- autoritat emissora;
- URL o procedència;
- versió i data;
- data d’entrada en vigor;
- modificacions o disposicions transitòries;
- empremta SHA-256;
- estat de verificació.

Una guia interpretativa s’ha de distingir del text legal. Una eina aportada s’ha de distingir d’una font normativa. Un criteri intern s’ha de distingir dels dos anteriors.

### Pas 2 — Fer una nota de verificació

Crear una nota a `referencies/04_notes/` amb l’abast exacte llegit. Per a l’AI Act Service Desk — Guideline Explorer, cal registrar l’apartat de la guia, la versió, si és esborrany o final, la data de consulta i la relació amb el text legal.

No s’ha d’extreure una regla d’un títol, un resum o una pàgina web no conservada.

### Pas 3 — Fer una anàlisi d’impacte

Identificar:

- mòduls afectats;
- regles que poden canviar;
- formularis que necessiten preguntes noves;
- obligacions i rols afectats;
- dates i casos de transició;
- expedients antics que poden requerir reavaluació;
- ADR que queden superats.

M18 serveix per obrir aquestes tasques, però no fa el canvi sol.

### Pas 4 — Actualitzar la taula de decisió

Modificar `disseny/MXX-*/taules-decisio.json` i, si existeix, la versió llegible `.md`. Cada regla nova o modificada ha de tenir identificador estable o un nou identificador, font, localitzador, condicions, efectes per a cada estat i casos de prova.

No s’ha d’amagar un canvi substantiu canviant només el text de la regla conservant el mateix identificador sense nota d’historial.

La correcció que els juristes descarreguen de la revisió de les regles (secció 7.4.1), en md o pdf, és una entrada d’aquesta anàlisi: diu quines regles han aprovat, què hi han comentat i quines regles noves proposen, amb el seu marc lògic. No és una taula aprovada: cada canvi que se’n derivi segueix aquests passos.

### Pas 5 — Actualitzar el formulari i el contracte

Si el nou criteri necessita informació que abans no es demanava, afegir una pregunta al formulari i un camp al contracte d’entrada. Els camps nous han de tenir una política de compatibilitat: entrada antiga rebutjada, migració explícita o valor `desconegut` amb bloqueig.

### Pas 6 — Actualitzar el codi

El codi ha d’executar la regla explícita. No s’ha d’afegir una excepció amagada en una condició sense actualitzar la taula, l’ADR i els casos. Si la regla no pot ser expressada de forma estable, el mòdul ha de retornar `revisio_experta` o `fora_cobertura`.

### Pas 7 — Afegir casos de prova

Com a mínim:

- cas que activa la regla;
- cas que no l’activa;
- informació desconeguda;
- evidència contradictòria;
- límit temporal abans/després de l’entrada en vigor;
- interacció amb una regla anterior;
- cas fora de cobertura.

### Pas 8 — Crear una nova versió i lock

Incrementar la versió del mòdul segons l’impacte. Com a regla pràctica:

- canvi editorial sense efecte: revisió de document, sense canviar la lògica;
- nova cobertura o camp compatible: increment menor;
- canvi de semàntica, resultat o contracte: increment major o revisió institucional explícita.

Regenerar `motor_cedial/paquet-mXX.lock.json`. No s’ha de modificar el lock a mà per silenciar un error: l’empremta és el resultat de la revisió, no la revisió.

### Pas 9 — Comparar resultats

Executar tots els casos antics i nous. Si canvia un resultat, crear una taula de diferències amb:

- entrada;
- versió anterior;
- versió nova;
- regla que explica el canvi;
- si afecta expedients ja emesos;
- acció de seguiment.

### Pas 10 — Aprovar i publicar

La persona responsable tècnica pot proposar el paquet. La persona responsable jurídica o institucional ha d’aprovar les regles que ho requereixin. Només després es pot marcar el paquet com a aprovat i desplegar-lo.

## 11. Com modificar un ADR incorrecte

Els ADR són registres de decisions, no fitxers de configuració llegits automàticament pel motor. El motor executa codi i taules de decisió; l’ADR explica per què existeixen. Per tant, modificar un ADR només té efecte determinista si també es tradueix a la taula, al codi, als casos i al paquet versionat.

### 11.1. Error editorial sense canvi de criteri

Si hi ha una errada de nom, enllaç o redacció que no canvia el criteri:

1. corregir el fitxer;
2. afegir una nota de correcció i data;
3. comprovar si l’ADR està inclòs en algun lock;
4. si ho està, regenerar el lock i executar les proves;
5. mantenir la mateixa versió lògica si no canvia el comportament.

### 11.2. Error substantiu o decisió superada

Si l’ADR diu una cosa incorrecta, incompleta o ja no vigent:

1. no esborrar l’ADR original;
2. marcar-lo com a `superseded` o `corregit` amb data i motiu;
3. crear un nou ADR amb un identificador nou, per exemple `P-M12-002`;
4. descriure l’ADR substituït i la font que justifica el canvi;
5. fer l’anàlisi d’impacte sobre regles, mòduls i expedients;
6. actualitzar taula de decisió, formulari, contracte, codi i casos;
7. incrementar la versió del mòdul o del paquet;
8. regenerar el lock;
9. executar proves completes i revisar diferències;
10. obtenir l’aprovació corresponent abans de publicar.

### 11.3. Què passa si només es modifica l’ADR

Si només es modifica l’ADR, el motor continuarà executant el codi i la taula anteriors. Aquesta discrepància és perillosa perquè la documentació i el càlcul es contradirien. El control de canvi ha d’exigir que l’ADR, la taula, el codi, les proves i el lock quedin alineats.

### 11.4. Com ho detecta el sistema

Els locks actuals fixen els fitxers que el mòdul considera part del paquet. Quan un fitxer inclòs canvia, `load_package()` rebutja el paquet amb un error d’integritat. L’error no s’ha de reparar substituint simplement la SHA-256: s’ha de fer la revisió, actualitzar la versió i aprovar el paquet nou.

## 12. Diferència entre skill, ADR i codi

La skill d’avaluació CEDIAL és una guia de treball per a l’agent o per a la persona revisora: recorda separar rols, risc, fonts, evidències i derivacions. No és una font normativa i no ha de ser necessària perquè un desplegament Python calculi un resultat.

Els ADR documenten decisions de disseny i governança. Les taules de decisió contenen el criteri executable. El codi valida i aplica aquest criteri. Aquesta separació permet auditar la decisió sense convertir instruccions narratives en lògica oculta.

## 13. Seguretat, privacitat i traçabilitat

Abans d’un desplegament institucional cal afegir:

- autenticació i autorització per rol;
- separació entre sol·licitant, revisor, responsable jurídic i òrgan decisor;
- xifrat en trànsit i en repòs;
- registre d’accés i d’exportacions;
- política de retenció i esborrat;
- control de versions dels documents adjunts;
- còpies de seguretat i prova de restauració;
- minimització de dades de pacients;
- tractament específic de dades especialment protegides;
- revisió de ciberseguretat i gestió d’incidents.

El JSON de resultat conté empremtes i decisions, però una empremta no és una signatura electrònica ni autentica per si sola qui ha aprovat una decisió. La firma interna de M19 tampoc: no és una firma electrònica qualificada.

## 14. Rols operatius recomanats

| Rol | Responsabilitat |
|---|---|
| Sol·licitant | Descriure la solució i aportar documents. |
| Revisor de fets | Contrastar evidències i registrar l’estat de cada fet. |
| Responsable regulador | Revisar MDR, AI Act i criteris interpretatius. |
| Responsable tècnic | Mantenir codi, paquets, locks i proves. |
| Responsable de fonts | Mantenir catàleg, versions i notes de verificació. |
| Òrgan institucional | Deliberar i adoptar la decisió CEDIAL. |
| Responsable de seguiment | Controlar condicions, canvis i reavaluacions. |

Cap d’aquests rols hauria de poder canviar una regla aprovada i desplegar-la sense una segona revisió quan el canvi tingui impacte regulador.

## 15. Checklist abans de considerar una versió apta

### Fonts

- [ ] Font registrada al catàleg canònic.
- [ ] Versió, vigència i aplicabilitat temporal comprovades.
- [ ] Text legal separat de guia, eina i criteri intern.
- [ ] Nota de verificació conservada.
- [ ] Font antiga preservada per reproduir expedients anteriors.

### Regles i codi

- [ ] Cada regla té font i localitzador.
- [ ] Cada regla té cas positiu, negatiu, desconegut i contradictori.
- [ ] El contracte d’entrada és explícit.
- [ ] El codi no consulta xarxa ni model extern durant el càlcul.
- [ ] El resultat no confon “no aplicable” amb “conforme”.

### Paquet

- [ ] Lock regenerat amb les empremtes correctes.
- [ ] Versió incrementada.
- [ ] Diferències amb la versió anterior revisades.
- [ ] Suite completa passada.
- [ ] ADR nou o actualitzat.
- [ ] Aprovació jurídica/institucional registrada.

### Expedient

- [ ] Unitat, versió, finalitat i fase delimitades.
- [ ] Fets materials verificats o marcats com a pendents.
- [ ] Rols revisats i derivacions visibles.
- [ ] Evidències traçables.
- [ ] Proposta separada de decisió institucional.
- [ ] Seguiment i triggers de reavaluació definits.

## 16. Full de ruta recomanat

El següent salt de qualitat no és afegir més condicions al codi, sinó aprovar la governança que falta:

1. validar institucionalment el mapa M00–M18;
2. completar i aprovar el paquet de regles M14;
3. concretar responsables, terminis i criteris M15;
4. aprovar plantilla i política de conclusió M16;
5. definir el circuit d’acta i signatura M17;
6. definir llindars de canvi i reavaluació M18;
7. fer una prova pilot amb expedients anonimitzats;
8. comparar el resultat del motor amb decisions humanes;
9. revisar discrepàncies i actualitzar ADR i casos;
10. només després estudiar una interfície institucional i un desplegament com a servei.

La propietat més important del projecte és que una nova norma, una nova guia o un ADR corregit no canvien silenciosament el comportament. El canvi ha de ser visible, versionat, provat, revisat i aprovat abans d’entrar en un paquet executable.
