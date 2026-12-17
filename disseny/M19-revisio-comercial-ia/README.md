# M19 — revisió de software comercial amb IA

**Estat:** paquet executable `1.0.13` pendent de revisió reguladora i aprovació institucional. El motor prepara artefactes de dictamen i orientació a partir de fets revisats; no substitueix l’aprovació ni la signatura institucional.

## Abast acordat

- M19 només tracta software **comercial amb IA**. L'entrada en aquesta via pressuposa que el producte incorpora IA; no torna a executar M08.
- La petició «Avaluació d'una solució de codi obert (open source)» queda completament exclosa de M19.
- Qualsevol tipus de petició diferent dels tipus comercials coneguts requereix revisió manual; M19 no pressuposa que sigui comercial ni que no sigui codi obert.
- L'hospital actua sempre com a **responsable del desplegament**.
- La «Consulta inicial» només genera una conclusió d'orientació, sense dictamen. Si és favorable, mostra igualment la classificació de risc i les condicions prospectives aplicables.
- En una «Consulta inicial», qualsevol resultat no favorable, pendent o indeterminat requereix revisió manual, excepte l’absència o incompletesa subsanable dels actors obligatoris de la Llei d’IA en alt risc, que queda com a `pendiente_subsanacion`; no genera dictamen.
- Les peticions prèvies a la **compra o contractació**, a una **prova pilot**, al **desplegament** o per a **recerca** poden generar, si totes les comprovacions són favorables, un dictamen llest per a signatura sense passar per M16/M17. És `dictamen_favorable` si no té condicions prospectives i `dictamen_favorable_condicionado` si en té.
- Quan es pugui emetre dictamen, M19 generarà `resultat.json` i un `dictamen.md` llest per a signatura. La conversió posterior a PDF correspondrà a la interfície, no al motor.
- El `dictamen.md` es prepara amb un bloc de signatura buit. La identitat del revisor documental es conserva a la traça del resultat, però no apareix com a bloc de signatura.
- Tots els textos de sortida adreçats a persones —dictamen, orientació, condicions i bloc de signatura— es generen en **català**. Els identificadors tècnics canònics del JSON es conserven sense traduir.

## Pas de signatura M19

M19 tindrà un pas propi de signatura, independent de M16 i M17. En el moment de firmar, s'han d'informar `nom`, `carrec`, `data_firma` i `firma` de la persona responsable. En la primera versió, `firma` serà una confirmació o un identificador intern; la integració amb certificat electrònic queda per a una fase posterior. La data de signatura completa la nota temporal d'aplicabilitat legal del `dictamen.md`.

La signatura conserva el borrador `dictamen.md` i genera `dictamen-signat.md` i `signatura.json` com a artefactes separats. Abans de firmar, ha de verificar les empremtes SHA-256 de `dictamen.md` i `resultat.json`; `signatura.json` conserva aquestes empremtes d'origen i l'empremta del document final.

El pas de signatura només està disponible per a `dictamen_favorable` o `dictamen_favorable_condicionado`; no s'habilita per a una consulta inicial, revisió manual ni expedient pendent de subsanació.

## Fet de classificació revisat

El revisor registra la branca declarada (`via` i `via_declarada`) per conservar-ne la traçabilitat i una classificació final independent (`classificacio`). Les cinc conclusions possibles són:

- `alt_risc_annex_i`;
- `alt_risc_annex_iii`;
- `baix_risc_annex_iii_exclos_proveidor`;
- `baix_risc_mdr_ivdr_classe_i_a`; o
- `baix_risc`.

## Actors obligatoris en alt risc

Per a `alt_risc_annex_i` i `alt_risc_annex_iii`, M19 exigeix l’entrada vigent `revisio_comercial.actors_ia` versió `2.2`, amb exactament un `proveidor` i un `desplegador`. També admet `representant_autoritzat`, `importador`, `distribuidor` i `fabricant` si s’han declarat. Cada actor ha d’informar nom, identificador, enllaç URL i rol. El nom dels agents importats queda buit perquè el revisor el confirmi al registre oficial. El desplegador és `Consorci Hospital Clínic de Barcelona` (`Q0802070C`) i M19 li assigna el caràcter intern d’`organisme_public` per aplicar les condicions prospectives corresponents. Les absències són subsanables; una versió, estructura, rol no admès, duplicació dels rols obligatoris o identitat del desplegador no conformes exigeixen revisió manual. No s’interpreten esquemes anteriors.

El resultat conserva els dos actors a `actors_llei_ia` i el dictamen favorable d’alt risc mostra nom, identificador i rol. Les dades s’usen només en aquest contracte M19 i no modifiquen l’inventari M04.

