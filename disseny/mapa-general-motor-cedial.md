# Mapa general del motor CEDIAL

**MAPA-CEDIAL-001 · Versió 0.1.0 · 17/09/2026 · Proposta de disseny pendent de validació.**

## Síntesi

- El motor separa qualificació de producte sanitari, classificació, identificació d’IA, àmbit, risc, rols, obligacions i compliment.
- Admet classificacions noves i classificacions prèvies documentades; la reutilització es decideix per dimensió, versió i finalitat.
- El càlcul rep dades validades i paquets de regles fixats. La IA pot proposar dades, però no estableix els fets ni la conclusió del motor.
- Les mancances generen resultats parcials i preguntes concretes. Un cas no cobert genera revisió experta, mai una categoria favorable per defecte.
- El resultat és una proposta traçable per a una fase concreta; la decisió institucional i el seguiment queden registrats separadament.

Aquest document defineix l’arquitectura funcional, no aprova regles jurídiques, terminis ni classificacions. Les referències són punts de partida del [catàleg documental](../referencies/README.md) pendents de verificació. No s’han validat fonts noves amb aquest lliurable. El [manifest estructurat](mapa-motor.json) descriu els mateixos mòduls; encara no és un programa d’avaluació.

## 1. Vista general

```mermaid
flowchart TD
    M00["M00 · Fixar dades, data i versions"] --> M01["M01 · Admissió i abast"]
    M01 --> M02["M02 · Fets, evidències i contradiccions"]
    M02 --> M03["M03 · Classificació nova o prèvia"]
    M02 --> M04["M04 · Actors i rols per règim"]
    M03 --> M05["M05 · Producte sanitari? MDR / IVDR?"]
    M05 --> M06["M06 · Classe del producte"]
    M06 --> M07["M07 · Via reguladora, in house i tercers"]
    M04 --> M07
    M03 --> M08["M08 · Sistema IA i models"]
    M08 --> M09["M09 · Àmbit i exclusions IA"]
    M04 --> M09
    M09 --> M10["M10 · Cribratge de prohibicions"]
    M10 --> M11["M11 · Alt risc per producte"]
    M07 --> M11
    M10 --> M12["M12 · Alt risc per cas d’ús"]
    M10 --> M13["M13 · Transparència, GPAI i altres"]
    M07 --> M14["M14 · Obligacions per rol, fase i data"]
    M04 --> M14
    M11 --> M14
    M12 --> M14
    M13 --> M14
    M14 --> M15["M15 · Evidències, condicions i derivacions"]
    M15 --> M16["M16 · Proposta de dictamen"]
    M10 -. "Bloqueig davant indici no resolt" .-> M16
    M16 --> M17["M17 · Validació CEDIAL"]
    M17 --> M18["M18 · Seguiment"]
    M18 -. "Nou expedient d’avaluació vinculat" .-> M00
```

Les fletxes representen dependències d’informació, no respostes afirmatives. Un mòdul pot retornar «no aplicable» i permetre continuar. Les branques MDR/IVDR i IA són independents fins als punts explícits d’interacció. El manifest enumera les dependències completes; el diagrama agrupa el recorregut per facilitar-ne la lectura.

## 2. Unitat d’avaluació

La unitat és **solució + versió + mòdul/funció + finalitat prevista + context d’ús + fase sol·licitada + actors + data**. Un producte amb funcions diferents pot necessitar diverses unitats, amb un resum conjunt. No s’aplica automàticament una etiqueta a tot el projecte a partir d’una sola funció.

El formulari identifica qui declara els fets, qui els revisa i quins documents els sustenten. Els documents no han de contenir dades identificatives de pacients per descriure el cas d’ús. El sistema registrarà permisos d’accés i revisions de l’expedient.

## 3. Mòduls, entrades i sortides

Els identificadors M00–M18 són estables. Els identificadors de fonts remeten a fitxes locals, no certifiquen l’aprovació d’un criteri.


### M00 · Fixar la versió de l’avaluació

