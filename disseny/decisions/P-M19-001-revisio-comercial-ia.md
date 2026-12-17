# P-M19-001 — Revisió de software comercial amb IA

**Estat:** esborrany de criteri intern executable, pendent d’aprovació institucional i revisió reguladora.

M19 és una via autònoma per al software comercial amb IA. L’hospital és el responsable del desplegament. La via no requalifica el software com a IA ni reclassifica el producte: valida els fets revisats sobre la via que ha declarat el sol·licitant i que confirma el revisor.

Les tres branques són excloents: Annex I, Annex III i baix risc. El codi obert queda fora d’abast. Si la documentació no confirma la via declarada, la sortida és revisió manual, sense moure el cas automàticament a una altra branca.

Les respostes documentals desfavorables exigeixen subsanació, excepte una resposta pendent, buida o indeterminada, que exigeix revisió manual. El motor no genera automàticament una llista adreçada al sol·licitant; només conserva la traça tècnica.

La via pot emetre un dictamen CEDIAL preparat per a signatura quan el resultat és favorable. No passa per M16 ni M17. La consulta inicial genera una orientació sense dictamen. Les condicions d’implementació són prospectives i no impedeixen per si soles l’emissió d’un dictamen favorable condicionat.

## Criteri intern executable 1.0.2 — baix risc i Annex III

Per a la branca de baix risc fora de l’Annex I, el revisor ha de deixar un fet complet i traçable sobre l’Annex III. La branca és favorable quan confirma que el sistema **no** encaixa formalment en un cas d’ús de l’Annex III o, si hi encaixa, quan confirma que el proveïdor el comercialitza com a **no** d’alt risc.

En aquest segon supòsit, l’identificador del producte, l’enllaç de la plataforma de registre d’IA d’alt risc i els agents econòmics són dades de contrast que es poden conservar a `dades_declarades`. M19 no consulta ni autentica registres externs, ni substitueix la comprovació humana o contractual de la declaració del proveïdor. Un «no» de la declaració del proveïdor és subsanable; qualsevol absència, indeterminació o revisió incompleta requereix revisió manual.

Aquesta és una regla interna versionada del prototip, pendent d’aprovació institucional i revisió reguladora. No transforma la declaració del proveïdor en una conclusió jurídica automàtica.

## Criteri intern executable 1.0.3 — Annex I MDR I o IVDR A

La versió 1.0.3 aplicava tractament operatiu de baix risc quan la via declarada era Annex I i EUDAMED confirmava MDR classe I o IVDR classe A. Aquest criteri queda substituït per la versió 1.0.5: cal determinar de forma independent si el procediment de conformitat exigeix intervenció de tercer. La classificació final explícita manté `via_declarada: "annex_i"` per preservar la traçabilitat.

Per a alt risc, el dictamen cita expressament les condicions aplicables al desplegador de l’article 26. Per a Annex III, cita l’article 49(3) sobre registre de l’ús per l’entitat pública i l’article 27 per a la FRIA quan pertoqui. Les dates d’aplicabilitat es resolen a la signatura: Annex III des del 2 de desembre de 2027 i Annex I de l’article 6(1) des del 2 d’agost de 2028.

## Criteri intern executable 1.0.4 — classificació final explícita

La branca declarada i la classificació final són fets diferents. `via` i `via_declarada` mantenen la traçabilitat de la branca declarada (`annex_i`, `annex_iii` o `baix_risc`); `classificacio` registra una sola conclusió final, sempre contrastada amb els fets revisats:

- `alt_risc_annex_i`: Annex I amb classe diferent de MDR I o IVDR A, o amb MDR I / IVDR A quan el fet revisat confirma avaluació de conformitat amb intervenció de tercer;
- `alt_risc_annex_iii`: Annex III declarat i corroborat;
- `baix_risc_annex_iii_exclos_proveidor`: encaix formal a l’Annex III i declaració revisada que el proveïdor el comercialitza com a no d’alt risc;
- `baix_risc_mdr_ivdr_classe_i_a`: Annex I amb MDR I o IVDR A corroborats sense avaluació de conformitat amb intervenció de tercer;
- `baix_risc`: no encaix formal a l’Annex III.

La nova classificació no canvia automàticament la branca declarada ni reclassifica el producte. És un criteri intern versionat del prototip, pendent d’aprovació institucional i revisió reguladora.

## Criteri intern executable 1.0.5 — classes I/A i intervenció de tercer

Una classe MDR I o IVDR A no permet, per si sola, concloure baix risc a la via de l’Annex I. El revisor ha de registrar `validacio_avaluacio_conformitat_tercer_annex_i.avaluacio_conformitat_tercer_exigida` després de contrastar el procediment de conformitat aplicable i, si s’ha aportat, l’abast del certificat de l’organisme notificat.