Cada conclusió només s’admet amb els fets que li corresponen. Annex I amb MDR I o IVDR A corroborats registra `baix_risc_mdr_ivdr_classe_i_a` només quan el revisor confirma que no requereix avaluació de conformitat amb intervenció de tercer; si la requereix, registra `alt_risc_annex_i`. Les classes restants d’Annex I registren `alt_risc_annex_i`. L’encaix formal a l’Annex III amb el fet revisat `proveidor_comercialitza_alt_risc: "no"` registra `baix_risc_annex_iii_exclos_proveidor`. Si la documentació no permet confirmar la conclusió, l'expedient queda en revisió manual i subsanació. La selecció no canvia automàticament la via declarada ni reclassifica el producte.

Per als sistemes comercials amb IA de baix risc que no siguin de l'Annex I, no s'exigeixen Declaració UE de conformitat ni instruccions d'ús. Cal justificar que el programari queda fora del MDR i de l’IVDR. També cal confirmar que el sistema queda fora de l’Annex III o, si hi encaixa, que el proveïdor declara `proveidor_comercialitza_alt_risc: "no"`. En aquest segon cas, es poden conservar l'identificador del producte, l'enllaç de registre i els agents econòmics com a dades declarades de contrast, sense consulta externa automàtica del motor. Un resultat no favorable o indeterminat segueix les regles generals de subsanació o revisió manual.

Una sortida favorable d'aquesta branca pot generar el mateix dictamen favorable condicionat que les altres branques de baix risc, amb la condició interna d'inventari quan correspongui, però sense el bloc d'obligacions de l'article 26.

## Porta de l'Annex I

- La declaració `annex_i_ai_act` ha de ser afirmativa.
- La Declaració UE de conformitat, les instruccions d'ús, l'adequació de l'ús hospitalari i les dades d'EUDAMED (normativa, classe, Basic UDI-DI i codi/descriptor EMDN) han de tenir resultat favorable o estar completes segons correspongui.
- Per a MDR IIa, IIb o III, i IVDR B, C o D, el certificat de l'organisme notificat és exigible i la seva validació ha de ser favorable.
- Per a MDR I o IVDR A, el revisor ha de determinar si el procediment de conformitat requereix intervenció de tercer. Si és així, el certificat és exigible i la seva validació ha de ser favorable; si no, un certificat aportat es revisa igualment com qualsevol altra evidència.
- Per a MDR I o IVDR A, la revisió de la classificació declarada ha de ser `si` i el fet `validacio_avaluacio_conformitat_tercer_annex_i.avaluacio_conformitat_tercer_exigida` ha de ser complet. Un valor pendent o indeterminat exigeix revisió manual.
- MDR I i IVDR A corroborats amb intervenció de tercer són **alt risc (Annex I)**. Sense intervenció de tercer corroborada, són **baix risc (MDR/IVDR classe I/classe A)**. L'absència d'un certificat no acredita per si sola que no intervingui cap tercer.

El dictamen de baix risc ha d'indicar expressament la conclusió de l'article 6(1): la condició d'alt risc de l'Annex I requereix també una avaluació de conformitat per un tercer. Aquesta conclusió es fonamenta en la classe, la normativa, les evidències revisades i la corroboració de la classificació, no només en l'absència del certificat.

## Porta de l'Annex III

- La Declaració UE de conformitat, les instruccions d'ús i l'adequació de l'ús hospitalari han de ser favorables.
- El certificat de l'organisme notificat és opcional. Si s'aporta, la seva validació ha de ser favorable; la seva absència no bloqueja per si sola el dictamen.
- La comprovació que el sistema correspon al registre d'IA d'alt risc ha de ser `si`.
- Si el sol·licitant declara que el programari queda fora del MDR i de l’IVDR, `validacio_exclusio_mdr_ivdr.exclusio_justificada` ha de ser `si`. Si la justificació és insuficient, es pot demanar al fabricant una anàlisi documentada de l’exclusió o contrastar, si existeix, una resposta de l’AEMPS sobre la qualificació.
- Els casos classificats com Annex III es tracten com a **alt risc**. L'excepció de l'article 6(3) queda fora de l'abast de M19 en aquesta versió.

## Resultats de comprovació

- Un `no` en una comprovació exigible impedeix el dictamen i deixa l'expedient pendent de subsanació fins que es corregeixi la documentació o la situació.
- `no_es_pot_determinar`, «Pendent de revisar» o una resposta buida exigeixen revisió manual, sense dictamen ni subsanació automàtica.
- Cada comprovació utilitzada ha d'incloure revisor i data de revisió vàlids; no s'imposa cap ordre cronològic entre la data de preparació de la sol·licitud i la data de revisió.
- Un resultat favorable genera un dictamen favorable condicionat, llest per a signatura.

## Estats canònics de sortida

