# Entrada M19 — 1.0.13

M19 avalua exclusivament software **comercial amb IA** a partir del JSON revisat que exporta el revisor. La presència d’IA és una precondició de la via: M19 no rep ni torna a executar una entrada M08. L’hospital actua sempre com a **responsable del desplegament**.

Aquest contracte és una especificació executable pendent d’aprovació institucional. El motor és determinista, no autentica documents ni consulta EUDAMED, NANDO o la base de dades d’IA durant l’execució. Opera només sobre fets revisats, identificats i versionats al JSON d’entrada.

## Abast i tipus de petició

`identitat.tipus_software` ha de correspondre a la via comercial `software_comercialitzat_codi_obert` o a un dels àlies històrics admesos. `identitat.tipus_peticio_comercial` admet:

- `consulta_inicial`;
- `avaluacio_solucio_comercial_previa_compra_contractacio`;
- `avaluacio_solucio_comercial_previa_prova_pilot`;
- `avaluacio_solucio_comercial_previa_desplegament`;
- `avaluacio_solucio_comercial_per_recerca`.

`avaluacio_solucio_codi_obert_open_source` retorna `fuera_de_ambito`. Un tipus diferent o desconegut retorna `revision_manual`.

## Capçalera exigible

Tota entrada necessita `identitat.expedient`, `data_avaluacio`, `solucio`, `versio` i `nom_fabricant` no buits. Les absències retornen `pendiente_subsanacion`.

- Annex I: necessita també `identitat.udi_di_producte` i, a `revisio_comercial.entrades.informacio_eudamed_producte`, `basic_udi_di`, `legislacio_aplicable`, `classe_risc` i `codi_emdn` amb codi i descriptor.
- Annex III: necessita `annex_iii.identificador_producte`.
- Baix risc fora d’Annex I/III: no necessita UDI-DI ni Basic UDI-DI.

## Fets revisats comuns

Cada fet utilitzat ha de ser un objecte amb `estat: "complet"`, `revisor` no buit i `data_revisio` ISO vàlida. No s’imposa un ordre temporal entre `data_avaluacio` i `data_revisio`.

`classificacio_via_reguladora_ia` conserva tres camps diferents: `via` i `via_declarada` (`annex_i`, `annex_iii` o `baix_risc`) mantenen la branca declarada i revisada; `classificacio` registra la conclusió final. Les conclusions admeses són:

- `alt_risc_annex_i`;
- `alt_risc_annex_iii`;
- `baix_risc_annex_iii_exclos_proveidor`;
- `baix_risc_mdr_ivdr_classe_i_a`; o
- `baix_risc`.

Cada conclusió ha de ser coherent amb la branca i els fets revisats. Per a MDR I o IVDR A, el fet `validacio_avaluacio_conformitat_tercer_annex_i.avaluacio_conformitat_tercer_exigida` determina si la conclusió és alt risc Annex I (`"si"`) o baix risc de classe I/A (`"no"`). `no_es_pot_determinar`, buit, pendent o discrepància retornen `revision_manual`. Un Annex I de classe I/A sense el nou fet queda en revisió manual.

Per a les validacions de correspondència documental i registral, `si` és favorable, `no` genera `pendiente_subsanacion` i `no_es_pot_determinar`, buit, pendent o un fet no revisat generen `revision_manual`. A `validacio_adequacio_us_hospitalari.context_i_finalitat_alineats`, `no` indica una discrepància entre l'ús proposat per l'hospital i la finalitat o les condicions d'ús del proveïdor: genera `revision_manual`, no una subsanació documental. La revisió manual preval sobre la subsanació quan coexisteixen.

## Annex I

La via exigeix `identitat.annex_i_ai_act: true`, declaració UE, instruccions d’ús, adequació d’ús hospitalari i informació EUDAMED favorables. El certificat de l’organisme notificat és obligatori per a MDR IIa/IIb/III i IVDR B/C/D; també és exigible per a MDR I o IVDR A quan el fet revisat confirma que el producte requereix una avaluació de conformitat amb intervenció de tercer. Si s’aporta en qualsevol altre cas, s’ha de revisar favorablement.

Per a MDR I o IVDR A s’exigeixen dos fets: `validacio_classificacio_sense_organisme_notificat.classificacio_correcta: "si"` i `validacio_avaluacio_conformitat_tercer_annex_i.avaluacio_conformitat_tercer_exigida`. Si aquest darrer fet és `"si"`, la classe I/A registra `classificacio: "alt_risc_annex_i"`; si és `"no"`, registra `classificacio: "baix_risc_mdr_ivdr_classe_i_a"`. En tots dos casos `via` i `via_declarada` es mantenen com `annex_i`. Un `"no"` no es dedueix només de l’absència d’un certificat: el revisor ha de contrastar el procediment de conformitat aplicable al producte.

## Annex III i baix risc

Annex III exigeix declaració UE, instruccions, adequació d’ús i comprovació favorable que el registre d’IA d’alt risc correspon al sistema. Quan `identitat.annex_i_ai_act` és `false`, el revisor ha de justificar també que el programari queda fora de l’àmbit del MDR i de l’IVDR a `validacio_exclusio_mdr_ivdr.exclusio_justificada`. El certificat és opcional, però, si s’aporta, la validació ha de ser favorable. Aquesta via registra `classificacio: "alt_risc_annex_iii"` i té tractament d’`alt_risc` sense aplicar l’excepció de l’article 6(3) en aquesta versió.

