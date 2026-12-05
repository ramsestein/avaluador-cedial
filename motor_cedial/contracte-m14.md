# Entrada M14 — M14-1.0 (motor 0.2.0)

L’entrada té exactament `schema_version`, `expedient`, `data_avaluacio`, `unitat`, `resultats_parcials`, `fase`, `rols_revisats`, `paquet_obligacions` i `dates_rellevants`.

M14 només pot compondre obligacions quan el paquet aportat està identificat, íntegre i aprovat institucionalment. Un paquet només compta com a aprovat si el seu `id` i la seva `versio` figuren a `paquets_aprovats` de `disseny/M14-obligacions/taules-decisio.json`, que forma part del paquet M14 bloquejat. Declarar `"estat": "aprovat"` a l’entrada no ho acredita: en aquest cas el resultat afegeix `paquet_declarat_aprovat_no_registrat` a les obligacions pendents.

Una matriu buida no significa absència d’obligacions. M14 només retorna `resolt` amb una matriu d’obligacions composta. En aquesta versió no hi ha regles executables ni paquets registrats: el resultat sempre és `pendent_informacio`, amb `bloqueig_resolutiu`.

## Canvis de la versió 0.2.0

- L’aprovació del paquet es comprova contra el registre bloquejat, no contra l’entrada.
- Un paquet registrat sense regles executables no resol M14.
- El lock anterior es conserva a `versions/0.1.0/` per consultar-ne les empremtes.
