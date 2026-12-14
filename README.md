# Avaluador CEDIAL

Aplicació web autocontinguda per avaluar software sanitari amb un motor determinista i traçable: qualificació i classificació MDR, vies reguladores aplicables i anàlisi separada d’AI Act. Tot el circuit (formulari, revisió i avaluació) funciona al navegador; l’aplicació desplegada desa l’expedient en carpetes del seu servidor, una per cada part del circuit.

- [Manual complet del projecte](MANUAL-CEDIAL.md): arquitectura, ús, controls, desplegament i gestió de canvis normatius.
- [Aplicació web](portal/README.md): pàgina d’entrada, formulari, revisor, expedient amb el [motor al navegador](motor/README.md) i un expedient d’exemple. Es construeix amb `python portal/construeix.py` i se serveix amb `python portal/serveix.py`, que també en desa l’expedient; servida com a lloc estàtic, l’expedient es queda al navegador.
- [Guia per a qui valida](GUIA-VALIDACIO.md): què s’hi pot comprovar i com, amb l’enllaç de l’aplicació i sense coneixements tècnics.
- [Desplegament a Sliplane](portal/README.md#desplegar-la-a-sliplane): el servei es construeix des del repositori amb Railpack, i només si passen totes les proves.

## Instal·lar i executar

Cal Python 3.9 o posterior. L’aplicació no instal·la res més: el motor i el servidor fan servir només la biblioteca estàndard.

```sh
git clone https://github.com/ramsestein/avaluador-cedial.git
cd avaluador-cedial
python portal/obte_pyodide.py      # un cop: descarrega i verifica l’intèrpret de Python per al navegador
python portal/construeix.py        # escriu el lloc a _site/
python portal/serveix.py           # el serveix a http://127.0.0.1:8080/ i desa l’expedient a _dades/
```

Les variables d’entorn (port, usuari i contrasenya, carpeta de l’expedient, registre) són a [.env.example](.env.example); cap és obligatòria. Per desplegar-la, vegeu [Desplegament a Sliplane](portal/README.md#desplegar-la-a-sliplane).

Per comprovar-la:

```sh
python -m unittest discover -s tests                              # la bateria; per a les proves de les pàgines cal Node 24
python -m pip install --require-hashes -r requirements-dev.txt    # un cop: les eines de qualitat
python scripts/qualitat.py                                        # linter, tipus, cobertura, dependències, llicències
```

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
- [Prototips executables M05–M18](motor_cedial/README.md): funcionament, portes de governança i proves.
- [Proves ràpides M14–M18](exemples/M14-18-README.md): cinc entrades mínimes per executar els mòduls finals.

## Veure exemples del resultat

- [Qualificació resolta en mode prova](sortides/M05/demo-diagnostic-v0.2.0/informe.md).
- [Límit d’abast MDR](disseny/decisions/P-SCOPE-001-software-mdr-only.md).
- [Cas derivat a revisió experta](sortides/M05/demo-recerca-v0.2.0/informe.md).

Els exemples són sintètics. L’aplicació és completa i funcional, però les regles que aplica estan pendents d’aprovació: el motor marca cada resultat com a prototip no aprovat i no emet dictàmens. Les comprovacions tècniques no substitueixen l’aprovació jurídica i institucional de les regles.