- Depèn de: inici.
- Entrades: data_avaluacio, versions_motor_regles_politica, expedient_snapshot.
- Sortides: context_reproduible.

- Base: procediment intern proposat, pendent de validació CEDIAL.

### M01 · Admetre i delimitar l’expedient

- Depèn de: M00.
- Entrades: peticio, fase, responsables, conflictes_interes.
- Sortides: abast_cedial, objecte_avaluacio, derivacions_inicials.

- Base: procediment intern proposat, pendent de validació CEDIAL.

### M02 · Estructurar i validar fets

- Depèn de: M01.
- Entrades: formulari, documents, moduls_solucio.
- Sortides: fets_validats, mancances, contradiccions.

- Base: procediment intern proposat, pendent de validació CEDIAL.

### M03 · Revisar classificacions prèvies

- Depèn de: M02.
- Entrades: classificacions_aportades, versions, finalitats, evidencies.
- Sortides: classificacions_reutilitzables, dimensions_a_recalcular.

- Base: procediment intern proposat, pendent de validació CEDIAL.

### M04 · Identificar actors i rols

- Depèn de: M02.
- Entrades: actors, activitats, contractes, modificacions, posada_servei.
- Sortides: rols_per_actor_i_regim, rols_pendents.

- Fonts a verificar: [REF-DOC-001](../referencies/fitxes/REF-DOC-001.md), [REF-DOC-002](../referencies/fitxes/REF-DOC-002.md), [REF-DOC-007](../referencies/fitxes/REF-DOC-007.md).

### M05 · Qualificar producte sanitari i delimitar MDR/IVDR

- Depèn de: M02, M03.
- Entrades: finalitat_prevista, funcions, entrades_sortides, relacio_dispositius.
- Sortides: qualificacio_per_modul, regim_producte, limits_qualificacio.

- Fonts a verificar: [REF-DOC-001](../referencies/fitxes/REF-DOC-001.md), [REF-DOC-002](../referencies/fitxes/REF-DOC-002.md), [REF-DOC-003](../referencies/fitxes/REF-DOC-003.md), [REF-DOC-016](../referencies/fitxes/REF-DOC-016.md).

### M06 · Classificar sota MDR o IVDR

- Depèn de: M05.
- Entrades: qualificacio, impacte_decisions, monitoratge, finalitat_ivd.
- Sortides: classe_producte, regles_classificacio_aplicades.

- Fonts a verificar: [REF-DOC-004](../referencies/fitxes/REF-DOC-004.md), [REF-DOC-005](../referencies/fitxes/REF-DOC-005.md).

### M07 · Determinar via reguladora del producte

- Depèn de: M04, M05, M06.
- Entrades: fabricacio_us_intern, recerca, comercialitzacio, evidencies_excepcions.
- Sortides: via_producte, avaluacio_tercers_requerida, condicions_via.

- Fonts a verificar: [REF-DOC-001](../referencies/fitxes/REF-DOC-001.md), [REF-DOC-002](../referencies/fitxes/REF-DOC-002.md), [REF-DOC-017](../referencies/fitxes/REF-DOC-017.md).

### M08 · Identificar sistema d’IA i models

- Depèn de: M02, M03.
- Entrades: funcionament, inferencia, autonomia, models_integrats.
- Sortides: es_sistema_ia, models_identificats.

- Fonts a verificar: [REF-DOC-007](../referencies/fitxes/REF-DOC-007.md), [REF-DOC-008](../referencies/fitxes/REF-DOC-008.md).

### M09 · Determinar àmbit AI Act

- Depèn de: M04, M08.
- Entrades: territori, actors, fase, recerca, us_real.
- Sortides: ambit_ia, exclusions_justificades, abast_exclusio.

- Fonts a verificar: [REF-DOC-007](../referencies/fitxes/REF-DOC-007.md).

### M10 · Cribrar pràctiques prohibides

