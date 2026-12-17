# P-M16-003 — Registre del sistema i del seu ús en la via Annex III

- **Estat:** proposta pendent d’aprovació institucional.
- **Data:** 20/11/2026.
- **Abast:** M16 — proposta de dictamen per a software comercialitzat declarat a la via Annex III.
- **Font normativa revisada:** Reglament (UE) 2024/1689, articles [26.8](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-26) i [49.3–49.5](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-49), text del portal oficial AI Act Service Desk consultat el 20/11/2026. Cal tornar a verificar la vigència abans d’aprovar la regla.

## Decisió funcional proposada

El revisor comprova si el sistema d’IA d’alt risc que es vol desplegar correspon a la fitxa del registre indicada pel sol·licitant. Contrasta l’identificador, el nom, la versió, el proveïdor i la finalitat prevista. El resultat es conserva a `resultats.revisio_comercial.entrades.validacio_registre_ia_alt_risc.registre_correspon_producte` amb valors `si`, `no` o `no_es_pot_determinar`.

Si `resultats.revisio_comercial.cas` és `annex_iii`, M16 incorpora `M16-CI-002` a les condicions de la proposta:

> Si el sistema es confirma com a IA d’alt risc de l’annex III, abans de posar-lo en servei o utilitzar-lo l’hospital, com a entitat pública, ha de verificar que correspon al registre del sistema. Quan sigui aplicable l’article 49.3, s’ha de registrar com a desplegador, seleccionar el sistema i registrar-ne l’ús a la base de dades de la UE. Per als sistemes del punt 2 de l’annex III, cal comprovar el registre nacional previst a l’article 49.5. L’ús queda condicionat a aquesta comprovació i a les obligacions aplicables de l’article 26.8.

- Resultat `si`: la comprovació del registre no afegeix un pendent; la condició d’inscripció de l’ús continua a la proposta.
- Resultat `no`: afegeix `registre_ia_alt_risc_no_coincident` a `proposta.pendents` i impedeix una proposta preparada.
- Resultat absent o `no_es_pot_determinar`: afegeix `registre_ia_alt_risc_confirmat` i impedeix una proposta preparada.

## Límits

La selecció de la via Annex III és una declaració del sol·licitant; aquesta regla no confirma per si sola la classificació d’alt risc ni acredita que l’hospital ja hagi registrat l’ús. L’article 49.3 exceptua el punt 2 de l’annex III, per al qual l’article 49.5 preveu registre nacional. El calendari d’aplicació i la via concreta de registre s’han de comprovar abans de convertir aquesta proposta en criteri institucional aprovat. M16 no emet el dictamen CEDIAL.
