# Entrada M09 — M09-1.0

Prototip local no aprovat. M09 és una funció determinista que recalcula M08, comprova que tracta la mateixa unitat i aplica un paquet de fonts fixat. No consulta la xarxa ni cap model generatiu.

Camps obligatoris, sense altres camps arrel: `schema_version` = `M09-1.0`, `expedient`, `data_avaluacio`, `unitat`, `entrada_m08`, `resultat_m08_sha256`, `evidencies`, `fets`.

`entrada_m08` ha de complir el contracte M08. L’empremta és `m05.digest(m08.evaluate(entrada_m08))`; la data M09 no pot precedir M08 i l’expedient/unitat han de coincidir. No s’accepta un resultat M08 declarat, modificat o calculat fora del paquet actual.

Cada fet és una observació amb `valor`, `estat`, `evidencies`, `revisor`, `data_revisio`, `justificacio`. Els estats són `verificat`, `declarat`, `desconegut` o `contradictori`. Un fet verificat requereix una evidència existent, revisor, justificació i data no posterior a l’avaluació. `desconegut` exigeix valor nul. Un fet absent o declarat és pendent; no s’interpreta com fals.

Tots els camps M09 són booleans. Els resultats són `dins_ambit`, `fora_ambit_territorial`, `exclusio_militar_defensa_seguretat`, `exclusio_cooperacio_tercer_pais`, `exclusio_recerca_premercat`, `exclusio_recerca_cientifica`, `pendent_informacio`, `revisio_experta` o `no_aplicable_no_sistema_ia`. Les exclusions descriuen només la finalitat, activitat o actor revisat; no resolen usos futurs o diferents.

Precedència: conflicte/revisió experta, informació pendent, no aplicable, exclusió acreditada i resultat d’àmbit. Una prova en condicions reals, un ús mixt militar/defensa/seguretat o una garantia insuficient de cooperació internacional sempre requereixen revisió. L’activitat personal no professional només s’anota com a exclusió parcial de les obligacions del desplegador.

M09 no aplica encara l’article 2(12), l’article 5, alt risc, GPAI, rols ni obligacions. El lock es fixa en publicar aquesta versió; no hi ha regeneració automàtica ni actualització normativa automàtica.