- Depèn de: M09.
- Entrades: funcions, context_us, persones_afectades, excepcions.
- Sortides: estat_cribratge, bloqueig_resolutiu, revisio_experta.

- Fonts a verificar: [REF-DOC-007](../referencies/fitxes/REF-DOC-007.md).

### M11 · Examinar via d’alt risc vinculada a producte

- Depèn de: M07, M09, M10.
- Entrades: producte_o_component_seguretat, avaluacio_tercers_requerida.
- Sortides: alt_risc_via_producte, fonament_via_producte.

- Fonts a verificar: [REF-DOC-006](../referencies/fitxes/REF-DOC-006.md), [REF-DOC-007](../referencies/fitxes/REF-DOC-007.md).

### M12 · Examinar via d’alt risc per cas d’ús

- Depèn de: M09, M10.
- Entrades: cas_us, influencia_decisio, perfilat, evidencies_excepcio.
- Sortides: alt_risc_via_us, fonament_via_us.

- Fonts a verificar: [REF-DOC-007](../referencies/fitxes/REF-DOC-007.md), [REF-WEB-001](../referencies/fitxes/REF-WEB-001.md).

### M13 · Identificar transparència, GPAI i altres requisits IA

- Depèn de: M04, M08, M09, M10.
- Entrades: interaccio_persones, contingut_generat, models_gpai, rols.
- Sortides: disparadors_transparencia, perfil_models, altres_disparadors_ia.

- Fonts a verificar: [REF-DOC-007](../referencies/fitxes/REF-DOC-007.md), [REF-DOC-009](../referencies/fitxes/REF-DOC-009.md), [REF-DOC-010](../referencies/fitxes/REF-DOC-010.md), [REF-DOC-020](../referencies/fitxes/REF-DOC-020.md).

### M14 · Compondre obligacions i aplicabilitat temporal

- Depèn de: M04, M07, M10, M11, M12, M13.
- Entrades: resultats_parcials, data_avaluacio, fase, dates_rellevants, politica_cedial.
- Sortides: matriu_obligacions, obligacions_pendents_aplicabilitat.

- Fonts a verificar: [REF-DOC-001](../referencies/fitxes/REF-DOC-001.md), [REF-DOC-002](../referencies/fitxes/REF-DOC-002.md), [REF-DOC-006](../referencies/fitxes/REF-DOC-006.md), [REF-DOC-007](../referencies/fitxes/REF-DOC-007.md), [REF-DOC-011](../referencies/fitxes/REF-DOC-011.md), [REF-DOC-012](../referencies/fitxes/REF-DOC-012.md), [REF-DOC-013](../referencies/fitxes/REF-DOC-013.md), [REF-DOC-014](../referencies/fitxes/REF-DOC-014.md), [REF-DOC-015](../referencies/fitxes/REF-DOC-015.md).

### M15 · Verificar evidències i coordinar revisions

- Depèn de: M14.
- Entrades: documents, criteris_acceptacio, revisions_expertes, informes_altres_organs.
- Sortides: estat_compliment, mancances_materials, condicions, derivacions.

- Base: procediment intern proposat, pendent de validació CEDIAL.

### M16 · Generar proposta de dictamen

- Depèn de: M15, M10.
- Entrades: resultats, bloquejos, politica_conclusio, plantilla_versionada.
- Sortides: proposta, fase_avaluada, abast, justificacio, seguiment.

- Base: procediment intern proposat, pendent de validació CEDIAL.

### M17 · Validació institucional

- Depèn de: M16.
- Entrades: proposta, deliberacio, abstencions, validacio_institucional.
- Sortides: decisio_cedial, registre_validacio.

- Base: procediment intern proposat, pendent de validació CEDIAL.

### M18 · Seguiment i reavaluació

- Depèn de: M17.
- Entrades: condicions, incidents, canvis, nova_normativa.
- Sortides: tasques_seguiment, necessitat_nova_avaluacio.

- Base: procediment intern proposat, pendent de validació CEDIAL.


