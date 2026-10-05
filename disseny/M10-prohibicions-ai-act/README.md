# M10 — Cribratge de pràctiques prohibides

Prototip executable 0.1.0, pendent d’aprovació. M10 recalcula M09 per a la mateixa unitat i fa un cribratge prudent de les pràctiques de l’article 5.

Una coincidència no es tractarà com una infracció confirmada. Retornarà `indici` i derivarà a revisió experta, amb un bloqueig perquè els mòduls de risc o dictamen no presentin el cas com a favorable. Només uns fets revisats que descartin cada indicador material permetran retornar `sense_indici_identificat`.

## Cobertura prevista

| Article | Indicador de cribratge | Tractament inicial |
|---|---|---|
| 5(1)(a) | Manipulació o engany susceptible de dany significatiu | Indici i revisió |
| 5(1)(b) | Explotació de vulnerabilitats amb dany significatiu | Indici i revisió |
| 5(1)(c) | Puntuació social amb tractament perjudicial indegut | Indici i revisió |
| 5(1)(d) | Predicció individual de delicte només per perfil/trets | Indici i revisió |
| 5(1)(e) | Raspallat no dirigit per bases de reconeixement facial | Indici i revisió |
| 5(1)(f) | Inferència d’emocions a feina o educació | Revisar finalitat mèdica o de seguretat |
| 5(1)(g) | Categorització biomètrica per inferir atributs sensibles | Revisar l’excepció de dades lícitament adquirides per etiquetar o filtrar |
| 5(1)(h) | Identificació biomètrica remota en temps real, espai públic i aplicació de la llei | Revisar excepció, necessitat i autorització; no resoldre-la automàticament |

## Fonts

- [AI Act, article 5](../../referencies/fitxes/REF-DOC-007.md).
- [Guia de pràctiques prohibides](../../referencies/fitxes/REF-DOC-021.md), pàgines PDF 6–15, especialment paràgrafs 7–36.

M10 no classificarà alt risc, transparència, GPAI, rols ni obligacions. Aquestes dimensions continuen separades en M11–M14.
