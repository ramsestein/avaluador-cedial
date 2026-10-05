# Entrada M14 — M14-1.0

L’entrada té exactament `schema_version`, `expedient`, `data_avaluacio`, `unitat`, `resultats_parcials`, `fase`, `rols_revisats`, `paquet_obligacions` i `dates_rellevants`.

M14 només pot compondre obligacions quan el paquet aportat està identificat, íntegre i aprovat institucionalment. En absència d’aquest paquet, retorna `pendent_informacio` i una matriu buida.
