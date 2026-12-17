# Avaluador CEDIAL

Aplicació web autocontinguda per avaluar software sanitari amb un motor determinista i traçable: qualificació i classificació MDR, vies reguladores aplicables i anàlisi separada d’AI Act, i, a M19, revisió del software comercial amb IA. Tot el circuit (formulari, revisió i avaluació) funciona al navegador; l’aplicació desplegada desa l’expedient en carpetes del seu servidor, una per cada part del circuit.

- [Manual complet del projecte](MANUAL-CEDIAL.md): arquitectura, ús, controls i gestió de canvis normatius.
- [Aplicació web](portal/README.md): pàgina d’entrada, formulari, revisor, expedient amb el [motor al navegador](motor/README.md) i un expedient d’exemple. Es construeix amb `python portal/construeix.py` i se serveix amb `python portal/serveix.py`, que també en desa l’expedient; servida com a lloc estàtic, l’expedient es queda al navegador.
- [Revisió de les regles](regles/README.md): cada regla del motor explicada per a juristes. S’hi aprova amb un tic, s’hi deixa un comentari, s’hi proposen regles noves amb el seu marc lògic i la correcció es descarrega en md o pdf.
- [Guia per a qui valida](GUIA-VALIDACIO.md): què s’hi pot comprovar i com, amb l’enllaç de l’aplicació i sense coneixements tècnics.
- [Desplegament a Sliplane](portal/README.md#desplegar-la-a-sliplane): el servei es construeix des del repositori amb Railpack, i només si passen totes les proves.

**Estat:** en desenvolupament. L’aplicació és completa i funcional, però les regles que aplica el motor estan pendents d’aprovació jurídica i institucional: només s’hi treballa amb dades fictícies, en un únic entorn desplegat de validació. M19 prepara l’esborrany d’un dictamen per al software comercial amb IA, que necessita la firma interna de la persona responsable; aquesta firma no és una firma electrònica qualificada ni una decisió aprovada del CEDIAL. Vegeu [Limitacions i riscos coneguts](#limitacions-i-riscos-coneguts).

## Què cal tenir

- Python 3.9 o posterior (el desplegament fa servir el 3.12). L’aplicació no instal·la res més: el motor i el servidor fan servir només la biblioteca estàndard.
- Git, per obtenir el codi.
- Connexió a la xarxa un sol cop, per descarregar l’intèrpret de Python per al navegador (Pyodide 314.0.8). `portal/obte_pyodide.py` en comprova les empremtes.
- Node 24, només per a les proves que executen les pàgines i el motor dins de l’intèrpret del navegador.

## Instal·lar i executar

```sh
git clone https://github.com/ramsestein/avaluador-cedial.git
cd avaluador-cedial
python portal/obte_pyodide.py      # un cop: descarrega i verifica l’intèrpret de Python per al navegador
python portal/construeix.py        # escriu el lloc a _site/
python portal/serveix.py           # el serveix a http://127.0.0.1:8080/ i desa l’expedient a _dades/
```

## Configurar

Les variables d’entorn són a [.env.example](.env.example), amb el valor per defecte de cadascuna. Cap és obligatòria: sense cap, el servidor s’engega en local, obert i amb l’expedient a `_dades/`. Els valors dels secrets no es posen mai al repositori.

- `PORT`: el port del servidor.
- `CEDIAL_USUARI` i `CEDIAL_CONTRASENYA`: l’usuari i la contrasenya que demana el lloc. Calen les dues o cap; sense cap, el lloc és obert a qui en tingui l’adreça. L’usuari no pot contenir dos punts («:»).
- `CEDIAL_DADES`: la carpeta on es desa l’expedient. En un desplegament sense un volum persistent al darrere, l’expedient es buida a cada desplegament.
- `CEDIAL_ESCRIPTURES_PER_MINUT`: el límit d’escriptures per minut de cada adreça.
- `CEDIAL_ENTORN`, `CEDIAL_VERSIO` i `CEDIAL_NIVELL`: el que surt a cada línia del registre.
- `CEDIAL_EXIGEIX_PYODIDE`: només per a les proves. Amb `1`, la bateria falla si falten Node o l’intèrpret del navegador, en lloc de saltar-se les proves del motor al navegador.

## Comprovar

```sh
python -m unittest discover -s tests                              # la bateria; per a les proves de les pàgines cal Node 24
python -m pip install --require-hashes -r requirements-dev.txt    # un cop: les eines de qualitat
python scripts/qualitat.py                                        # linter, tipus, cobertura, dependències, llicències
```

## Desplegar i operar

- [Desplegament a Sliplane](portal/README.md#desplegar-la-a-sliplane): crear el servei, la credencial i el volum de l’expedient, que són opcionals, i com comprovar cada desplegament.
- [Desplegament i retorn a una versió anterior](docs/generada/despliegue.md) i [rollback](docs/generada/rollback.md).
- [Manual d’operació](docs/generada/manual_operacion.md), [procediments per a cada alerta](docs/generada/runbooks/) i [resposta a incidents](docs/generada/respuesta_incidentes.md).
- [Còpies i restauració de l’expedient](docs/generada/backups_y_restauracion.md) i [observabilitat](docs/generada/observabilidad/catalogo_metricas.md): registre, mètriques, alertes i auditoria.

Aquests documents són en castellà, com la resta de la documentació de Kodex. La verificació en l’entorn desplegat està pendent: vegeu [evidència de l’entorn de validació](docs/generada/evidencia_staging.md).

## Què hi ha a cada carpeta

| Carpeta o fitxer | Què hi ha |
|---|---|
| `index.html`, `formulari/`, `revisor/`, `motor/`, `pipeline/`, `regles/`, `demo/`, `marca/` | Les pàgines de l’aplicació: entrada, formulari, revisor, expedient amb el motor al navegador, circuit, revisió de les regles, expedient d’exemple i identitat del Clínic |
| `motor_cedial/` | El motor determinista (M00–M18, i M19 com a ruta pròpia), els seus contractes i paquets de regles. No es modifica sense una versió nova del motor |
| `portal/` | Construcció del lloc, servidor, còpia de l’expedient, comprovació del desplegament i obtenció de l’intèrpret del navegador |
| `disseny/` | El disseny de cada mòdul i les decisions d’abast |
| `referencies/` | Base documental: fonts, fitxes i estat de verificació |
| `exemples/`, `sortides/` | Entrades sintètiques i resultats publicats del motor |
| `tests/` | La bateria de proves (només biblioteca estàndard) |
| `scripts/` | Comprovacions de qualitat i llista de components (SBOM) |
| `.github/workflows/` | Integració contínua: proves, qualitat, CodeQL, lloc web i comprovació del desplegament |
| `railpack.json` | Com construeix i arrenca Sliplane el servei |
| `pyproject.toml`, `requirements-dev.in`, `requirements-dev.txt` | Configuració i versions fixades de les eines de qualitat |
| `assets/` | Quatre imatges que cap pàgina no fa servir (vegeu la [revisió final](docs/generada/revision_final.md)) |
| `docs/`, `tareas/`, `AGENTS.md`, `CLAUDE.md` | La capa de Kodex: documentació, tauler de tasques i instruccions per als agents d’IA |
| `MANUAL-CEDIAL.md`, `GUIA-VALIDACIO.md` | Manual complet del projecte i guia per a qui valida |

Es generen i no es versionen: `_site/` (el lloc construït), `_dades/` (l’expedient local), `.pyodide/` (l’intèrpret del navegador) i `_qualitat/` (els informes de qualitat).

## On és cada document

- [Resum del projecte](docs/RESUMEN_PROYECTO.md): objectius, requisits, usuaris i responsables. És la font de veritat funcional.
- [Controls tècnics](docs/CHECKLIST_TECNICO.md), [preguntes obertes](docs/PREGUNTAS.md) i [matriu documental](docs/MATRIZ_DOCUMENTAL.md).
- [Especificacions](docs/specs/), [documentació generada](docs/generada/), [auditories](docs/auditorias/) i [registres d’execució](docs/logs/).
- [Traçabilitat completa](docs/generada/trazabilidad_completa.md) i [revisió final](docs/generada/revision_final.md).
- [Evidència de lliurament](docs/auditorias/T-F11-03_evidencia_entrega.md): l’auditoria de tancament, amb el que s’entrega i el que falta per tancar.

## Responsables

`ramsestein` és el responsable del projecte, el funcional i el tècnic: és l’única persona que demana tasques als agents d’IA i les aprova. Els altres rols (qualitat, seguretat, operació i suport) també hi estan proposats mentre no se’n nomeni cap altra. Vegeu el [resum del projecte](docs/RESUMEN_PROYECTO.md), apartat 1.

## Com es treballa en aquest projecte

El projecte segueix l’estàndard Kodex: cada canvi neix d’una petició, es fa dins d’una tasca amb la prova escrita abans que el codi, deixa un registre i l’aprova una persona.

- [Instruccions per als agents d’IA](AGENTS.md) i [regles de desenvolupament](docs/generada/reglas_desarrollo.md).
- [Tauler de tasques](tareas/README.md): pendents, en revisió i acabades.
- [Documentació de Kodex](docs/README.md): resum del projecte, controls, especificacions, auditories i registres. És en castellà, com les normes de Kodex.

## On continuar

- [Base documental](referencies/README.md): fonts, còpies locals, fitxes i estat de verificació.
- [Mapa general del motor](disseny/mapa-general-motor-cedial.md): mòduls i dependències.
- [M00 — context reproduïble](disseny/M00-context/README.md): fixa la data i els paquets utilitzats en cada avaluació.
- [M01 — admissió i delimitació](disseny/M01-admissio/README.md): prepara l’expedient sense substituir l’acceptació institucional.
- [M02 — fets revisats](disseny/M02-fets/README.md): valida l’estructura, les evidències i l’estat de coneixement.
- [M03 — classificacions prèvies](disseny/M03-classificacions-previes/README.md): revisa cobertura, identitat, canvis i reutilització limitada.
- [M04 — actors i rols](disseny/M04-actors-rols/README.md): valida actors i rols declarats per règim, sense inferència jurídica automàtica.
- [M05 — qualificació de software MDR](disseny/M05-qualificacio-mdr-ivdr/README.md): taules, formulari i casos.
- [M06 — classificació de software MDR](disseny/M06-classificacio-mdr-ivdr/README.md): codi determinista, decisions, preguntes i casos sintètics provats.
- [Exemples executables M06](exemples/M06/README.md): classes MDR, informació pendent i classificació prèvia discrepant.
- [M07 — via reguladora](disseny/M07-via-reguladora/README.md): via ordinària, condicions in house, necessitat d’organisme notificat i derivacions.
- [Límit d’abast software/MDR](disseny/decisions/P-SCOPE-001-software-mdr-only.md): exclou del motor les regles i els fluxos IVDR.
- [Exemples executables M07](exemples/M07/README.md): recorregut M05 → M06 → M07 amb informes llegibles.
- [Formulari HTML local](formulari/README.md): recull declaracions i evidències per preparar un expedient M05–M13.
- [M08 — sistema d’IA i models](disseny/M08-sistema-ia/README.md): definició d’IA, inferència, perfil de models i casos de frontera.
- [M09 — àmbit AI Act](disseny/M09-ambit-ai-act/README.md): territori, actors i exclusions d’àmbit.
- [M10–M13 — prohibicions, risc, transparència i GPAI](disseny/README.md): cribratge de l’article 5, vies d’alt risc i disparadors de revisió.
- [M14 — obligacions i dates](disseny/M14-obligacions/README.md): circuit per compondre obligacions només quan hi hagi un paquet normatiu aprovat.
- [M15–M18 — evidències, proposta, validació i seguiment](disseny/README.md): fases de governança amb decisió institucional separada del motor.
- [M19 — software comercial amb IA](disseny/M19-revisio-comercial-ia/README.md): via autònoma que contrasta la via declarada (annex I, annex III o baix risc) amb els fets revisats i prepara un dictamen o una orientació; el dictamen es signa amb una firma interna.
- [Motor M00–M19](motor_cedial/README.md): funcionament, portes de governança i proves.
- [Proves ràpides M14–M18](exemples/M14-18-README.md): cinc entrades mínimes per executar els mòduls finals.

## Veure exemples del resultat

- [Qualificació resolta en mode prova](sortides/M05/demo-diagnostic-v0.2.0/informe.md).
- [Límit d’abast MDR](disseny/decisions/P-SCOPE-001-software-mdr-only.md).
- [Cas derivat a revisió experta](sortides/M05/demo-recerca-v0.2.0/informe.md).

Els exemples són sintètics.

## Limitacions i riscos coneguts

- **Les regles estan pendents d’aprovació.** El motor marca cada resultat com a prototip no aprovat i no emet dictàmens aprovats: M19 en prepara l’esborrany, que necessita la firma interna. Les comprovacions tècniques no substitueixen l’aprovació jurídica i institucional de les regles. No s’hi han d’introduir expedients reals.
- **Un sol entorn, de validació, amb dades fictícies.** No hi ha comptes per persona: qui hi entra (amb la credencial compartida, si se n’ha posat) pot llegir, canviar i buidar tot l’expedient.
- **L’entorn desplegat és obert i no conserva l’expedient.** Per decisió del responsable del 2026-12-15, el servei de Sliplane funciona sense contrasenya ni volum persistent:
  - qualsevol persona que en tingui l’adreça pot llegir, canviar i buidar l’expedient;
  - l’expedient es buida a cada desplegament, perquè cada versió s’engega en un contenidor nou, i es pot perdre també si la plataforma torna a crear el contenidor. Per conservar-lo, cal [fer-ne una còpia](portal/README.md#fer-una-còpia-de-lexpedient) abans.
- **La correcció de les regles és una revisió, no una aprovació del motor.** Aprovar una regla amb el tic o proposar-ne una de nova queda a la correcció de qui revisa; el motor continua aplicant les taules tal com són. La correcció també es perd a cada desplegament, i qualsevol persona amb l’adreça hi pot afegir canvis i veure els noms de qui revisa: cal descarregar-la en md abans.
- **Proves pendents de persones:** la prova d’acceptació amb usuaris, la prova de penetració i la verificació del desplegament real encara no s’han fet.
- **Riscos de seguretat alts oberts** ([revisió de seguretat](docs/generada/revision_seguridad.md)):
  - la credencial viatja sense xifrar si l’adreça és `http://` i no és local;
  - `/dades/expedient.js` es podria llegir des d’una pàgina d’un altre origen, llegit al codi i no provat;
  - el repositori és públic i la branca principal, que és la que es desplega, no està protegida;
  - una sola persona ocupa tots els rols, i ningú no revisa els canvis sensibles;
  - el flux manual de comprovació del desplegament envia la credencial a l’adreça que s’hi escriu.
- **El tancament de Kodex no està aprovat.** Cap tasca no està acabada: les executades esperen l’aprovació del responsable, la prova d’acceptació i la de penetració estan pendents, i les preguntes obertes també l’esperen. Vegeu la [revisió final](docs/generada/revision_final.md).
