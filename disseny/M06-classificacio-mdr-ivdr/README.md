# M06 — Classificació de software MDR

Versió 0.2.0 · 08/10/2026 · **Prototip executable MDR, pendent d’aprovació.**

M05 determina si la unitat de software és dins l’àmbit MDR. M06 proposa la classe d’aquella mateixa unitat: I, IIa, IIb o III. Els casos fora d’abast o no aplicables no reben classe. No hi ha una matriu ni una via IVDR en aquest mòdul.

## Documents de treball

- [Taules de decisió](taules-decisio.md) · [JSON](taules-decisio.json): 20 decisions MDR amb font, apartat i naturalesa.
- [Formulari](formulari.md) · [JSON](formulari.json): 15 preguntes, evidències i connexió amb les regles; el detall de control/influència és condicional.
- [Casos de validació](casos-validacio.md) · [JSON](casos-validacio.json): 20 escenaris sintètics de disseny.
- [Contracte i ordre de càlcul](contracte-i-flux.md): com convertir el disseny en codi.
- [Decisions de disseny](../decisions/P-M06-001-classificacio.md).
- [Cribratge derivat i excepcions](../decisions/P-M06-003-cribratge-derivat.md): proposta pendent de validació reguladora i institucional.
- [Comprovació del lliurable](verificacio-documental.md): coherència de fitxers i comprovació de M05.
- [Fonts verificades i límits](../../referencies/04_notes/verificacio-m06-2026-09-17/README.md).
- [Contracte executable](../../motor_cedial/contracte-m06.md), [exemples](../../exemples/M06/README.md) i [verificació tècnica](verificacio-tecnica.md).

## Cobertura d’aquesta versió

El mòdul cobreix les regles MDR de software declarades al JSON, inclosa la Regla 11 i el software anticonceptiu de la Regla 15. Inclou el control de dispositius, el mínim de classe quan hi ha finalitat pròpia i control, i el cribratge de les altres regles. Els supòsits de Regla 22 amb límit del sistema ambigu i les regles encara no detallades requereixen revisió experta.

M06-Q12 no demana declaracions al peticionari: el revisor/motor genera 22 grups (24 claus internes, perquè la Regla 11 es divideix en `11a`, `11b`, `11c`) a partir de fets revisats. Les exclusions d’abast i les derivacions clíniques conserven l’origen; una excepció pot activar revisió experta amb evidència i justificació. La classe del dispositiu controlat es tracta separadament. Aquesta política és una proposta pendent de validació experta, no una conclusió jurídica aprovada.

Quan la relació amb un dispositiu no és resolta o el peticionari indica control/influència, M06-Q39 recull la funció afectada, les dades o ordres intercanviades, el canvi de funcionament, el control humà i les conseqüències d’error, amb referències a documentació tècnica. És material descriptiu per a la revisió humana, no un fet que el motor classifiqui directament.

El formulari separa informació del sol·licitant i valoració del revisor. El motor futur no interpretarà text lliure per decidir la classe. Les guies ajuden a interpretar la normativa; els criteris operatius CEDIAL proposats s’identifiquen com a tals.

## Estat de la implementació

El mòdul disposa de codi determinista, traça, lock documental propi i integració amb M05. Les expectatives MDR de disseny es proven juntament amb verificacions d’absències, contradiccions i integritat. El contracte queda concretat per [P-M06-002](../decisions/P-M06-002-implementacio.md).

El següent pas de validació és contrastar els resultats amb casos CEDIAL anonimitzats i revisar les interpretacions reguladores. La via reguladora i les obligacions s’han de desenvolupar als mòduls següents.

L’estat «resolt» és una proposta de classe dins el prototip. Les obligacions, la via reguladora, la categoria d’IA i el dictamen institucional corresponen als mòduls següents.
