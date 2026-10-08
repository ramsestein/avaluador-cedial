# P-M06-003 — Cribratge MDR derivat per a software mèdic

Data: 08/10/2026 · estat: proposta pendent d'aprovació reguladora i institucional. Complementa P-M06-001 i P-M06-002.

## Decisió

M06 cobreix software mèdic MDR independent i software mèdic que controla o influencia altres dispositius MDR. El formulari del peticionari no demana classificar manualment cadascuna de les 22 regles. M06-Q12 és una traça generada pel revisor/motor a partir dels fets M06 revisats.

El cribratge conserva les 24 claus internes: Regles 1–22, amb 11a, 11b i 11c. Les observacions automàtiques porten estat `derivat`, origen i identificador de derivació; no equivalen a una verificació humana.

Quan la relació amb un dispositiu no està resolta o s’indica control/influència, el formulari demana a M06-Q39 una descripció funcional concreta i referències a documentació tècnica. Aquesta dada es conserva per al revisor com a material documental; no és una qualificació del peticionari ni una entrada classificatòria autònoma del motor. Si no permet descartar o confirmar una excepció, el revisor manté el punt pendent i demana aclariments o el deriva a revisió experta.

- Regles 1–10, 12, 14 i 16–21: es deriven com a no aplicables a la unitat software, perquè no se li atribueixen característiques físiques o funcions materials pròpies d'un dispositiu. Si el software controla o influencia un dispositiu, la classe acreditada d'aquest dispositiu s'avalua separadament pel punt 3.3 d'implementació de l'annex VIII.
- Regles 11a, 11b, 11c, 13, 15 i 22: es deriven dels fets clínics revisats. Les mancances o contradiccions continuen bloquejant una conclusió.
- Una excepció documental o una altra regla potencialment aplicable es pot marcar com a aplicable, amb evidència i justificació; el motor la deriva a revisió experta quan no està coberta per una regla executable.

La classe del software amb finalitat mèdica pròpia es calcula segons la seva finalitat prevista. Si també controla o influencia un dispositiu, la classe proposada no pot ser inferior a la del dispositiu controlat. Si només controla/influencia, el motor exigeix la classe acreditada del dispositiu. Quan concorrin diverses regles, es conserva la classe més alta aplicable.

## Fonament i límits

El MDR Annex VIII, punts 3.3 i 3.5, regula la relació de software amb dispositius i l'aplicació de la regla més estricta. MDCG 2019-11 rev.1 indica que cal considerar les regles d'implementació i les regles de classificació pertinents per MDSW; MDCG 2021-24 rev.1 tracta, entre d'altres, software anticonceptiu sota Regla 15 i sistemes terapèutics amb diagnòstic integrat sota Regla 22.

La derivació és una política operativa del prototip, no una interpretació jurídica aprovada. No substitueix la delimitació del producte, l'avaluació de la finalitat prevista, la classificació del dispositiu controlat ni la revisió experta de casos no coberts. El prototip continua no aprovat per a dictàmens.

## Efectes sobre el contracte

El motor continua rebent el cribratge MDR complet per preservar la traçabilitat. Accepta `derivat` només en observacions del cribratge, amb origen i derivació explícits. Els fets clínics i la classe del dispositiu controlat requereixen les evidències i metadades de revisió habituals. Les pantalles de peticionari i revisor no converteixen una declaració en una observació verificada.

## Validació pendent

Cal validar amb assessorament regulador expert la derivació per abast, especialment l’exclusió operativa de les Regles 9 i 10 quan el software controla o influencia equips: MDCG 2019-11 rev.1 les tracta entre les regles que poden ser pertinents per a MDSW en determinats escenaris. També cal revisar productes combinats, imatge diagnòstica, finalitats terapèutiques, Regles 15 i 22 i possibles regles fora de cobertura. Les proves tècniques només demostren coherència del prototip.