## 4. Decisions que s’han de conservar separades

| Dimensió | Sortida proposada | Precaució de disseny |
|---|---|---|
| Qualificació producte | Producte sanitari / accessori / altra via regulada / fora d’àmbit / pendent | Incloure derivació per casos especials, combinacions i funcions no cobertes |
| Règim producte | MDR / IVDR / cap dels dos / pendent | Justificació per funció; no inferir només del tipus de dades |
| Classe | I, IIa, IIb, III o A, B, C, D; no aplicable; pendent | Classe sempre associada al règim i les regles emprades |
| Via producte | Comercialització, recerca/investigació, in house o altra via a verificar | «Intern» o «pilot» són dades declarades, no excepcions acreditades |
| Sistema IA | Sí / no / pendent | Els models integrats tenen fitxa pròpia |
| Àmbit IA | Aplicable / exclusió justificada / pendent | Registrar l’abast exacte de qualsevol exclusió |
| Prohibicions | Sense indici identificat / indici / confirmació experta / pendent / no aplicable | «Sense indici» no equival a conformitat global |
| Alt risc IA | Resultat de via producte i de via cas d’ús per separat | Una via negativa no resol l’altra; una via positiva pot establir alt risc sense tancar l’altra |
| Transparència i altres requisits IA | Conjunt de disparadors, cadascun aplicable/no aplicable/pendent | No tractar-los com una categoria incompatible amb alt risc |
| GPAI | Models, proveïdors i règim per model, amb estat de validació | Evitar confondre model, sistema final i hospital integrador |
| Rol | Conjunt de rols per actor i per règim | Admetre diversos rols i revisar-los si canvia la solució |
| Compliment | Conforme / no conforme / pendent o no verificable | Separat de l’aplicabilitat d’una obligació |

No hi ha una puntuació global que substitueixi aquestes decisions. El risc clínic o ètic residual es registra separadament de la classe reguladora.

## 5. Circuit amb classificació prèvia

M03 revisa, per a cada dimensió, l’emissor, la justificació, els documents, la versió, la finalitat, el context, les modificacions i l’estat de validació. La mera declaració del sol·licitant no es tracta com una classificació validada.

| Resultat de la revisió | Com continua el motor |
|---|---|
| Coincideix i està validada | Reutilitza el resultat amb la seva traça al mòdul corresponent |
| Només cobreix una dimensió | Reutilitza aquesta dimensió; calcula les altres |
| Informació insuficient | Demana l’evidència concreta; manté el resultat declarat separat del validat |
| Versió, ús o finalitat diferents | Recalcula les dimensions afectades |
| Classificació contradictòria | Obre revisió experta i impedeix la reutilització fins a resoldre-la |

La reutilització no evita revisar àmbit, prohibicions, rols, dates o obligacions. Una classe MDR prèvia no resol per si mateixa la qualificació d’IA ni el seu risc. Una dada validada per una persona entra al motor com una nova dada traçable; no s’esborra la declaració anterior.

## 6. Tractament de dades desconegudes i casos especials

Cada fet té valor, font, localitzador documental, estat de verificació, revisor i data. Els valors lògics admeten sí/no/desconegut; «contradictori» descriu el conflicte entre evidències, no es converteix en un «no».

Cada mòdul retorna un estat: resolt, pendent d’informació, pendent de criteri expert, no aplicable o fora de cobertura. Un resultat pendent només bloqueja els descendents que necessiten aquell fet. Es poden mostrar obligacions ja establertes i obligacions condicionals, diferenciades.

Situacions amb encaminament explícit:

