# M06 — Comprovació del lliurable

17/09/2026 · especificació 0.1.0.

Registre de la fase documental inicial. Posteriorment s’ha implementat M06; consulteu la [verificació tècnica actual](verificacio-tecnica.md). Les observacions següents descriuen l’estat anterior a aquella implementació.

- JSON de taules, formulari, casos i fonts llegibles; identificadors sense duplicats.
- 44 regles, 38 preguntes i 46 casos sintètics de disseny.
- Les referències de preguntes i casos corresponen a regles existents; cada regla apunta a una font registrada.
- Totes les 44 regles apareixen en almenys una expectativa dels casos. Això és cobertura documental, no execució ni cobertura de branques del futur codi.
- Les cinc empremtes SHA-256 concorden amb els PDF conservats.
- Els enllaços locals dels documents del mòdul i del registre de fonts s’han comprovat.
- Les 23 proves del motor M05 passen, inclosos els 22 escenaris i la comprovació d’integritat del paquet existent.

M06 encara no té proves executables ni resultats de classificació generats per codi. Cal implementar-lo, ampliar combinacions i entrades adverses, i contrastar les expectatives amb revisors. Cap comprovació documental o tècnica aprova el contingut jurídic.
