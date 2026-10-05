# M06 — Classificació MDR/IVDR

Versió 0.1.0 · 17/09/2026 · **Prototip executable de prova, pendent d’aprovació.**

M05 determina si la unitat és producte sanitari i quin règim li correspon. M06 proposa la classe d’aquella mateixa unitat: I, IIa, IIb o III sota MDR; A, B, C o D sota IVDR. La classificació s’aplica a la finalitat prevista i a totes les funcions incloses en el producte.

## Documents de treball

- [Taules de decisió](taules-decisio.md) · [JSON](taules-decisio.json): 44 decisions amb font, apartat i naturalesa normativa, interpretativa o operativa.
- [Formulari](formulari.md) · [JSON](formulari.json): 38 preguntes, evidències i connexió amb les regles.
- [Casos de validació](casos-validacio.md) · [JSON](casos-validacio.json): 46 escenaris sintètics, executats contra el prototip.
- [Contracte i ordre de càlcul](contracte-i-flux.md): com convertir el disseny en codi.
- [Decisions de disseny](../decisions/P-M06-001-classificacio.md).
- [Comprovació del lliurable](verificacio-documental.md): coherència de fitxers i comprovació de M05.
- [Fonts verificades i límits](../../referencies/04_notes/verificacio-m06-2026-09-17/README.md).
- [Contracte executable](../../motor_cedial/contracte-m06.md), [exemples](../../exemples/M06/README.md) i [verificació tècnica](verificacio-tecnica.md).

## Cobertura d’aquesta versió

La branca MDR detalla la Regla 11 i el software anticonceptiu de la Regla 15. Inclou el control de dispositius, el mínim de classe quan hi ha finalitat pròpia i control, i el cribratge de les altres regles. Els supòsits de Regla 22 amb límit del sistema ambigu i les regles encara no detallades requereixen revisió experta.

La branca IVDR detalla les regles 1–4 i la residual 6. Les al·legacions de Regla 5, calibradors o materials de control requereixen revisió d’encaix en aquest mòdul de software. Es conserva el camí de software que només controla un instrument amb classe documentada. Una funció pròpia afegida al control exigeix revisar la combinació.

El formulari separa informació del sol·licitant i valoració del revisor. El motor futur no interpretarà text lliure per decidir la classe. Les guies ajuden a interpretar la normativa; els criteris operatius CEDIAL proposats s’identifiquen com a tals.

## Estat de la implementació

El mòdul disposa de codi determinista, traça, lock documental propi i integració amb M05. Les 46 expectatives de disseny passen les proves, juntament amb verificacions d’absències, contradiccions i integritat. El contracte inicial queda concretat per [P-M06-002](../decisions/P-M06-002-implementacio.md).

El següent pas de validació és contrastar els resultats amb casos CEDIAL anonimitzats i revisar les interpretacions reguladores. La via reguladora i les obligacions s’han de desenvolupar als mòduls següents.

L’estat «resolt» serà una proposta de classe dins el prototip. Les obligacions, la via reguladora, la categoria d’IA i el dictamen institucional corresponen als mòduls següents. M05 i el seu paquet fixat no s’han modificat.
