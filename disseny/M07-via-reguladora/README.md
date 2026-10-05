# M07 — Via reguladora MDR/IVDR

Prototip executable 0.1.0, no aprovat. Rep M06, recalcula M06/M05 i avalua una via amb fets revisats.

- [Taules](taules-decisio.md) i [JSON executable](taules-decisio.json): vies i condicions in house.
- [Preguntes](formulari.md) i [formulari estructurat](formulari.json).
- [Contracte d’entrada](../../motor_cedial/contracte-m07.md).
- [Decisió de disseny](../decisions/P-M07-001-via.md).
- [Fonts i límits de verificació](../../referencies/04_notes/verificacio-m07-2026-09-17/README.md).
- [Exemples](../../exemples/M07/README.md).
- [Casos de validació](casos-validacio.md) i [resultat de verificació tècnica](verificacio-tecnica.md).

La via ordinària resol la necessitat d’organisme notificat segons classe i supòsits especials. In house conserva una matriu de condicions revisades, pendents, negatives, futures o no aplicables. Recerca i altres vies especials es deriven explícitament.

M04 encara requereix revisió manual dels actors i rols. Les normes nacionals exigeixen informe expert. Aquest mòdul no emet dictàmens, no autoritza l’ús i no implementa encara la matriu completa d’obligacions M14 ni la categorització AI Act.