- **Fora del mandat CEDIAL:** registre i derivació motivada; no dictamen favorable automàtic.
- **Recerca o pilot:** documentar ús real, participants, fase i finalitat abans de decidir sobre excepcions; l’altra branca reguladora continua amb la seva pròpia anàlisi.
- **In house:** examinar condicions i via reguladora; no eliminar la qualificació de producte sanitari.
- **Indici de pràctica prohibida:** pausa de la classificació ordinària IA i revisió experta. El motor pot conservar resultats independents i preparar un requeriment; no emet favorable mentre l’indici segueixi obert.
- **Absència de producte sanitari:** continua la branca IA, inclosa la via de cas d’ús.
- **Absència de sistema IA:** continua MDR/IVDR; revisar separadament qualsevol qüestió de models o activitats d’actors encara no resolta.
- **Conflicte entre regles o cap regla que cobreixi el cas:** revisió, sense triar silenciosament la primera coincidència.
- **Canvi material:** nova avaluació vinculada que identifiqui què ha canviat; no sobreescriure dictàmens anteriors.

## 7. Motor d’obligacions i d’evidències

M14 calcula l’aplicabilitat combinant resultat regulador, rol de cada actor, via, fase, funcionalitats, territori i dates rellevants. Les dates inclouen la d’avaluació i les del producte/posada en servei quan siguin necessàries. Els calendaris vindran de regles verificades i versionades; aquest mapa no fixa terminis legals.

Cada fila de la matriu conté:

| Camp | Contingut |
|---|---|
| Identificació | ID de l’obligació i versió de regla |
| Fonament | Font, versió, article/apartat i decisió interpretativa |
| Naturalesa | Obligació legal, orientació de guia o requisit institucional |
| Activació | Fets i regles que la fan aplicable |
| Subjecte | Actor i rol obligat; separar proveïdor extern i Hospital |
| Aplicabilitat | Aplicable / no aplicable motivada / pendent |
| Exigibilitat | Actual, futura o pendent; data o fita justificades |
| Evidència | Document requerit, document aportat i localitzador |
| Valoració | Conforme / no conforme / pendent-no verificable, si és aplicable |
| Acció | Mancança, responsable, termini/fita i efecte sobre l’avanç |

Si una evidència cobreix més d’un règim, es referencia una sola vegada i s’enllaça a cada requisit: no es fusionen obligacions diferents per tenir un nom semblant. Un fitxer adjunt no acredita per si mateix qualitat o suficiencia; els criteris d’acceptació poden requerir una revisió experta registrada.

M15 activa també derivacions a CEIm, CEA, protecció de dades, jurídic, seguretat, arquitectura o compres. El motor registra el resultat o la manca de resposta; no substitueix aquestes decisions. Les polítiques de derivació i els requisits transversals han de tenir fonts pròpies abans d’implementar-los.

## 8. Proposta de conclusió i decisió institucional

La política de conclusió és un paquet separat de les regles jurídiques, pendent d’aprovació CEDIAL. No suma percentatges de compliment.

| Situació | Proposta de sortida |
|---|---|
| Informació decisiva insuficient o interpretació sense resoldre | Valoració pendent / requeriment concret |
| Incompliment material establert que impedeix la fase | No favorable, amb motivació i possibles vies de nova valoració |
| Mancances compatibles amb un avanç delimitat sota condicions verificables | Favorable amb condicions, precisant què es pot fer i què queda bloquejat |
| Evidències suficients i sense pendents materials dins l’abast | Favorable per a la fase definida |

Si hi ha diverses situacions alhora, cal una política explícita: un incompliment decisiu acreditat pot justificar no favorable encara que hi hagi dades pendents; un simple indici no es transforma en infracció confirmada. Aquesta precedència s’ha d’aprovar abans de codificar-la.

El document resultant segueix: identificació i objecte; síntesi executiva; descripció, rol i categorització; matriu de requisits; condicions i derivacions; conclusió i seguiment. Cada condició té responsable, evidència, fita i conseqüència.

M17 registra validació institucional, abstencions, data i motivació. No fabrica signatures. Si el CEDIAL discrepa del motor, es conserva tant la proposta com la decisió motivada; si canvien fets, es recalcula una nova versió. Un favorable per recerca o pilot no s’estén automàticament a implantació assistencial.

## 9. Contracte de reproduïbilitat i traça

