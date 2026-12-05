# Entrada M15 — M15-2.0 (motor 0.2.0)

L’entrada conté `schema_version`, `expedient`, `data_avaluacio`, `unitat`, `entrada_m14`, `resultat_m14_sha256`, `evidencies`, `revisions` i `derivacions`.

M15 recalcula M14 a partir de `entrada_m14` i comprova que el resultat coincideix amb `resultat_m14_sha256`. Les obligacions a verificar són les de la matriu M14 recalculada; l’entrada no en pot afegir. Cada revisió s’ha de referir a una obligació d’aquesta matriu. Si M14 no està resolt o la matriu és buida, M15 retorna `pendent_informacio` amb `matriu_obligacions_m14`. L’expedient i la unitat han de coincidir amb els de M14.

Cada obligació ha d’estar identificada, tenir criteri d’acceptació i declarar les evidències requerides. M15 no pot convertir una absència d’evidència en conformitat.

La sortida és una verificació de cobertura documental. `revisio_experta` indica una contradicció o un incompliment declarat; `pendent_informacio` indica informació o revisió que falta. No és un dictamen CEDIAL.

## Canvis de la versió 0.2.0

- El camp `obligacions` se substitueix per `entrada_m14` i `resultat_m14_sha256`.
- El paquet M15 fixa l’empremta del paquet M14.
- El lock anterior es conserva a `versions/0.1.0/` per consultar-ne les empremtes.
