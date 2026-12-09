# Expedient al navegador

El motor CEDIAL executat dins del navegador, sense servidor, i el circuit que l’enllaça amb el formulari i el revisor: formulari → revisor → avaluació → mòdul següent, sense baixar fitxers ni fer servir la línia d’ordres.

És l’aplicació que `python portal/construeix.py` construeix per defecte. Amb `--sense-motor` es construeix un lloc sense res d’això ([portal/README.md](../portal/README.md)).

## Què és i què no és

- **És el mateix motor.** Cap pàgina reescriu cap regla: es carreguen els fitxers Python de `motor_cedial/`, sense tocar-los, dins de [Pyodide](https://pyodide.org) (l’intèrpret de Python compilat per a navegadors) i es crida `main`, la funció de la línia d’ordres. El resultat, l’informe, `motor_sha256` i `paquet_sha256` són idèntics, byte a byte, als de `python -m motor_cedial`.
- **No hi ha servidor.** És un lloc estàtic. Les entrades i els resultats es queden al navegador, i les pàgines només demanen fitxers al seu propi lloc.
- **El motor es verifica a si mateix.** Com fora del navegador, cada mòdul comprova l’empremta dels fitxers del seu paquet abans d’avaluar. A més, abans de la primera avaluació es comprova l’empremta de tots els fitxers carregats contra `paquet.json`.
- **No decideix res de nou.** Les entrades de M04, M05 i M06 les construeix el revisor, amb les mateixes funcions i comprovacions que els seus botons d’exportació. La revisió humana continua sent la mateixa.
- **Publicar-lo és publicar el motor.** El workflow de GitHub Pages construeix l’aplicació completa (vegeu «Abans de publicar-lo»).
- **No emet dictàmens.** L’aplicació és completa i funcional, però les regles que aplica estan pendents d’aprovació jurídica i institucional: el motor marca cada resultat com a «prototip no aprovat», i totes les pàgines ho avisen.

## El circuit

| Pas | On | Què canvia amb el motor |
|---|---|---|
| 1. Formulari | `formulari/` | «Continua al revisor» passa les respostes al revisor de la mateixa pestanya. És el mateix JSON que «Descarrega l’expedient». |
| 2. Revisió | `revisor/` | Carrega el formulari enviat. «Avalua M05», «Avalua M06» i «Avalua M04» avaluen aquí mateix l’entrada que el revisor exportaria. «Munta l’entrada M06 amb aquest M05» fa servir l’entrada i el resultat acabats d’avaluar, en lloc de dos fitxers. La revisió en curs es recupera en tornar a la pàgina. |
| 3. Expedient | `motor/` | Mostra què s’ha avaluat i què es pot avaluar ara. Per als altres mòduls es carrega el fitxer d’entrada i la pàgina hi incorpora els antecedents (l’entrada avaluada i l’empremta del resultat dels mòduls anteriors). |

La portada del repositori ja és la de l’aplicació completa. El formulari i el revisor reben el pont en construir el lloc: `construeix.py` hi insereix dos scripts (`AFEGITS`), i res més; al repositori no el porten, perquè es puguin obrir sols. Les exportacions a fitxer del revisor i del formulari continuen funcionant igual.

### La sessió

El que es fa en una pestanya es desa a `sessionStorage`: el formulari enviat, la revisió en curs i, de cada mòdul avaluat, l’entrada que ha rebut el motor i el que el motor n’ha escrit.

- No surt del navegador i no es comparteix amb altres pestanyes. Es conserva mentre la pestanya és oberta; «Buida la sessió» l’esborra.
- **Per continuar un altre dia**, «Desa l’expedient en un fitxer» en desa les entrades. En carregar-lo, el motor torna a avaluar cada entrada: cap resultat del fitxer es dona per bo, i la pàgina avisa si algun ha canviat. La revisió en curs es desa a part, amb «Desa supervisió» al revisor.
- **Només el motor escriu resultats a la sessió.** Un resultat que no correspon a l’entrada avaluada (`reproduccio.entrada_sha256`) es rebutja.
- **Desfasats.** Si es torna a avaluar un mòdul, els que es van avaluar amb el seu resultat anterior queden marcats com a desfasats fins que es tornen a avaluar. És un avís de la pàgina: el motor accepta cada entrada per separat, amb els antecedents que porta.
- **Casos barrejats.** Si les entrades avaluades declaren més d’un expedient o més d’una unitat, la pàgina ho avisa. El revisor no munta M06 amb un M05 d’una altra unitat.

## Provar-lo en local

Des de l’arrel del repositori (a macOS i Linux, `python3`):

```sh
python portal/obte_pyodide.py                 # un sol cop: descarrega Pyodide (6,4 MB) i el verifica
python portal/construeix.py                   # escriu l’aplicació a _site/
python -m http.server 8765 --bind 127.0.0.1 --directory _site
```

i obre `http://localhost:8765/`. Cal servir el lloc: aquestes pàgines no funcionen obrint el fitxer amb doble clic, perquè el navegador no deixa carregar l’intèrpret des d’un fitxer local. Per provar el circuit sense omplir el formulari, importa-hi `exemples/formulari-peticionari-complet-sintetic.json`.

## Peces

| Fitxer | Què fa |
|---|---|
| `index.html` | La pàgina de l’expedient: taula de mòduls, avaluació d’un mòdul amb els antecedents de la sessió, desar i carregar. Tot el que mostra s’escriu com a text. |
| `expedient.js` | La sessió, els antecedents, la vigència i el client del motor. Només dades: no dibuixa res. Fa servir `revisor/antecedents.js` per a les empremtes. |
| `pont.js` | El que s’afegeix al formulari i al revisor: la barra del circuit, «Continua al revisor» i el tauler d’avaluació. Només fa servir el que les pàgines exposen (`window.CEDIAL_REVISOR_CONTRACT`, `window.CEDIAL_FORMULARI_CONTRACT`). |
| `treballador.mjs` | Fil de treball: carrega Pyodide i els fitxers del motor des del mateix lloc, perquè la pàgina no es quedi blocada. Si falla, es descarta i se’n crea un de nou. |
| `executor.mjs` | Munta els fitxers al disc virtual de l’intèrpret, en verifica l’empremta i crida la línia d’ordres. El fan servir el fil de treball i els tests. |
| `../portal/obte_pyodide.py` | Descarrega Pyodide de l’adreça fixada a `../portal/pyodide.lock.json` i comprova la mida i l’empremta de l’arxiu i de cada fitxer. No executa res. |
| `../portal/construeix.py` | Posa al lloc aquesta carpeta, `paquet/` (el codi del motor i tot el que els seus paquets verifiquen), `paquet.json` (la llista, amb empremtes) i `pyodide/`, i afegeix el pont al formulari i al revisor. |

## Què es comprova

`tests/test_motor_navegador.py`, amb l’intèrpret real (necessita `node` i `.pyodide/`; si falten, se salta, i a la integració contínua és obligatori):

- Les 19 entrades de l’expedient sintètic, tots els exemples de `exemples/M*/` i una desena d’entrades mal formades donen el mateix codi de sortida, el mateix text i els mateixos tres fitxers que la línia d’ordres.
- **L’expedient encadenat:** les 19 entrades sense els seus antecedents, avaluades en ordre amb els antecedents que la pàgina hi incorpora, donen exactament els resultats i els informes que el lloc publica. Desat en un fitxer i tornat a carregar, dona el mateix.
- Un altre M05 deixa desfasats M06, M07 i M11 fins que es tornen a avaluar.
- Un fitxer del motor alterat pel camí es rebutja abans d’avaluar res.
- Amb `--sense-motor` no es publica res del motor.
- `obte_pyodide.py` rebutja un arxiu, un fitxer o una adreça que no siguin els del lock.

`tests/test_expedient_navegador.py`, sense l’intèrpret:

- Sense el motor, les eines publicades són les del repositori; amb el motor, el formulari i el revisor reben una sola addició, i totes les pàgines porten el logotip amb l’estat de les regles.
- La sessió només accepta el resultat de l’entrada avaluada, conserva només el que té la forma esperada i marca el que queda desfasat.
- Les entrades de M04, M05 i M06 que s’avaluen des del revisor són, byte a byte, les que el revisor exportaria, i el que no exportaria no s’avalua. La revisió desada a la sessió es recupera igual.
- El pont, amb un DOM mínim: passa el formulari, recupera la revisió, no la substitueix sense confirmació, desa cada avaluació i no munta M06 amb una altra unitat.

El circuit sencer s’ha provat a mà en un navegador (Chromium). **No hi ha cap prova automàtica amb un navegador real**, i no s’ha provat a Firefox ni a Safari.

## Diferències amb la línia d’ordres

- **Versió de Python.** Pyodide 314.0.8 porta Python 3.14; la línia d’ordres es prova amb 3.9 i 3.12. Els resultats coincideixen. Quan un rebuig cita un error de Python (un JSON tallat, per exemple), el text d’aquest error pot variar d’una versió a l’altra.
- **Mida de l’entrada.** No s’accepten entrades de més de 5 MB (les reals no arriben a 50 kB).
- **Nivells niats.** Un JSON amb milers de nivells aturava l’intèrpret del navegador. Ara la lectura de l’entrada rebutja més de 100 nivells (`MAX_NESTING` a `motor_cedial/__main__.py`), igual a tot arreu; cap contracte no en fa servir més de vuit.
- **Antecedents.** Per incorporar antecedents a una entrada, la pàgina l’ha de tornar a escriure. Si conté nombres que el navegador no pot escriure igual que Python (decimals com `1.0` o enters molt grans), no ho fa i ho diu; l’entrada es pot avaluar tal com és, amb els antecedents que porti.

## Abans de publicar-lo

- **Publicar aquestes pàgines és publicar el motor.** El lloc ha de servir el codi de `motor_cedial/`, les taules de decisió de `disseny/` i els documents de `referencies/` que els paquets verifiquen (entre ells, vuit PDF de la Unió Europea). Un lloc de GitHub Pages és públic encara que el repositori sigui privat. És una decisió de qui respon del projecte: `portal.yml` construeix l’aplicació completa, de manera que activar GitHub Pages la fa pública amb tot això.
- **Pes.** El lloc pesa uns 22 MB: 13,2 MB de Pyodide i 7,3 MB del paquet. El navegador els desa a la memòria cau després de la primera visita.
- **Pyodide és la primera dependència externa del projecte.** No és al repositori: s’obté amb `obte_pyodide.py` i se serveix des del mateix lloc, de manera que qui el visita no fa cap petició a tercers. Llicència: MPL-2.0 (Pyodide) i PSF (CPython). Per canviar de versió cal actualitzar `pyodide.lock.json` amb la mida i les empremtes de la publicació nova i tornar a passar els tests.
- **El que no canvia.** Les revisions continuen sense autenticació ni signatura, i les eines desen dades sense xifrar al navegador: l’esborrany del formulari i la sessió de la pestanya (revisió en curs, entrades i resultats). Aquests punts pesen més com més s’assembli això a un servei, i en un ordinador compartit cal buidar la sessió en acabar.

## Pendent

- **Mòduls sense eina de revisió.** El revisor només prepara les entrades de M04, M05 i M06. Les dels altres mòduls s’han d’escriure segons el seu contracte i carregar com a fitxer; la pàgina hi incorpora els antecedents, no els fets.
- **Una sola sessió per pestanya.** No hi ha llista d’expedients ni es desa res entre sessions si no és amb els fitxers.
- **El pipeline** (`pipeline/`) continua sent una eina a part: no llegeix la sessió.
- **Aspecte.** Totes les pàgines comparteixen `marca/clinic.css` (paleta, tipografia, barra amb el logotip), però cada eina conserva els seus estils propis a sota; no s’han unificat.
- **Aprovació de les regles.** Que el motor deixi de marcar els resultats com a «prototip no aprovat» no és un canvi d’aspecte: forma part dels paquets de regles i depèn de l’aprovació jurídica i institucional.
