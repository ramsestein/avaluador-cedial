# Entrada M16 — M16-2.0 (motor 0.2.0)

L’entrada conté `schema_version`, `expedient`, `data_avaluacio`, `unitat`, `entrada_m15`, `resultat_m15_sha256`, `resultats`, `bloquejos`, `politica_conclusio`, `plantilla_versionada` i `seguiment`.

M16 recalcula M15 a partir de `entrada_m15` i comprova que el resultat coincideix amb `resultat_m15_sha256`. `resultats` recull l’abast d’altres mòduls i no pot contenir `m15`. M16 només prepara un esborrany traçable si M15 ha acabat conforme i la política i la plantilla estan aprovades.

Una política o una plantilla compta com a aprovada si està declarada `aprovat` i el seu `id` i la seva `versio` figuren a `politiques_aprovades` o `plantilles_aprovades` de `disseny/M16-proposta-dictamen/taules-decisio.json`, dins del paquet M16 bloquejat. En aquesta versió no n’hi ha cap de registrada.

La sortida manté `valoracio_pendent` i no pot representar una decisió CEDIAL.

## Canvis de la versió 0.2.0

- M15 es recalcula amb empremta; ja no s’accepta un `resultats.m15` escrit a mà.
- L’aprovació de la política i la plantilla es comprova contra el registre bloquejat.
- El paquet M16 fixa l’empremta del paquet M15. El lock anterior es conserva a `versions/0.1.0/`.
