# Entrada M08 — M08-1.0

Prototip local no aprovat. M08 és una funció determinista sobre una unitat, fets revisats i un paquet de fonts fixat; no consulta la xarxa ni models generatius.

Camps obligatoris, sense altres camps: `schema_version` = `M08-1.0`, `expedient`, `data_avaluacio`, `unitat`, `evidencies`, `fets`, `models`. `unitat` té els sis textos M05: `id`, `solucio`, `versio`, `funcio`, `finalitat`, `context_us`. M08 no accepta un resultat M05 com a prova perquè la qualificació de software sanitari MDR i la qualificació d’IA són independents.

Cada evidència té `id`, `referencia` i `localitzador`, no buits i amb IDs únics. Cada fet és una observació amb `valor`, `estat`, `evidencies`, `revisor`, `data_revisio`, `justificacio`. Estats: `verificat`, `declarat`, `desconegut`, `contradictori`. Un valor verificat exigeix evidència, revisor, justificació i data no posterior a l’avaluació. `desconegut` exigeix valor nul. Declarat no es tracta com verificat.

Fets booleans: `unitat_delimitada`, `arquitectura_descrita`, `sistema_maquina`, `autonomia`, `adaptabilitat`, `objectius`, `inferencia`, `sortida`, `influencia_entorn`, `models_integrats`. `tecnica` és un dels valors del formulari M08. Un fet pot ser absent: és desconegut si resulta necessari.

`models` és una llista. Si `models_integrats` és verificat `false`, ha de ser buida. Si és `true`, cada model exigeix `id`, `nom`, `versio`, `procedencia`, `tipus`, `funcio` i una observació `revisio` booleana. `tipus` és `aprenentatge_automatic`, `logica_coneixement`, `model_fundacional`, `altre` o `desconegut`; `procedencia` és `propi`, `proveidor_extern`, `codi_obert`, `API_externa` o `desconegut`. M08 no decideix GPAI.

`estat` és `sistema_ia`, `no_sistema_ia`, `pendent_informacio` o `revisio_experta`. En els dos primers casos `es_sistema_ia` és booleà; en els altres és null. Una sortida `no_sistema_ia` es limita a l’arquitectura revisada, la versió i la finalitat declarades; no decideix l’àmbit de l’AI Act, que correspon a M09.

El paquet inclou taula, formulari, contracte, política, manifest de fonts i PDF de les directrius. El text legal local de l’AI Act continua pendent de conservar, fet registrat en els límits. El lock no es regenera automàticament: un canvi requereix revisió, versió i proves.
