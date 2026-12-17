# Entrada M16 — M16-2.0 (motor 0.4.0)

L’entrada conté `schema_version`, `expedient`, `data_avaluacio`, `unitat`, `entrada_m15`, `resultat_m15_sha256`, `resultats`, `bloquejos`, `politica_conclusio`, `plantilla_versionada` i `seguiment`.

M16 recalcula M15 a partir de `entrada_m15` i comprova que el resultat coincideix amb `resultat_m15_sha256`. `resultats` recull l’abast d’altres mòduls i no pot contenir `m15`. M16 només prepara un esborrany traçable si M15 ha acabat conforme i la política i la plantilla estan aprovades.

Una política o una plantilla compta com a aprovada si està declarada `aprovat` i el seu `id` i la seva `versio` figuren a `politiques_aprovades` o `plantilles_aprovades` de `disseny/M16-proposta-dictamen/taules-decisio.json`, dins del paquet M16 bloquejat. En aquesta versió no n’hi ha cap de registrada.

La sortida manté `valoracio_pendent` i no pot representar una decisió CEDIAL.

Per a la clàusula interna `M16-CI-001`, M16 consulta `resultats.revisio_comercial.entrades.validacio_adequacio_us_hospitalari.context_i_finalitat_alineats`. El valor `si` incorpora la clàusula a `proposta.condicions`; qualsevol altre valor afegeix el pendent `adequacio_us_hospitalari_confirmada`. Els expedients antics sense aquest resultat es tracten com a pendents.

Per a la via `resultats.revisio_comercial.cas == annex_iii`, M16 incorpora `M16-CI-002` a `proposta.condicions` per deixar explícit el registre del sistema i del seu ús per l’hospital, quan s’apliqui l’article 49.3 del Reglament (UE) 2024/1689. El punt 2 de l’annex III segueix el registre nacional de l’article 49.5. La comprovació humana es llegeix de `resultats.revisio_comercial.entrades.validacio_registre_ia_alt_risc.registre_correspon_producte`: `si` no afegeix pendent, `no` afegeix `registre_ia_alt_risc_no_coincident`, i qualsevol altre valor afegeix `registre_ia_alt_risc_confirmat`. Aquest resultat no prova que el registre d’ús de l’hospital ja s’hagi practicat ni converteix la proposta en dictamen aprovat. Regla proposada a [P-M16-003](../disseny/decisions/P-M16-003-registre-annex-iii.md).

## Canvis de la versió 0.4.0

- Incorpora les clàusules internes `M16-CI-001` i `M16-CI-002` de la versió 0.3.0 de la branca de l’equip (commit `d424dba`), amb les decisions `P-M16-002` i `P-M16-003` dins del paquet. L’entrada continua sent `M16-2.0`: la revisió comercial va a `resultats.revisio_comercial` i M15 continua arribant per `entrada_m15`.
- El lock 0.2.0 es conserva a `versions/0.2.0/`.

## Canvis de la versió 0.2.0

- M15 es recalcula amb empremta; ja no s’accepta un `resultats.m15` escrit a mà.
- L’aprovació de la política i la plantilla es comprova contra el registre bloquejat.
- El paquet M16 fixa l’empremta del paquet M15. El lock anterior es conserva a `versions/0.1.0/`.
