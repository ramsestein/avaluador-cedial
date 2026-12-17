# Expedient al navegador

El motor CEDIAL executat dins del navegador, i el circuit que l’enllaça amb el formulari i el revisor: formulari → revisor → avaluació → mòdul següent, sense baixar fitxers ni fer servir la línia d’ordres.

És l’aplicació que `python portal/construeix.py` construeix per defecte. Amb `--sense-motor` es construeix un lloc sense res d’això ([portal/README.md](../portal/README.md)).

## Què és i què no és

- **És el mateix motor.** Cap pàgina reescriu cap regla: es carreguen els fitxers Python de `motor_cedial/`, sense tocar-los, dins de [Pyodide](https://pyodide.org) (l’intèrpret de Python compilat per a navegadors) i es crida `main`, la funció de la línia d’ordres. El resultat, l’informe, `motor_sha256` i `paquet_sha256` són idèntics, byte a byte, als de `python -m motor_cedial`.
- **El servidor no avalua res.** El motor s’executa al navegador. El servidor de l’aplicació (`portal/serveix.py`) serveix les pàgines i desa l’expedient en carpetes; servida com a lloc estàtic, per qualsevol altre servidor, l’aplicació funciona igual i l’expedient es queda al navegador. Les pàgines només parlen amb el seu propi lloc.
- **El motor es verifica a si mateix.** Com fora del navegador, cada mòdul comprova l’empremta dels fitxers del seu paquet abans d’avaluar. A més, abans de la primera avaluació es comprova l’empremta de tots els fitxers carregats contra `paquet.json`.
- **No decideix res de nou.** Les entrades de M04, M05 i M06 les construeix el revisor, amb les mateixes funcions i comprovacions que els seus botons d’exportació. La revisió humana continua sent la mateixa.
- **Publicar-lo és publicar el motor.** El workflow de GitHub Pages construeix l’aplicació completa (vegeu «Abans de publicar-lo»).
- **No emet dictàmens aprovats.** L’aplicació és completa i funcional, però les regles que aplica estan pendents d’aprovació jurídica i institucional: el motor marca cada resultat com a «prototip no aprovat», i totes les pàgines ho avisen. M19 prepara l’esborrany d’un dictamen o d’una orientació per al software comercial amb IA; el dictamen necessita la firma interna de la persona responsable, que no és una firma electrònica qualificada.

## El circuit

| Pas | On | Què canvia amb el motor |
|---|---|---|
| 1. Formulari | `formulari/` | «Continua al revisor» desa les respostes a l’expedient i obre el revisor. És el mateix JSON que «Descarrega l’expedient». «Carrega el formulari sintètic» l’omple amb el cas fictici de `exemples/`. |
| 2. Revisió | `revisor/` | Carrega el formulari enviat. «Avalua M05», «Avalua M06» i «Avalua M04» avaluen aquí mateix l’entrada que el revisor exportaria. «Munta l’entrada M06 amb aquest M05» fa servir l’entrada i el resultat acabats d’avaluar, en lloc de dos fitxers. Si després d’avaluar M05 canvia algun dels seus fets a la revisió, M06 no es munta ni s’avalua fins que M05 es torna a avaluar. La revisió en curs es recupera en tornar a la pàgina. Per al software comercialitzat, hi desa la revisió comercial, que és l’entrada de M19. |
| 3. Expedient | `motor/` | Mostra què s’ha avaluat i què es pot avaluar ara. L’entrada de cada mòdul es puja com a fitxer JSON, o es posa la de l’expedient sintètic, i queda desada; en avaluar-la, la pàgina hi incorpora els antecedents (l’entrada avaluada i l’empremta del resultat dels mòduls anteriors). «Avalua tots els mòduls que tenen entrada» els avalua en ordre. «Avalua M19» avalua la revisió comercial: la pàgina en mostra l’estat, la traça i el dictamen o l’orientació, i un dictamen favorable s’hi signa amb «Signa el dictamen». |

La portada del repositori ja és la de l’aplicació completa. El formulari, el revisor i el pipeline reben el pont en construir el lloc: `construeix.py` hi insereix tres scripts (`AFEGITS`: les carpetes de l’expedient, `expedient.js` i `pont.js`), i res més; al pipeline, a més, les empremtes (`revisor/antecedents.js`). Al repositori no el porten, perquè es puguin obrir sols. Les exportacions a fitxer del revisor i del formulari continuen funcionant igual.

### L’expedient

L’expedient és el formulari enviat, la revisió en curs i, de cada mòdul, l’entrada (avaluada o pendent d’avaluar) i el que el motor n’ha escrit. `expedient.js` el desa en un de dos llocs, segons qui serveix l’aplicació:

- **A les carpetes del servidor**, quan la serveix `portal/serveix.py`. Hi ha una carpeta per a cada part del circuit: `formulari/`, `revisio/` i `M00/` … `M19/`, amb `entrada.json`, `resultat.json`, `informe.md` i `resum.txt`. La de M19 hi guarda, en lloc de l’informe, `dictamen.md` o `orientacio.md` quan el resultat en prepara, i la firma interna, `dictamen-signat.md` i `signatura.json` ([ADR-012](../docs/specs/adr/ADR-012_ficheros_de_m19_en_las_carpetas.md)). Cada pàgina rep el contingut de totes en carregar-se (`dades/expedient.js`) i hi desa, fitxer a fitxer, només el que canvia. Són compartides: tothom qui obre l’adreça veu i canvia el mateix expedient, i si dues persones desen el mateix fitxer queda el de l’última. «Buida les carpetes» les esborra per a tothom. Vegeu [portal/README.md](../portal/README.md#les-carpetes-de-lexpedient).
- **A la pestanya** (`sessionStorage`), quan la serveix qualsevol altre servidor: al lloc construït, `dades/expedient.js` no defineix res. No surt del navegador ni es comparteix amb altres pestanyes, i es conserva mentre la pestanya és oberta.

En tots dos casos:

- **Per endur-se’l**, «Desa l’expedient en un fitxer» en desa les entrades. En carregar-lo, el motor torna a avaluar cada entrada: cap resultat del fitxer es dona per bo, i la pàgina avisa si algun ha canviat. La revisió en curs es desa a part, amb «Desa supervisió» al revisor.
- **Només el motor escriu resultats a l’expedient.** Un resultat que no correspon a l’entrada avaluada (`reproduccio.entrada_sha256`) es rebutja. Amb les carpetes es comprova també en carregar la pàgina: si el resultat d’una carpeta no és el de la seva entrada, el mòdul torna a constar com a pendent d’avaluar.
- **Desfasats.** Si es torna a avaluar un mòdul, els que es van avaluar amb el seu resultat anterior queden marcats com a desfasats fins que es tornen a avaluar. És un avís de la pàgina: el motor accepta cada entrada per separat, amb els antecedents que porta.
- **Casos barrejats.** Si les entrades avaluades declaren més d’un expedient o més d’una unitat, la pàgina ho avisa. El revisor no munta M06 amb un M05 d’una altra unitat.

## Provar-lo en local

Des de l’arrel del repositori (a macOS i Linux, `python3`):

```sh
python portal/obte_pyodide.py                 # un sol cop: descarrega Pyodide (6,4 MB) i el verifica
python portal/construeix.py                   # escriu l’aplicació a _site/
python portal/serveix.py --port 8765          # el serveix en aquest ordinador
```

i obre `http://localhost:8765/`. Cal servir el lloc: aquestes pàgines no funcionen obrint el fitxer amb doble clic, perquè el navegador no deixa carregar l’intèrpret des d’un fitxer local. Per provar el circuit sense omplir el formulari, prem «Carrega el formulari sintètic». El que es desa queda a `_dades/`, una carpeta per a cada part del circuit; es pot canviar amb `--dades`.

## Peces

| Fitxer | Què fa |
|---|---|
| `index.html` | La pàgina de l’expedient: taula de mòduls amb la carpeta de cadascun, pujar una entrada, avaluar un mòdul o tots amb els antecedents de l’expedient, desar i carregar. Tot el que mostra s’escriu com a text. |
| `expedient.js` | L’expedient (a les carpetes del servidor o a la pestanya), els antecedents, la vigència i el client del motor. Només dades: no dibuixa res. Fa servir `revisor/antecedents.js` per a les empremtes. |
| `pont.js` | El que s’afegeix al formulari, al revisor i al pipeline: la barra del circuit, «Continua al revisor», «Carrega el formulari sintètic», el tauler d’avaluació, «Desa supervisió» a les carpetes i el recorregut de l’expedient al pipeline. Només fa servir el que les pàgines exposen (`window.CEDIAL_REVISOR_CONTRACT`, `window.CEDIAL_FORMULARI_CONTRACT`, `window.CEDIAL_PIPELINE`). |
| `../portal/serveix.py` | El servidor de l’aplicació: serveix el lloc i desa les carpetes de l’expedient (`/dades/`). A `/dades/expedient.js` respon amb el contingut de totes. |
| `treballador.mjs` | Fil de treball: carrega Pyodide i els fitxers del motor des del mateix lloc, perquè la pàgina no es quedi blocada. Si falla, es descarta i se’n crea un de nou. |
| `executor.mjs` | Munta els fitxers al disc virtual de l’intèrpret, en verifica l’empremta i crida la línia d’ordres. El fan servir el fil de treball i els tests. |
| `../portal/obte_pyodide.py` | Descarrega Pyodide de l’adreça fixada a `../portal/pyodide.lock.json` i comprova la mida i l’empremta de l’arxiu i de cada fitxer. No executa res. |
| `../portal/construeix.py` | Posa al lloc aquesta carpeta, `paquet/` (el codi del motor i tot el que els seus paquets verifiquen), `paquet.json` (la llista, amb empremtes) i `pyodide/`, afegeix el pont al formulari, al revisor i al pipeline, i hi deixa un `dades/expedient.js` que no defineix res, per a quan el lloc no el serveix `serveix.py`. |

## Què es comprova

`tests/test_motor_navegador.py`, amb l’intèrpret real (necessita `node` i `.pyodide/`; si falten, se salta, i a la integració contínua és obligatori):

- Les 19 entrades de l’expedient sintètic, tots els exemples de `exemples/M*/` i una desena d’entrades mal formades donen el mateix codi de sortida, el mateix text i els mateixos tres fitxers que la línia d’ordres.
- **L’expedient encadenat:** les 19 entrades sense els seus antecedents, avaluades en ordre amb els antecedents que la pàgina hi incorpora, donen exactament els resultats i els informes que el lloc publica. Desat en un fitxer i tornat a carregar, dona el mateix.
- Un altre M05 deixa desfasats M06, M07 i M11 fins que es tornen a avaluar.
- Un fitxer del motor alterat pel camí es rebutja abans d’avaluar res.
- Amb `--sense-motor` no es publica res del motor.
- `obte_pyodide.py` rebutja un arxiu, un fitxer o una adreça que no siguin els del lock.

`tests/test_expedient_navegador.py`, sense l’intèrpret:

- Sense el motor, les eines publicades són les del repositori; amb el motor, el formulari, el revisor i el pipeline reben una sola addició, i totes les pàgines porten el logotip amb l’estat de les regles.
- La sessió només accepta el resultat de l’entrada avaluada, conserva només el que té la forma esperada i marca el que queda desfasat.
- Amb les carpetes del servidor: l’estat és el que hi ha a les carpetes, un resultat que no és el de la seva entrada no compta, i cada canvi s’hi envia fitxer a fitxer, només el que canvia.
- Les entrades de M04, M05 i M06 que s’avaluen des del revisor són, byte a byte, les que el revisor exportaria, i el que no exportaria no s’avalua. La revisió desada a la sessió es recupera igual.
- El pont, amb un DOM mínim: passa el formulari, recupera la revisió, no la substitueix sense confirmació, desa cada avaluació i no munta M06 amb una altra unitat. Amb les carpetes, no surt de la pàgina fins que el servidor ha desat el que s’hi ha fet.

`tests/test_desplegament.py` prova el servidor amb peticions HTTP de veritat: què serveix, què desa a cada carpeta i què rebutja.

El circuit sencer, amb les carpetes del servidor, s’ha provat a mà en un navegador (Chromium). **No hi ha cap prova automàtica amb un navegador real**, i no s’ha provat a Firefox ni a Safari.

## Diferències amb la línia d’ordres

- **Versió de Python.** Pyodide 314.0.8 porta Python 3.14; la línia d’ordres es prova amb 3.9 i 3.12. Els resultats coincideixen. Quan un rebuig cita un error de Python (un JSON tallat, per exemple), el text d’aquest error pot variar d’una versió a l’altra.
- **Mida de l’entrada.** No s’accepten entrades de més de 5 MB (les reals no arriben a 50 kB).
- **Nivells niats.** Un JSON amb milers de nivells aturava l’intèrpret del navegador. Ara la lectura de l’entrada rebutja més de 100 nivells (`MAX_NESTING` a `motor_cedial/__main__.py`), igual a tot arreu; cap contracte no en fa servir més de vuit.
- **Antecedents.** Per incorporar antecedents a una entrada, la pàgina l’ha de tornar a escriure. Si conté nombres que el navegador no pot escriure igual que Python (decimals com `1.0` o enters molt grans), no ho fa i ho diu; l’entrada es pot avaluar tal com és, amb els antecedents que porti.

## Abans de publicar-lo

- **Publicar aquestes pàgines és publicar el motor.** El lloc ha de servir el codi de `motor_cedial/`, les taules de decisió de `disseny/` i els documents de `referencies/` que els paquets verifiquen (entre ells, vuit PDF de la Unió Europea). Un lloc de GitHub Pages és públic encara que el repositori sigui privat. És una decisió de qui respon del projecte: `portal.yml` construeix l’aplicació completa, de manera que activar GitHub Pages la fa pública amb tot això.
- **Pes.** El lloc pesa uns 22 MB: 13,5 MB de Pyodide i 7,3 MB del paquet. El navegador els desa a la memòria cau després de la primera visita.
- **Pyodide és la primera dependència externa del projecte.** No és al repositori: s’obté amb `obte_pyodide.py` i se serveix des del mateix lloc, de manera que qui el visita no fa cap petició a tercers. Llicència: MPL-2.0 (Pyodide) i PSF (CPython). Per canviar de versió cal actualitzar `pyodide.lock.json` amb la mida i les empremtes de la publicació nova i tornar a passar els tests.
- **El que no canvia.** Les revisions continuen sense autenticació, i la firma interna de M19 no identifica qui signa (el nom l’escriu la mateixa persona) ni és una firma electrònica qualificada; i les dades es desen sense xifrar: l’esborrany del formulari, al navegador, i l’expedient (revisió en curs, entrades i resultats), a les carpetes del servidor o a la pestanya. Les carpetes no tenen usuaris ni historial: estan pensades per a casos ficticis. Amb l’expedient a la pestanya, en un ordinador compartit cal buidar-lo en acabar.

## Pendent

- **Mòduls sense eina de revisió.** El revisor només prepara les entrades de M04, M05 i M06. Les dels altres mòduls s’han d’escriure segons el seu contracte i carregar com a fitxer; la pàgina hi incorpora els antecedents, no els fets.
- **Un sol expedient.** No hi ha llista d’expedients ni usuaris: a les carpetes del servidor n’hi ha un, el mateix per a tothom, i a la pestanya, un per pestanya.
- **Aspecte.** Totes les pàgines comparteixen `marca/clinic.css` (paleta, tipografia, barra amb el logotip), però cada eina conserva els seus estils propis a sota; no s’han unificat.
- **Aprovació de les regles.** Que el motor deixi de marcar els resultats com a «prototip no aprovat» no és un canvi d’aspecte: forma part dels paquets de regles i depèn de l’aprovació jurídica i institucional.