Per al baix risc fora d’Annex I no s’exigeixen declaració UE ni instruccions. S’exigeix una resposta favorable a `validacio_exclusio_mdr_ivdr.exclusio_justificada` i un fet revisat `validacio_exclusio_annex_iii` amb una d’aquestes combinacions:

- `encaixa_formalment_annex_iii: "no"`; o
- `encaixa_formalment_annex_iii: "si"` i `proveidor_comercialitza_alt_risc: "no"`.

La primera combinació registra `classificacio: "baix_risc"`. La segona registra `classificacio: "baix_risc_annex_iii_exclos_proveidor"`. En totes dues, `via` i `via_declarada` es mantenen com `baix_risc`.

La justificació de l’exclusió del MDR i de l’IVDR es contrasta amb la finalitat prevista pel fabricant i la documentació del programari.

En el segon cas, `dades_declarades` pot conservar l’identificador del producte, l’enllaç del registre i els agents econòmics com a traça del contrast. El motor no consulta ni autentica cap registre extern. Un `"si"` a `proveidor_comercialitza_alt_risc` deixa l’expedient en `pendiente_subsanacion`; un valor buit, `no_es_pot_determinar` o un fet sense revisió vàlida deixa l’expedient en `revision_manual`. El camp positiu s’alinea directament amb la pregunta del revisor. No s’admeten camps ni esquemes històrics.

## Actors de la Llei d’IA per a software d’alt risc

Quan la classificació final és `alt_risc_annex_i` o `alt_risc_annex_iii`, `revisio_comercial.actors_ia` és obligatori i ha de tenir `versio: "2.2"`. Ha de contenir exactament un actor amb `rol_declarat: "proveidor"` i un amb `rol_declarat: "desplegador"`; pot incorporar també `representant_autoritzat`, `importador`, `distribuidor` i `fabricant`. Per a cada actor són obligatoris i no buits `nom`, `identificador_agent_economic`, `enllac` i `rol_declarat`; `enllac` ha de ser una URL web absoluta (`http` o `https`). Els agents importats no reben un nom inferit: el revisor l’ha de completar a partir del registre oficial. El motor en valida el format, però no consulta l’enllaç durant l’execució.

El desplegador ha de ser `Consorci Hospital Clínic de Barcelona`, amb l’identificador temporal `Q0802070C`. En aquest contracte intern M19 se li assigna automàticament `es_organisme_public: true`. Un actor absent, un camp buit, una URL invàlida o la falta de proveïdor o desplegador genera `pendiente_subsanacion`, també en una `consulta_inicial`. Un esquema diferent de la versió 2.2, un rol fora del catàleg, més d’un proveïdor o més d’un desplegador, o una identitat diferent del desplegador genera `revision_manual`. No s’admeten esquemes històrics.

El resultat exposa `actors_llei_ia` amb `nom`, `identificador_agent_economic`, `rol_declarat`, `enllac` i `es_organisme_public`. Per a un dictamen favorable d’alt risc, el `dictamen.md` inclou una taula amb el nom, l’identificador i el rol dels dos actors. Aquesta identificació és un criteri intern del projecte; les condicions prospectives del desplegador continuen figurant al dictamen i no es comproven contra fonts externes en temps d’execució.

## Sortides

En tots els `dictamen_favorable` i `dictamen_favorable_condicionado`, amb independència de la classificació de risc, `condicions_implementacio` inclou `M19-A04-01` i el `dictamen.md` incorpora l’obligació transversal de l’article 4: el responsable del desplegament ha d’adoptar mesures per donar suport al desenvolupament de l’alfabetització en matèria d’IA del personal i de les altres persones que operin o utilitzin sistemes d’IA en nom seu, tenint en compte els seus coneixements tècnics, experiència, educació, formació i el context d’ús, així com les persones o grups sobre els quals s’utilitza el sistema. Aquesta obligació no implica garantir un nivell específic d’alfabetització de cada persona.

Els estats canònics són:

- `dictamen_favorable`: cas favorable sense condicions prospectives;
- `dictamen_favorable_condicionado`: cas favorable amb condicions prospectives i dictamen preparat per a signatura;
- `orientacion_favorable`: consulta inicial favorable, sense dictamen;
- `pendiente_subsanacion`: manca, document o resposta desfavorable corregible;
- `revision_manual`: fet indeterminat, pendent, no revisat, via incoherent, discrepància d'ús hospitalari o tipus desconegut;
- `fuera_de_ambito`: codi obert.

M19 produeix sempre `resultat.json`. En una sortida de dictamen genera `dictamen.md`; en una consulta favorable, `orientacio.md`. Tots els textos dirigits a persones es generen en català. Les evidències detallades es conserven a `resultat.json`, però no es llisten al dictamen.

`dictamen_favorable` i `dictamen_favorable_condicionado` admeten el pas de signatura intern M19. Aquest pas rep `nom`, `carrec`, `data_firma` i `firma`, conserva el borrador i genera `dictamen-signat.md` i `signatura.json` amb les empremtes SHA-256 del borrador, del resultat i del document final. No és una signatura electrònica qualificada.
