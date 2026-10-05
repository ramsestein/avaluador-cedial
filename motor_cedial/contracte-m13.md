# Entrada M13 — M13-1.0

Prototip no aprovat. L’entrada conté, sense altres camps: `schema_version`, `expedient`, `data_avaluacio`, `unitat`, `entrada_m08`, `sha_m08`, `entrada_m09`, `sha_m09`, `entrada_m10`, `sha_m10`, `evidencies` i `fets`.

Cada fet és una observació amb els estats `verificat`, `declarat`, `desconegut` o `contradictori`. Els fets verificats requereixen valor booleà, almenys una evidència, revisor, data i justificació. L’entrada recalcula els antecedents i en comprova les empremtes SHA-256.

La sortida només conté disparadors de revisió. No és una llista d’obligacions, una qualificació GPAI, una determinació de rol ni un dictamen CEDIAL.