- `dictamen_favorable`: la via comercial és avaluable, totes les comprovacions exigibles són favorables i no hi ha condicions prospectives aplicables.
- `dictamen_favorable_condicionado`: la via comercial és avaluable, totes les comprovacions exigibles són favorables i es pot preparar el dictamen llest per a signatura amb condicions prospectives.
- `orientacion_favorable`: resultat favorable d'una `consulta_inicial`; mostra la classificació i les condicions aplicables, però no genera dictamen.
- `pendiente_subsanacion`: hi ha un `no` en una comprovació exigible i cal corregir o completar la documentació o la situació abans de continuar.
- `revision_manual`: hi ha una resposta pendent, buida, indeterminada, una via no reconeguda o un fet que no pot confirmar el motor.
- `fuera_de_ambito`: la petició és de codi obert; queda exclosa íntegrament de M19.

Quan un expedient conté alhora un `no` subsanable i una comprovació pendent, buida o `no_es_pot_determinar`, preval `revision_manual`. El motor no ha de generar una subsanació automàtica mentre persisteixi una indeterminació.

M19 conserva a la traça tècnica quines comprovacions han produït cada resultat, però no genera una llista automàtica de correccions requerida per al sol·licitant quan l'estat és `pendiente_subsanacion`.

## Condicions prospectives del dictamen

- Per a tots els dictàmens favorables, amb independència de la classificació de risc: adoptar mesures per donar suport al desenvolupament de l’alfabetització en matèria d’IA del personal i d’altres persones que operin o utilitzin sistemes d’IA en nom de l’hospital, d’acord amb l’article 4 i tenint en compte els seus coneixements tècnics, experiència, educació, formació i el context d’ús. Aquesta condició no exigeix garantir un nivell específic d’alfabetització de cada persona.

- Per a les peticions comercials prèvies a una **prova pilot**, al **desplegament** o per a **recerca**: informar la **Oficina de Transformació Digital** perquè incorpori el software a l'inventari. És una condició interna prospectiva i no bloqueja l'emissió del dictamen favorable. No s'aplica a la consulta inicial ni a la petició prèvia a la compra o contractació.
- Per a alt risc: incorporar un bloc d'obligacions del desplegador amb cita expressa de l'**article 26**, inclosos ús i vigilància conforme a les instruccions (apartats 1 i 5), gestió de riscos i incidents (apartat 5), pertinència de les dades d'entrada sota control de l'hospital (apartat 4) i informació a les persones afectades quan correspongui (apartat 11).
- Per a Annex III: incloure, abans del desplegament, el registre de l'ús de l'hospital com a entitat pública, amb cita expressa de l'**article 49(3)**. També ha d'indicar la FRIA quan pertoqui, amb cita expressa de l'**article 27**. La FRIA només s'estudia per Annex III; la coordina l'Oficina de Transformació Digital amb la persona responsable clínica o funcional. La confirmació de qui la firma i aprova resta anotada a `NOTAS-REVISION-XAVI.md`.

## Nota d'aplicabilitat temporal al dictamen

La nota de vigència, mostrada només als dictàmens favorables d'alt risc, s'ha de mostrar separada de les condicions internes prospectives:

- Els sistemes d'alt risc de l'**Annex III** són aplicables des del **2 de desembre de 2027**.
- Els sistemes d'alt risc de l'**Annex I** i article 6(1) són aplicables des del **2 d'agost de 2028**.

El text es resol dinàmicament amb la **data de signatura**: abans de la data aplicable indica «serà aplicable des de…» i, a partir d'aquesta data, «és aplicable des de…». M19 no fixa aquesta frase durant la preparació del dictamen, perquè encara no hi ha data de signatura.

## Fonts i límits

- [AI Act, article 4](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-4): comprovació web el 04/12/2026.
- [AI Act, article 6](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-6): comprovació web el 27/11/2026.
- [AI Act, article 26](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-26): comprovació web el 27/11/2026.
- [AI Act, article 27](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-27): comprovació web el 27/11/2026.
- [AI Act, article 49](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-49): comprovació web el 27/11/2026.
- [AI Act, article 113](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-113): comprovació web el 27/11/2026.
- [Calendari d'aplicació de la Comissió Europea](https://digital-strategy.ec.europa.eu/en/policies/enforcement-ai-act): consulta el 27/11/2026.
- [Pendents de verificació](../../referencies/04_notes/pendents-verificacio.md) i [nota del Guideline Explorer](../../referencies/04_notes/ai-act-guideline-explorer.md).

El motor haurà d'incorporar aquestes conclusions només després de versionar-les, aprovar-les institucionalment i fixar les fonts en el paquet. No ha de consultar la web durant l'execució.

## Paquet executable 1.0.13

- [Taula de regles](taules-decisio.json)
- [Contracte d’entrada i sortida](../../motor_cedial/contracte-m19.md)
- [Decisió interna](../decisions/P-M19-001-revisio-comercial-ia.md)
- [Paquet amb empremtes](../../motor_cedial/paquet-m19.lock.json)
- [Casos sintètics](../../exemples/M19/README.md)
