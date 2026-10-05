# Entrada M10 — M10-1.0

Prototip no aprovat. Camps exactes: `schema_version`, `expedient`, `data_avaluacio`, `unitat`, `entrada_m09`, `resultat_m09_sha256`, `evidencies`, `fets`. Recalcula M09 i exigeix la mateixa unitat, expedient i una data no anterior.

Cada fet és una observació booleana amb el mateix contracte que M09. Els fets declarats, desconeguts, absents o contradictoris no permeten concloure absència d’indici. Els camps d’excepció només són materials si s’ha acreditat l’indicador corresponent.

M10 retorna `sense_indici_identificat`, `indici_prohibicio`, `pendent_informacio`, `revisio_experta` o `no_aplicable`. `indici_prohibicio` no és una infracció confirmada: manté `bloqueig_resolutiu=true` fins a revisió experta.
