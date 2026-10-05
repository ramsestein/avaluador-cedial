# M11 — Alt risc per via de producte

Prototip executable no aprovat. M11 rep M07, M09 i M10 per examinar la via de l’article 6(1) de l’AI Act.

La classificació exigeix **dues condicions acumulatives**: el sistema d’IA ha de ser el producte o un component de seguretat d’un producte cobert per legislació d’harmonització de l’annex I, i el producte ha d’estar subjecte a una avaluació de conformitat per tercer. M07 aporta només la dada MDR/IVDR de tercers; no permetrà concloure per si sol que el component és de seguretat.

M11 retornarà les dues condicions per separat, amb `alt_risc_via_producte` com a resultat derivat. Una dada absent o una incompatibilitat amb M07 retornarà pendent o revisió experta. Un indici no resolt de M10 bloquejarà el resultat com a no favorable.

## Fonts

- [AI Act, article 6](https://eur-lex.europa.eu/legal-content/EN/ALL/?uri=CELEX:32024R1689).
- [Servei oficial: productes regulats d’alt risc](https://ai-act-service-desk.ec.europa.eu/en/high-risk-ai-regulated-products).
- [MDCG 2025-6, interacció MDR/IVDR i AI Act](../../referencies/fitxes/REF-DOC-006.md), pendent de verificació específica.

No examina la via de l’annex III: correspon a M12.
