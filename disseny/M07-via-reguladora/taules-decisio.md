# M07 — Regles i taules de decisió

Versió 0.2.0. Estat: `proposta_MDR_no_aprovada`.

| Regla | Condició | Resultat | Naturalesa | Localitzador |
|---|---|---|---|---|
| M07-G01 | M06 pendent o amb revisió | Propagar pendent/revisió; no determinar via ni tercers. | politica_interna | Dependència M06 |
| M07-G02 | M06 no aplicable | Via no aplicable; tercers null (no és un no general). | politica_interna | Dependència M06 |
| M07-G03 | Identitat/rol absent o contradictori | Pendent o revisió; no tancar resultat. | politica_interna | P-M07-001 |
| M07-G04 | Data anterior a 26/05/2024 | Fora de cobertura temporal: revisió. | politica_interna | P-M07-001 |
| M07-G05 | Recerca, altra via o via especial al·legada | Revisió específica; tercers null. | politica_interna | MDR art. 52(8), 62–82, 59, 120 (derivació, no implementats) |
| M07-O01 | Via ordinària MDR IIa/IIb/III | Organisme notificat requerit. | normativa | MDR art. 52(3),(4),(6) |
| M07-O02 | Via ordinària MDR I | Organisme notificat si estèril, mesura o instrument quirúrgic reutilitzable; altrament no. | normativa | MDR art. 52(7) |
| M07-H00 | Via in house | Avaluar totes les condicions aplicables. Fals: via no acreditada i revisió. Desconegut: pendent. | normativa | MDR art. 5(5) |
| M07-H15 | Totes les condicions in house aplicables verificades | Via in house sustentada pels fets; sense organisme notificat sota aquesta excepció. | normativa | MDR art. 5(5) |

## Condicions de la via in house

| ID | Camp | Pregunta | Evidència | Article MDR | Aplicabilitat |
|---|---|---|---|---|---|
| M07-H01 | institucio_ue | És una institució sanitària establerta a la UE? | Identificació jurídica i finalitat institucional. | 5(5), paràgraf inicial | sempre |
| M07-H02 | fabricacio_us_intern | La institució fabrica i utilitza el producte exclusivament dins la mateixa institució? | Procés de desenvolupament/fabricació, usuaris i límits d’ús; incloure ús remot. | 5(5), paràgraf inicial | sempre |
| M07-H03 | sense_transferencia | S’acredita que no es transfereix a una altra entitat jurídica? | Entitats jurídiques, contractes i distribució. | 5(5)(a) | sempre |
| M07-H04 | escala_no_industrial | S’ha justificat que la fabricació no és a escala industrial? | Volum, procés, organització i justificació revisada. | 5(5), darrer paràgraf | sempre |
| M07-H05 | annex_i | S’ha revisat el compliment dels requisits aplicables de l’annex I? | Matriu de requisits, proves, riscos i justificacions revisades. | 5(5), paràgraf inicial; annex I | sempre |
| M07-H06 | qualitat | La fabricació i ús estan coberts per un sistema de qualitat adequat? | Sistema de qualitat, abast, responsables i registres. | 5(5)(b) | sempre |
| M07-H07 | equivalent | Està documentat que un producte equivalent disponible no cobreix adequadament la necessitat? | Necessitat clínica, cerca de mercat i comparació de rendiment. | 5(5)(c) | equivalent |
| M07-H08 | autoritat | Està coberta la informació a l’autoritat competent quan la requereixi? | Procediment i, si hi ha requeriments, resposta documentada. | 5(5)(d) | sempre |
| M07-H09 | declaracio_publica | Existeix la declaració pública amb tots els elements exigits? | URL/còpia: entitat i adreça, identificació del dispositiu, annex I i justificacions. | 5(5)(e) | sempre |
| M07-H10 | documentacio | La documentació permet entendre instal·lacions, procés, disseny, rendiment i finalitat? | Expedient tècnic amb evidències suficients per a l’autoritat. | 5(5)(f) | documentacio |
| M07-H11 | fabricacio_documentada | S’han adoptat les mesures per fabricar d’acord amb la documentació exigible? | Controls de fabricació i alliberament. | 5(5)(g) | sempre |
| M07-H12 | seguiment | Es revisa l’experiència clínica i s’adopten les accions correctives necessàries? | Pla, registres disponibles i procediment d’accions correctives. | 5(5)(h) | sempre |
| M07-H14 | marc_nacional | Una revisió experta acredita que les exigències i restriccions nacionals aplicables estan resoltes? | Informe jurídic/regulador amb jurisdicció, fonts, data i condicions; no basta dir «Espanya». | 5(5), penúltim paràgraf | sempre |
