# Revisor CEDIAL

## Actors i rols a partir de Q02

Q02 conserva el text del peticionari i ofereix un editor per identificar actors (ID, nom, entitat jurídica, país i activitats) i assignar rols per règim amb desplegables. Cada actor i cada rol tenen estat, evidències i justificació propis. Les metadades globals de revisor/data s’apliquen a les files editades. Si no s’informa una nova revisió global, les metadades de les files importades es conserven.

Utilitza «Exporta actors i rols per a M04» per obtenir `M04-1.0` executable. L’exportació completa conserva Q02 i totes les declaracions; l’exportació M05 només inclou els fets que reconeix el seu contracte. Un inventari incomplet pot quedar pendent i es pot guardar com a supervisió. Els rols verificats exigeixen evidència existent i justificació; no s’atribueixen automàticament a partir del text.

El catàleg legal és `disseny/M04-actors-rols/criteris-rols.json`; `criteris-rols.js` és la còpia per obrir el revisor sense servidor. Les proves comproven que coincideixen. Consulta [criteris i traspassos M04](../disseny/M04-actors-rols/README.md) i [registre de fonts](../referencies/04_notes/verificacio-m04-2026-10-04.md).

Prototip local de supervisió humana universal. Obre `index.html` directament al navegador; no necessita servidor ni xarxa.

## Flux

1. Carrega el JSON exportat per `formulari/index.html`.
2. Revisa les declaracions davant dels documents de l'expedient.
3. Registra les evidències, l'estat de cada fet i la justificació.
4. Desa el `registre-supervisio.json` per conservar la traça.
5. Exporta tots els fets revisats a `*-entrada-revisada.json`. L’exportació conserva les declaracions originals i comprova tipus, estats, referències d’evidència i metadades dels fets verificats, incloses les files del cribratge.
6. Per a M05, utilitza el botó separat «Exporta entrada del motor M05». Per als altres mòduls cal completar els antecedents i comprovar el contracte corresponent.

La interfície detecta `fets`, `respostes` i `preguntes_pendents`. El registre complet és una base de fets revisats, no una entrada executable universal: les dependències (com l’entrada M05 i la seva empremta a M06) s’han de completar segons el contracte corresponent. Els valors declarats poden quedar pendents; només els verificats acrediten una revisió completa. Els textos de context i les justificacions són descriptius; els objectes i inventaris requereixen JSON del tipus corresponent. La validació del revisor comprova el tipus general; la forma interna exacta dels objectes la valida cada motor.
