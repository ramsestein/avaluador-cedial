# Taules M07 · v0.1.0

Prototip pendent d’aprovació. El JSON és consumit pel motor.

| Regla | Condició | Resultat | Base |
|---|---|---|---|
| M07-G01 | M06 pendent o amb revisió | Propagar pendent/revisió; no determinar via ni tercers. | Dependència M06 |
| M07-G02 | M06 no aplicable | Via no aplicable; tercers null (no és un no general). | Dependència M06 |
| M07-G03 | Identitat/rol absent o contradictori | Pendent o revisió; no tancar resultat. | P-M07-001 |
| M07-G04 | Data anterior a 26/05/2024 | Fora de cobertura temporal: revisió. | P-M07-001 |
| M07-G05 | Recerca, altra via o via especial al·legada | Revisió específica; tercers null. | MDR art. 52(8), 62–82, 59, 120; IVDR art. 54, 57–77, 110 (derivació, no implementats) |
| M07-O01 | Via ordinària MDR IIa/IIb/III | Organisme notificat requerit. | MDR art. 52(3),(4),(6) |
| M07-O02 | Via ordinària MDR I | Organisme notificat si estèril, mesura o instrument quirúrgic reutilitzable; altrament no. | MDR art. 52(7) |
| M07-O03 | Via ordinària IVDR B/C/D | Organisme notificat requerit. | IVDR art. 48(3)–(9) |
| M07-O04 | Via ordinària IVDR A | Organisme notificat si estèril; altrament no. | IVDR art. 48(10) |
| M07-H00 | Via in house | Avaluar totes les condicions aplicables. Fals: via no acreditada i revisió. Desconegut: pendent. | MDR/IVDR art. 5(5) |
| M07-H15 | Totes les condicions in house aplicables verificades | Via in house sustentada pels fets; sense organisme notificat sota aquesta excepció. | MDR/IVDR art. 5(5); IVDR art. 48(2) |

## Condicions in house

| Regla | Fet | MDR | IVDR | Aplicabilitat |
|---|---|---|---|---|
| M07-H01 | institucio_ue | 5(5), paràgraf inicial | 5(5), paràgraf inicial | sempre |
| M07-H02 | fabricacio_us_intern | 5(5), paràgraf inicial | 5(5), paràgraf inicial | sempre |
| M07-H03 | sense_transferencia | 5(5)(a) | 5(5)(a) | sempre |
| M07-H04 | escala_no_industrial | 5(5), darrer paràgraf | 5(5), darrer paràgraf | sempre |
| M07-H05 | annex_i | 5(5), paràgraf inicial; annex I | 5(5), paràgraf inicial; annex I | sempre |
| M07-H06 | qualitat | 5(5)(b) | 5(5)(b) | sempre |
| M07-H07 | equivalent | 5(5)(c) | 5(5)(d); 113(3)(j) | equivalent |
| M07-H08 | autoritat | 5(5)(d) | 5(5)(e) | sempre |
| M07-H09 | declaracio_publica | 5(5)(e) | 5(5)(f) | sempre |
| M07-H10 | documentacio | 5(5)(f) | 5(5)(g) | documentacio |
| M07-H11 | fabricacio_documentada | 5(5)(g) | 5(5)(h) | sempre |
| M07-H12 | seguiment | 5(5)(h) | 5(5)(i) | sempre |
| M07-H13 | laboratori | — | 5(5)(c) | ivdr |
| M07-H14 | marc_nacional | 5(5), penúltim paràgraf | 5(5), penúltim paràgraf | sempre |

IVDR: equivalent exigible des de 31/12/2030. Documentació 5(5)(g): classe D o extensió nacional acreditada. El punt (h) es revisa sempre amb l’abast documental aplicable; un desconegut no es converteix en compliment.
