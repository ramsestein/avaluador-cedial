# Avaluador CEDIAL

Projecte per construir un motor traçable de qualificació, classificació i obligacions MDR/IVDR i AI Act.

- [Manual complet del projecte](MANUAL-CEDIAL.md): arquitectura, ús, controls, desplegament i gestió de canvis normatius.

## On continuar

- [Base documental](referencies/README.md): fonts, còpies locals, fitxes i estat de verificació.
- [Mapa general del motor](disseny/mapa-general-motor-cedial.md): mòduls i dependències.
- [M00 — context reproduïble](disseny/M00-context/README.md): fixa la data i els paquets utilitzats en cada avaluació.
- [M01 — admissió i delimitació](disseny/M01-admissio/README.md): prepara l’expedient sense substituir l’acceptació institucional.
- [M02 — fets revisats](disseny/M02-fets/README.md): valida l’estructura, les evidències i l’estat de coneixement.
- [M03 — classificacions prèvies](disseny/M03-classificacions-previes/README.md): revisa cobertura, identitat, canvis i reutilització limitada.
- [M04 — actors i rols](disseny/M04-actors-rols/README.md): valida actors i rols declarats per règim, sense inferència jurídica automàtica.
- [M05 — qualificació MDR/IVDR](disseny/M05-qualificacio-mdr-ivdr/README.md): taules, formulari i casos.
- [M06 — classificació MDR/IVDR](disseny/M06-classificacio-mdr-ivdr/README.md): codi determinista, 44 decisions, 38 preguntes i 46 casos sintètics provats.
- [Exemples executables M06](exemples/M06/README.md): classes MDR/IVDR, informació pendent i classificació prèvia discrepant.
- [M07 — via reguladora](disseny/M07-via-reguladora/README.md): via ordinària, condicions in house, necessitat d’organisme notificat i derivacions.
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

- [Qualificació resolta en mode prova](sortides/M05/demo-diagnostic-v0.1.0/informe.md).
- [Qualificació amb informació pendent](sortides/M05/demo-mixtes-v0.1.0/informe.md).
- [Cas derivat a revisió experta](sortides/M05/demo-recerca-v0.1.0/informe.md).

Els exemples són sintètics. El motor està en fase de prototip i no emet dictàmens aprovats. Les comprovacions tècniques no substitueixen l’aprovació jurídica i institucional de les regles.
