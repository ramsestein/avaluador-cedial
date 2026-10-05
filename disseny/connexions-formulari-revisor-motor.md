# Connexions formulari → revisor → motor

04/10/2026 · Implementació parcial, paquets normatius pendents d’aprovació.

La declaració original es conserva. El revisor documenta el valor interpretat, estat, evidència, revisor, data i justificació. Els valors decisoris són booleans, enumeracions o registres tipats; noms, context i justificacions continuen sent text. Un registre revisat complet no substitueix els contractes dels mòduls ni els seus antecedents i empremtes.

## Identitat heretada M05 → M06

Q01 del formulari proporciona la identitat estructurada de la unitat (`id`, `solucio`, `versio`, `funcio`, `finalitat`, `context_us`). No s’ha de confondre amb el fet booleà `unitat_delimitada`. M06-Q01 no demana tornar a redactar aquesta identitat: el revisor compara la identitat heretada amb la declaració de M06 i marca `coincident`, `discrepància` o `pendent`. Les diferències de redacció no són discrepàncies; els canvis materials de versió, funció, finalitat, població o context sí que ho són. Si hi ha discrepància, no es reutilitza automàticament la qualificació M05.

```text
Q01 → unitat estructurada
M06-Q01 → comprovació de continuïtat de la unitat
unitat_delimitada → fet booleà separat per al motor M05
```

## Connexió d’actors i rols implementada

```mermaid
flowchart TD
    Q02["Q02 · Text: qui defineix, desenvolupa, subministra i utilitza"] --> R["Revisor · Actors + rols per règim + evidències"]
    R --> M04["M04 · Valida inventari i revisions"]
    M04 --> M07["M07 · Fabricant, responsabilitats i via"]
    M04 --> M09["M09 · Actors i àmbit territorial"]
    M04 --> M13["M13 · Sistema i models: rols diferenciats"]
    M04 --> M14["M14 · Obligacions per actor i règim"]
    M06["M06 · Classe MDR/IVDR"] --> M07
    M07 --> M11["M11 · Alt risc IA per producte"]
    M10["M08–M10 · Sistema IA, àmbit i prohibicions"] --> M11
    M11 --> M14
```

El traspàs M04 és un resultat parcial amb rols revisats i punts pendents, no una entrada executable dels descendents. El revisor exporta l’entrada executable M04 per separat. M04 no assigna rols amb inferència sobre text: valida els escollits i fonamentats pel revisor i conserva la font legal de cadascun.

| Punt | Dada que es conserva/transfereix | Base de referència | Què cal revisar addicionalment |
|---|---|---|---|
| Q02 → M04 | Actors, activitat, entitat, país; rols discrets per règim | AI Act art. 3(3)–(8); MDR art. 2(30), (32)–(37); IVDR art. 2(23), (25)–(30) | Cada element de la definició, activitat efectiva, marca i autoritat d’ús; no deduir rol del fet de ser peticionari |
| M04 → M07 | Rols producte i responsabilitats | MDR/IVDR art. 5(5), MDR art. 52, IVDR art. 48 | Mateixa unitat, classificació M06, via, tercers i condicions in house; no marcar `rol_revisat` sense aquesta revisió |
| M04 → M09 | Actors i rols IA | AI Act art. 2(1), 3 | Lloc d’establiment, mercat, servei, ús de sortides i exclusions; no inferir UE del nom de l’entitat |
| M04 → M13 | Rols IA per unitat | AI Act art. 3(3), (63), (68), 50–55 (apartats d’obligacions pendents de revisió completa) | Separar proveïdor de model i de sistema; integrar GPAI no converteix automàticament en proveïdor del model |
| M07 + M08–M10 → M11 | Producte, requisit de tercer, sistema/component de seguretat, àmbit | AI Act art. 6(1), annex I | Dues condicions acumulatives; la classe MDR per si sola no és la conclusió IA |
| M04 + M07 + M10–M13 → M14 | Rols per actor/règim, classificacions, fase i dates | Paquet d’obligacions versionat; P-M14-001 | M14 continua sense matriu normativa aprovada; no concloure absència d’obligacions amb matriu buida |
| Canvis → revisió de M04 | Marca, modificació, finalitat i activitats | AI Act art. 25(1), (3); MDR/IVDR art. 16(1)–(2) | Examinar condicions i excepcions; no canvi automàtic del rol a partir d’una etiqueta d’integració |

## Abast de la implementació

- Q02: editor d’actors i rols amb criteris de fonts, estat i evidència per fila; declaració original conservada.
- Entrada M04: exportació compatible amb el validador; múltiples rols separats i combinacions limitades per règim.
- Resultat M04: revisats, pendents, contradiccions, fonts i traspassos parcials.
- Pipeline: reconeix entrada M04 i proposa executar-la; no executa Python al navegador ni fabrica entrades dels descendents.
- M05: exportació limitada als seus fets reconeguts; Q02 es conserva a la base completa i s’exporta per M04.
- Identitat M05/M06: Q01 es conserva com a identitat estructurada; M06-Q01 només en comprova la coincidència i `unitat_delimitada` queda separat com a fet executable.
- Resta d’objectes complexos: s’han de validar amb el contracte del mòdul; aquesta connexió no els normalitza automàticament.

## Fonts i revisió

Consulta el [catàleg canònic](../referencies/cataleg-fonts.json), les fitxes [MDR](../referencies/fitxes/REF-DOC-001.md), [IVDR](../referencies/fitxes/REF-DOC-002.md) i [AI Act](../referencies/fitxes/REF-DOC-007.md), el [registre de lectura M04](../referencies/04_notes/verificacio-m04-2026-10-04.md) i el [catàleg de criteris de rol](M04-actors-rols/criteris-rols.json). No s’han aprovat obligacions o classificacions noves en aquesta connexió. El càlcul es basa en fitxers versionats locals; la web s’utilitza només per revisió documental.
