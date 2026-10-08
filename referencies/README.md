# Base documental CEDIAL

Punt d’entrada per trobar fonts, evidències i eines. **Les fonts de treball del catàleg es consideren verificades per al projecte a 08/10/2026, dins l’abast documentat de cada fitxa. La vigència s’ha de revisar cada sis mesos; la pròxima revisió prevista és el 08/04/2027. Aquesta verificació no aprova automàticament cap regla ni dictamen.**

## Accés principal

- [Catàleg complet de 24 entrades](cataleg-mdr-ivdr-ia.md): documents, portals i eines, amb fitxa individual.
- [Catàleg estructurat](cataleg-fonts.json): registre canònic de metadades, URLs, fitxers, estat i empremtes d’integritat.
- [Pendents de verificació](04_notes/pendents-verificacio.md): qüestions que cal resoldre abans d’extreure regles.
- [Aportació original](03_aportacions/2026-09-17-base-documental-mdr-ivdr-ia.txt): context, apartats proposats i prioritats, conservats íntegrament.

## Què necessites resoldre?

| Pregunta | Fonts inicials |
|---|---|
| És producte sanitari? MDR o IVDR? | [MDR](fitxes/REF-DOC-001.md), [IVDR](fitxes/REF-DOC-002.md), [qualificació MDSW](fitxes/REF-DOC-003.md) |
| Quina classe de producte sanitari? | [Classificació MDR](fitxes/REF-DOC-004.md), [classificació IVDR](fitxes/REF-DOC-005.md) |
| És un sistema d’IA? | [Definició d’IA](fitxes/REF-DOC-008.md), [AI Act](fitxes/REF-DOC-007.md) |
| Com es relacionen producte sanitari i alt risc IA? | [Interacció MDR/IVDR–IA](fitxes/REF-DOC-006.md), [Guideline Explorer](fitxes/REF-WEB-001.md) |
| Quines obligacions d’IA o transparència cal estudiar? | [AI Act](fitxes/REF-DOC-007.md), [transparència](fitxes/REF-DOC-020.md) |
| Incorpora un model GPAI? | [Guia GPAI i PDF local](fitxes/REF-DOC-009.md), [codi de pràctiques](fitxes/REF-DOC-010.md) |
| És desenvolupament intern hospitalari? | [Guia in house](fitxes/REF-DOC-017.md), [MDR](fitxes/REF-DOC-001.md), [IVDR](fitxes/REF-DOC-002.md) |
| Quina evidència clínica s’ha de revisar? | [MDSW](fitxes/REF-DOC-011.md), [IVD](fitxes/REF-DOC-012.md) |
| Què cal revisar del cicle de vida? | [Ciberseguretat](fitxes/REF-DOC-013.md), [seguiment postcomercialització](fitxes/REF-DOC-014.md) |
| Es distribueix en plataforma o combina hardware? | [Plataformes](fitxes/REF-DOC-015.md), [hardware](fitxes/REF-DOC-016.md) |
| On comprovar noves versions de les guies? | [Repositori MDCG](fitxes/REF-DOC-018.md) |
| Quines eines aportades podem auditar? | [Matriu d’obligacions](fitxes/REF-TOOL-001.md), [classificador HTML](fitxes/REF-TOOL-002.md) |

Aquesta taula orienta la consulta; no substitueix les regles d’aplicabilitat ni és una llista exhaustiva de normativa.

## Organització

- `01_documents/`: còpies locals de documents; PDF d’IA i els tres documents de base del mòdul M05.
- `02_eines/`: matriu de treball i classificador, pendents d’auditoria.
- `03_aportacions/`: material original aportat, sense alterar-ne el contingut.
- `04_notes/`: instruccions de consulta, pendents i registre de reorganització.
- `fitxes/`: un punt d’accés per identificador de referència.

## Manteniment

1. Registrar qualsevol nova font al catàleg JSON, reutilitzant l’ID si ja existeix. Una còpia local no és una font nova.
2. Conservar el nom original del document dins la carpeta temàtica i registrar-ne la procedència i l’empremta SHA-256.
3. Actualitzar la fitxa i la vista del catàleg quan canviïn les metadades; el JSON és la referència canònica en cas de discrepància.
4. Separar disponibilitat del fitxer, comprovació d’accés, verificació del contingut i aprovació d’una regla. Una no implica l’altra.
5. Per aprovar una regla, identificar document, versió, apartat, data de consulta, decisió reguladora i proves. No utilitzar una web canviant durant el càlcul determinista.
6. Preservar versions anteriors quan arribin actualitzacions; no substituir silenciosament les fonts de dictàmens ja emesos.

## Disseny derivat de la base documental

- [Connexions formulari–revisor–motor](../disseny/connexions-formulari-revisor-motor.md): Q02, actors/rols i traspassos M04, amb base de referència i límits.
- [Verificació parcial M04](04_notes/verificacio-m04-2026-10-04.md): lectura de definicions i canvis de responsabilitat.

El [mapa general del motor CEDIAL](../disseny/mapa-general-motor-cedial.md) defineix els mòduls que utilitzaran aquestes fonts. És una proposta d’arquitectura, no una font normativa ni un conjunt de regles aprovades.

- [M05 — qualificació MDR/IVDR](../disseny/M05-qualificacio-mdr-ivdr/README.md): taules, formulari i casos.
- [Verificació documental M05](04_notes/verificacio-m05-2026-09-17/README.md): versions, apartats comprovats i límits.
- [M06 — classificació MDR/IVDR](../disseny/M06-classificacio-mdr-ivdr/README.md): decisions, formulari, casos i flux.
- [Verificació documental M06](04_notes/verificacio-m06-2026-09-17/README.md): apartats de classificació i dues guies noves, sense canviar el paquet M05.
- [M07 — via reguladora](../disseny/M07-via-reguladora/README.md) i [verificació documental](04_notes/verificacio-m07-2026-09-17/README.md): art. 5(5), necessitat de tercers i guia in house; paquets M05/M06 preservats.
- [M08 — sistema d’IA i models](../disseny/M08-sistema-ia/README.md) i [verificació documental](04_notes/verificacio-m08-2026-09-17/README.md): definició de l’art. 3(1), inferència i inventari de models; no determina àmbit, risc, GPAI ni obligacions.
- [M09 — àmbit AI Act](../disseny/M09-ambit-ai-act/README.md) i [verificació documental](04_notes/verificacio-m09-2026-09-19/README.md): connexió amb la Unió i exclusions de l’article 2; no determina prohibicions, risc, GPAI, rols ni obligacions.
- [M13 — disparadors de transparència i GPAI](../disseny/M13-transparencia-gpai/README.md) i [verificació documental](04_notes/verificacio-m13-2026-09-20/README.md): disparadors de revisió, no obligacions ni qualificació de rols.
