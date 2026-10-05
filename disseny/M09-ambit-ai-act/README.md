# M09 — Àmbit i exclusions de l’AI Act

Prototip executable 0.1.0, pendent d’aprovació. Recalcula M08 per a la mateixa unitat i determina un àmbit territorial i les exclusions de l’article 2 que estan dins de la seva cobertura.

- [Taules de decisió](taules-decisio.json): 11 regles, fonts i localitzadors.
- [Formulari estructurat](formulari.json): 16 preguntes per revisar actors, territori i exclusions.
- [Contracte executable](../../motor_cedial/contracte-m09.md).
- [Política de disseny](../decisions/P-M09-001-ambit.md).
- [Verificació documental](../../referencies/04_notes/verificacio-m09-2026-09-19/README.md).

M09 només retorna `dins_ambit`, `fora_ambit_territorial`, una exclusió concreta, `pendent_informacio`, `revisio_experta` o `no_aplicable_no_sistema_ia`. Una exclusió queda sempre limitada a l’activitat, finalitat o actor verificat; no avala el sistema per a usos posteriors. Les proves en condicions reals, els usos mixtos i les exclusions incompatibles es deriven a revisió experta.

No examina encara l’article 5, alt risc, l’exempció de programari de codi obert, GPAI, rols ni obligacions. Aquests elements depenen de M10–M14.
