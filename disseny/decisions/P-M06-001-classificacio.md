# P-M06-001 — Classificació amb candidates i tancament explícit

Data: 17/09/2026 · versió 0.1.0 · estat: proposta pendent de revisió.

## Decisió

M06 separarà l’activació de regles de l’emissió de la classe proposada. Cada regla pot aportar una candidata; només el cribratge complet permet tancar el resultat. Les dades desconegudes no es tractaran com a negatives. Aquest comportament és una política tècnica proposada per evitar conclusions sense fonament suficient.

La primera implementació detallada es limitarà a software. La resta de regles no s’eliminarà del cribratge: s’hi registrarà aplicabilitat, no aplicabilitat o revisió pendent. Els casos fora de cobertura es derivaran, conservant els càlculs parcials.

## Fonament i límits

- La prioritat de la classe més alta deriva de MDR Annex VIII 3.5 i IVDR Annex VIII 1.7–1.9.
- La classificació pròpia dels accessoris i la relació de control provenen de MDR 3.2–3.3 i IVDR 1.2–1.4.
- El mínim de classe en software MDR amb finalitat pròpia i control segueix MDCG 2019-11, secció 4.1. És una interpretació de guia identificada com a tal.
- La derivació de combinacions IVDR amb finalitat pròpia/control, Regla 5, materials de control i altres regles encara no codificades és un límit d’aquesta implementació, no una prohibició ni una excepció de la normativa.
- La informació per decidir, el perjudici possible, el monitoratge i les característiques dels assajos necessiten justificació revisada. Una puntuació genèrica de «risc baix/mitjà/alt» no substitueix aquests fets.

## Classe ja determinada

Es conserva la classificació aportada i se’n comprova la correspondència amb producte, versió i finalitat. La primera versió recalcula i compara; la reutilització sense recalcular queda per a una política posterior de M03. Una discrepància no anul·la automàticament el document aportat ni autoritza a canviar-lo.

## Versions

M06 té especificació i verificació documental pròpies. No modifica les fonts fixades ni el lock de M05. Les dues guies noves s’afegeixen amb nom de versió i empremta; les versions anteriors es conserven. El futur paquet executable haurà de congelar les dependències que utilitzi. Aprovar un paquet continua sent una actuació humana registrada; una empremta només en comprova el contingut.

## Alternatives descartades

No s’adopta l’assignació per nom de patologia, per presència d’IA, per ús hospitalari, per entorn de laboratori o per supervisió humana. Aquests elements poden informar la valoració, però no substitueixen les condicions de les regles.

## Validació pendent

Els 46 casos són expectatives de disseny. Cal convertir-los a proves del motor, ampliar casos de combinacions i errors d’entrada i validar casos anonimitzats amb revisors CEDIAL. La verificació tècnica del paquet M05 no es transfereix a M06.