El càlcul serà una funció de: expedient validat congelat, data explícita, paquet de regles, política CEDIAL i versió de motor. No consulta web, rellotge implícit ni models generatius durant l’avaluació. La plantilla també es versiona.

Per cada conclusió es conservaran: fets utilitzats; evidències; regles avaluades, activades i no resoltes; excepcions; versions; fonts; preguntes pendents; decisions expertes i motius. La mateixa entrada produeix el mateix resultat estructurat; els identificadors operatius i l’hora d’execució es guarden fora d’aquest resultat.

La skill assisteix la recollida i invoca el motor. Un model pot proposar extraccions documentals; només les dades confirmades alimenten decisions finals. Les actualitzacions de fonts originen propostes de canvi de regles amb revisió i proves. No modifiquen resultats històrics.

## 10. Decisions obertes abans d’implementar

| ID proposat | Decisió que cal fixar | Mòduls afectats |
|---|---|---|
| DR-001 | Evidència mínima i responsable de validació de fets | M02–M03 |
| DR-002 | Criteris de reutilització d’una classificació prèvia | M03 |
| DR-003 | Delimitació de funcions/mòduls i gestió de finalitats múltiples | M02, M05–M08 |
| DR-004 | Criteris normatius exactes, excepcions i cobertura de qualificació MDR/IVDR | M05 |
| DR-005 | Validació dels rols i del règim in house | M04, M07 |
| DR-006 | Gestió d’indicis de prohibició i autoritat per resoldre’ls | M10, M16 |
| DR-007 | Condicions materials, precedència i límits de favorable condicionat | M15–M17 |
| DR-008 | Governança de versions, regles i reavaluació | M00, M18 |

Aquests IDs són una agenda de decisions pendents; no decisions aprovades ni identificadors oficials d’expedient.

## 11. Escenaris per validar el mapa

Són casos d’acceptació del flux, sense assignació jurídica anticipada.

| Escenari | Comportament esperat |
|---|---|
| Software sense IA amb possible finalitat mèdica | La branca de producte es completa independentment de la d’IA |
| IA sense finalitat mèdica | S’examina àmbit IA i cas d’ús; no es descarta alt risc per no ser producte sanitari |
| Producte amb IA i classificació documentada prèvia | Reutilització només de dimensions validades; examen de vies i obligacions restants |
| Classe prèvia per una altra versió/finalitat | Revisió o recàlcul, amb discrepància visible |
| Desenvolupament intern qualificable com producte | S’examinen classe, via i condicions in house separadament |
| Etiqueta «recerca» amb ús real no aclarit | Pregunta específica i resultat pendent sobre l’exclusió |
| LLM integrat en una solució | Separació entre model, sistema final, actors i obligacions |
| Alt risc i transparència simultanis | Conservació de tots dos resultats; requisits acumulables |
| Informació clínica decisiva absent | Bloqueig de la conclusió dependent; continuïtat de resultats independents |
| Documents contradictoris | Conflicte visible i resolució humana amb traça |
| Indici de prohibició | Pausa IA ordinària i absència de proposta favorable fins a resolució |
| Canvi normatiu o de versió del producte | Nova avaluació vinculada, preservant la històrica |
| Dues execucions amb entrades i versions idèntiques | Resultat estructurat idèntic |

## 12. Següent peça a construir

Actualització 17/09/2026: M05 (qualificació), M06 (classe), M07 (via reguladora) i M08 (sistema d’IA) disposen de prototips executables, pendents d’aprovació. M07 inclou via ordinària i condicions in house; M04 encara necessita revisió manual documentada i les vies especials requereixen revisió experta.

Les peces M05–M13 disposen de prototips executables no aprovats. M14–M18 tenen contractes de governança, però resten pendents les fonts d’obligacions, la política de rols, criteris d’acceptació, plantilla de proposta i circuit institucional. M14 haurà de compondre la matriu completa d’obligacions dins d’un paquet aprovat; M07 només cobreix condicions de via.
