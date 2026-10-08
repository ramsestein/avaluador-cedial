# P-M06-001 — Classificació MDR amb candidates i tancament explícit

Data: 08/10/2026 · versió 0.2.0 · estat: proposta pendent de revisió. Abast vigent: [P-SCOPE-001](P-SCOPE-001-software-mdr-only.md).

## Decisió

M06 classifica software sota MDR. Només proposa una classe després de recalcular M05, comprovar la identitat de la unitat i revisar el cribratge complet de l'annex VIII MDR. Les candidates no són classe final mentre hi hagi fets pendents o contradictoris.

Si M05 retorna `fora_abast` o `no_aplicable`, M06 retorna `no_aplicable` sense classe. No es pressuposa que el cas sigui MDR per defecte. Els camps que no pertanyen a l’esquema MDR es rebutgen.

## Fonament i límits

- La classe més alta entre regles MDR aplicables deriva de l'annex VIII, punt 3.5.
- La classificació pròpia dels accessoris i la relació de control segueixen l'annex VIII, punts 3.2–3.3.
- El mínim de classe per a software MDR amb finalitat pròpia i control es tracta segons MDCG 2019-11, secció 4.1; és una interpretació de guia.
- Regles MDR fora de la cobertura detallada requereixen revisió experta; no s'assigna automàticament una classe residual per absència de dades.
- La informació per decidir, els impactes i el monitoratge exigeixen fets revisats, no una puntuació genèrica de risc.

## Classe prèvia i versions

La classe prèvia es contrasta amb producte, versió, finalitat, regles i document. M06 recalcula i compara; una discrepància exigeix revisió i no modifica automàticament el document anterior. El paquet M06 fixa les seves pròpies fonts i dependència de M05.

## Validació pendent

Els casos sintètics i les proves del motor cobreixen la implementació MDR activa i la salvaguarda fora d'abast. La verificació tècnica no valida jurídicament les regles ni s'estén a vies fora de cobertura.