Quan el fet és `"si"`, M19 exigeix la validació favorable del certificat i admet només `alt_risc_annex_i`; quan és `"no"`, juntament amb la corroboració favorable de la classe, admet `baix_risc_mdr_ivdr_classe_i_a`. L’absència d’un certificat no acredita per si sola el valor `"no"`. Aquest és un criteri intern executable basat en la condició d’avaluació de conformitat per un tercer de l’article 6(1), pendent d’aprovació institucional i revisió reguladora.

## Criteri intern executable 1.0.7 — declaració positiva del proveïdor

Per evitar una doble negació al revisor, el fet de la declaració comercial és `proveidor_comercialitza_alt_risc`: `"si"` significa que el proveïdor comercialitza el sistema com a d’alt risc, i `"no"` que el comercialitza com a no d’alt risc. Quan l’encaix formal a l’Annex III és `"si"`, només el valor `"no"` permet `baix_risc_annex_iii_exclos_proveidor`; el valor `"si"` és un resultat revisat desfavorable per a aquesta exclusió i queda en `pendiente_subsanacion`. El motor i el revisor no interpreten camps històrics ni inversos.

## Criteri intern executable 1.0.10 — actors obligatoris de la Llei d’IA en alt risc

Per a les classificacions finals `alt_risc_annex_i` i `alt_risc_annex_iii`, M19 exigeix `revisio_comercial.actors_ia` versió `2.2` amb exactament un `proveidor` i un `desplegador`. Es poden incorporar també els rols `representant_autoritzat`, `importador`, `distribuidor` i `fabricant` declarats al formulari. Cada actor ha de tenir `nom`, `identificador_agent_economic`, `enllac` i `rol_declarat` no buits; l’enllaç ha de tenir format de URL web absoluta. Els noms dels agents importats els completa el revisor a partir del registre oficial. El motor no consulta l’enllaç ni n’acredita el contingut durant l’execució.

El desplegador és `Consorci Hospital Clínic de Barcelona`, amb l’identificador temporal `Q0802070C`. En aquest criteri intern s’hi registra automàticament `es_organisme_public: true`; la discrepància de nom o identificador requereix `revision_manual`. La manca de qualsevol dels quatre camps o de qualsevol dels dos rols obligatoris deixa l’expedient en `pendiente_subsanacion`, també en una `consulta_inicial`. Un esquema diferent, un rol no admès o la duplicació de proveïdor o desplegador deixa l’expedient en `revision_manual`. No hi ha compatibilitat amb esquemes anteriors.

El resultat exposa els actors a `actors_llei_ia`; el dictamen favorable d’alt risc n’inclou nom, identificador i rol. Aquesta regla és un criteri intern executable pendent d’aprovació institucional i no substitueix la comprovació jurídica individual dels rols ni les obligacions aplicables.

## Criteri intern executable 1.0.11 — justificació de l’exclusió del MDR i de l’IVDR

R06 i R07 contrasten si la documentació del fabricant justifica que el programari queda fora de l’àmbit del MDR i de l’IVDR. El revisor considera la finalitat prevista, les funcions, les sortides i l’ús proposat. El fet es registra a `validacio_exclusio_mdr_ivdr.exclusio_justificada`. Una resposta desfavorable genera un pendent de subsanació. Si el fet és absent, incomplet o indeterminat, cal revisió manual.

## Criteri intern executable 1.0.12 — alfabetització en matèria d’IA

Tot dictamen favorable de M19, sigui quina sigui la classificació de risc, incorpora com a condició transversal del responsable del desplegament l’obligació de l’article 4: adoptar mesures per donar suport al desenvolupament de l’alfabetització en matèria d’IA del personal i d’altres persones que operin o utilitzin sistemes d’IA en nom seu. Les mesures han de tenir en compte els coneixements tècnics, l’experiència, l’educació, la formació, el context d’ús i les persones o grups sobre els quals s’utilitza el sistema. El criteri no exigeix garantir un nivell específic d’alfabetització de cada persona.

La condició s’incorpora només quan M19 genera un `dictamen_favorable` o `dictamen_favorable_condicionado`; no converteix una orientació inicial, una subsanació o una revisió manual en dictamen.

## Fonts fixades per a la revisió

- [Article 6 de l’AI Act](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-6), consulta 27/11/2026.
- [Article 4 de l’AI Act](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-4), consulta 04/12/2026.
- [Article 26 de l’AI Act](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-26), consulta 27/11/2026.
- [Article 27 de l’AI Act](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-27), consulta 27/11/2026.
- [Article 49 de l’AI Act](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-49), consulta 27/11/2026.
- [Article 113 de l’AI Act](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-113), consulta 27/11/2026.

El contingut web no es consulta en temps d’execució. Qualsevol canvi normatiu o de guia requereix una nova decisió, versionat del paquet i prova abans d’actualitzar M19.
