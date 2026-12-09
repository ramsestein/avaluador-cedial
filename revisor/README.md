# Revisor CEDIAL

## Actors i rols a partir de Q02

Q02 conserva el text del peticionari i ofereix un editor per identificar actors (ID, nom, entitat jurídica, país i activitats) i assignar rols per règim amb desplegables. Cada actor i cada rol tenen estat, evidències i justificació propis. Les metadades globals de revisor/data s’apliquen a les files editades. Si no s’informa una nova revisió global, les metadades de les files importades es conserven.

Utilitza «Exporta actors i rols per a M04» per obtenir `M04-1.0` executable. L’exportació completa conserva Q02 i totes les declaracions; l’exportació M05 només inclou els fets que reconeix el seu contracte. Un inventari incomplet pot quedar pendent i es pot guardar com a supervisió. Els rols verificats exigeixen evidència existent i justificació; no s’atribueixen automàticament a partir del text.

El catàleg legal és `disseny/M04-actors-rols/criteris-rols.json`; `criteris-rols.js` és la còpia per obrir el revisor sense servidor. Les proves comproven que coincideixen. Consulta [criteris i traspassos M04](../disseny/M04-actors-rols/README.md) i [registre de fonts](../referencies/04_notes/verificacio-m04-2026-10-04.md).

Prototip local de supervisió humana universal. Obre `index.html` directament al navegador; no necessita servidor ni xarxa.

Al lloc construït amb el motor (`python portal/construeix.py --amb-motor`), la pàgina rep a més un tauler «Avaluació en aquest navegador»: avalua les entrades de M04, M05 i M06 sense exportar-les i munta M06 amb el M05 acabat d’avaluar. Les construeix amb les mateixes funcions i comprovacions que els botons d’exportació descrits aquí; vegeu [motor/README.md](../motor/README.md).

## Flux

1. Carrega el JSON exportat per `formulari/index.html`.
2. Revisa les declaracions davant dels documents de l'expedient.
3. Registra les evidències, l'estat de cada fet i la justificació.
4. Desa el `registre-supervisio.json` per conservar la traça.
5. Exporta tots els fets revisats a `*-entrada-revisada.json`. L’exportació conserva les declaracions originals i comprova tipus, estats, referències d’evidència i metadades dels fets verificats, incloses les files del cribratge.
6. Per a M05, utilitza el botó separat «Exporta entrada del motor M05» i executa-la amb el motor.
7. Per a M06, a «Entrada M06 a partir de M05» tria l’entrada M05 que has executat i el `resultat.json` que el motor n’ha escrit, indica l’expedient i prem «Munta l’entrada M06». Revisa els fets de M06 i utilitza «Exporta entrada del motor M06».

## Antecedents: de M05 a M06

L’entrada de M06 incorpora l’entrada M05 (`entrada_m05`) i l’empremta del seu resultat (`resultat_m05_sha256`). El revisor no les demana escrites: les obté dels dos fitxers de l’execució. Abans de muntar l’entrada comprova que el resultat és de M05 i que correspon a l’entrada carregada (`reproduccio.entrada_sha256`); si no, el rebutja amb un missatge i la sessió no canvia. Els dos fitxers es poden triar en qualsevol ordre, i com a entrada serveix tant el fitxer exportat com la còpia `entrada.json` de la carpeta de sortida.

`antecedents.js` calcula l’empremta com `motor_cedial.m05.digest`: SHA-256 del JSON canònic (claus ordenades, sense espais, text no ASCII sense escapar, nombres escrits com ho fa Python). Les proves el comparen amb Python sobre tots els exemples i sortides. No executa el motor: quan M06 s’executa, el motor torna a calcular M05 i rebutja una empremta que no sigui la seva. La taula d’antecedents i les funcions de comprovació serveixen per a tots els mòduls que n’incorporen (M07, M09–M13, M15 i M16), però la pàgina només munta l’entrada de M06.

Si la sessió carregada és de la mateixa unitat, se’n conserven les declaracions i les revisions; si no, se substitueix per una sessió amb els fets de M06. La comparació d’identitat de M06-Q01 («coincident» o «discrepància») s’exporta com el fet `mateixa_unitat`; sense aquesta fila —per exemple, en carregar directament una entrada `M06-2.0`— es fa servir el fet `mateixa_unitat` tal com consta al fitxer. L’entrada M05 incorporada és la que es va executar: un canvi posterior als fets de M05 exigeix tornar a exportar M05, executar-la i muntar M06 de nou.

La interfície detecta `fets`, `respostes` i `preguntes_pendents`. El registre complet és una base de fets revisats, no una entrada executable universal: les dependències dels mòduls posteriors a M06 s’han de completar segons el contracte corresponent. Els valors declarats poden quedar pendents; només els verificats acrediten una revisió completa. Els textos de context i les justificacions són descriptius; els objectes i inventaris requereixen JSON del tipus corresponent. La validació del revisor comprova el tipus general; la forma interna exacta dels objectes la valida cada motor.
