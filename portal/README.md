# Aplicació web de l’Avaluador CEDIAL

L’Avaluador CEDIAL es construeix com un lloc estàtic: tot el circuit (formulari, revisió i avaluació) funciona al navegador, sense base de dades. El seu servidor, [serveix.py](serveix.py), a més de servir-lo en desa l’expedient en [carpetes](#les-carpetes-de-lexpedient). Es pot servir en local, [desplegar a Sliplane](#desplegar-la-a-sliplane) o publicar a GitHub Pages (`https://ORGANITZACIÓ.github.io/avaluador-cedial/`).

## Què conté

| Pàgina | Què és |
|---|---|
| `index.html` | Pàgina d’entrada: el circuit formulari → revisió → expedient i avaluació, i la taula de mòduls. |
| `formulari/` | Recull les declaracions de qui sol·licita l’avaluació i les passa al revisor. |
| `revisor/` | Supervisió humana: contrasta cada declaració amb les evidències i avalua M04, M05 i M06. |
| `motor/` | L’expedient: executa el motor al navegador i encadena la resta de mòduls ([motor/README.md](../motor/README.md)). |
| `demo/` | Un expedient **sintètic** recorregut pels 19 mòduls, amb l’entrada, el resultat i l’informe de cada pas. |
| `pipeline/` | Eina de suport per a qui treballa amb la línia d’ordres: indica quins mòduls segueixen. |
| `marca/` | El logotip i el full d’estils comú (`clinic.css`). |

Tot s’executa al navegador de qui visita el lloc, i cap pàgina carrega res d’internet ni envia res fora del seu propi lloc: l’únic que hi envien és l’expedient, quan el lloc el serveix `serveix.py`. El motor és el mateix codi Python que la línia d’ordres, executat amb Pyodide, i dona els mateixos resultats, byte a byte. La demostració es calcula amb el motor en el moment de construir el lloc, de manera que sempre correspon al codi publicat.

## Construir-la en local

Des de l’arrel del repositori (a macOS i Linux, `python3`):

```sh
python portal/obte_pyodide.py          # un sol cop: descarrega l’intèrpret Pyodide (6,4 MB) i el verifica
python portal/construeix.py            # escriu l’aplicació a _site/
python portal/serveix.py --port 8765   # el serveix en aquest ordinador
```

i obre `http://localhost:8765/`. Cal servir el lloc: obrint `_site/index.html` amb doble clic el navegador no deixa carregar l’intèrpret, i el motor no funciona. [serveix.py](serveix.py) és el mateix servidor que fa servir l’aplicació desplegada, i desa l’expedient a `_dades/` (vegeu [Les carpetes de l’expedient](#les-carpetes-de-lexpedient)). Amb qualsevol altre servidor de fitxers, per exemple `python -m http.server --directory _site`, l’aplicació funciona igual i l’expedient es queda a la pestanya del navegador.

El constructor només reescriu carpetes que ha creat ell mateix (les marca amb `.portal-cedial`) i es nega a escriure sobre el repositori.

## Què es publica i què no

El lloc conté:

- la llista tancada `PUBLICAT` de [construeix.py](construeix.py): les pàgines anteriors, els scripts del revisor, un formulari d’exemple, el logotip i el full d’estils;
- la carpeta `demo/`, generada;
- el motor (`motor/`): la pàgina de l’expedient, el codi de `motor_cedial/`, les taules de decisió de `disseny/` i els documents de `referencies/` que els paquets verifiquen (uns 7 MB), i l’intèrpret Pyodide (uns 13 MB), que no és al repositori i es descarrega verificat contra [pyodide.lock.json](pyodide.lock.json).

**No** es publiquen els tests, els exemples, les sortides ni les eines de suport. `tests/test_motor_navegador.py` falla si el lloc conté cap altre fitxer.

Les pàgines publicades són les del repositori, amb una sola diferència: al final del formulari i del revisor s’hi afegeixen tres scripts (`AFEGITS`): les carpetes de l’expedient i el pont cap al motor. Al repositori no el porten perquè es puguin obrir sols, amb doble clic.

Abans d’activar la publicació cal tenir present que:

- Un lloc de GitHub Pages és **públic** encara que el repositori sigui privat (i, en un repositori privat, GitHub Pages requereix un pla de pagament). **Publicar l’aplicació és publicar el codi del motor, les taules de decisió i les fonts.** És una decisió de qui respon del projecte.
- El formulari d’exemple (`exemples/formulari-peticionari-complet-sintetic.json`) és fictici, però el seu text situa el pilot en un hospital real. Convé revisar-lo abans de fer-lo públic.
- Totes les pàgines mostren el logotip «Clínic Barcelona» (`marca/clinic-barcelona.png`) amb l’etiqueta «Regles pendents d’aprovació» a la mateixa barra; un test comprova que el logotip no apareix mai sense l’etiqueta. El fitxer és la variant del peu de pàgina del web públic de l’hospital (PNG de 173 × 66 px, descarregat el 06/12/2026). És una marca de l’hospital i el seu avís legal en reserva l’ús: abans de publicar el lloc cal l’autorització de qui gestiona la marca, i convé substituir-lo pel fitxer oficial.
- L’aplicació no emet dictàmens: les regles estan pendents d’aprovació i el motor marca cada resultat com a no aprovat. No s’hi han d’introduir dades identificatives de pacients. Les dades es desen sense xifrar: l’esborrany del formulari, al navegador de cada persona (`localStorage`), i l’expedient, a les carpetes del servidor (`serveix.py`) o, en un lloc estàtic com GitHub Pages, a la pestanya (`sessionStorage`).

### El lloc sense motor

```sh
python portal/construeix.py --sense-motor
```

construeix un lloc només amb les eines i la demostració, sense el codi del motor ni cap font: serveix per compartir les eines quan no es vol publicar el motor, o per construir sense haver descarregat Pyodide. En aquest lloc la portada explica el circuit amb el motor a la línia d’ordres ([circuit-sense-motor.html](circuit-sense-motor.html) substitueix el bloc que hi ha entre les marques `<!-- circuit -->` de `index.html`), i el formulari i el revisor són exactament els fitxers del repositori. `tests/test_portal.py` comprova què conté.

## Aspecte

Totes les pàgines carreguen `marca/clinic.css` després dels seus propis estils: paleta (blau pissarra, verd, indi i magenta), tipografia, barra d’identitat amb el logotip, taules, botons i avisos. Segueix l’estètica del playbook de Kodex. No carrega lletres ni imatges de fora: la tipografia és Inter si l’ordinador la té instal·lada i, si no, la del sistema.

## Publicar-la a GitHub Pages

El workflow [`.github/workflows/portal.yml`](../.github/workflows/portal.yml) construeix l’aplicació completa a cada *pull request* (per comprovar que es pot construir). A `main`, obté primer Pyodide i passa la bateria de proves, incloses les que executen el motor amb aquest intèrpret (amb `CEDIAL_EXIGEIX_PYODIDE=1` no es poden saltar), i la publica **només si les proves passen i GitHub Pages està activat**: amb una prova en vermell el workflow falla i no es publica res. Mentre GitHub Pages no estigui activat, el workflow acaba bé i deixa un avís.

Per activar-lo, una persona administradora del repositori ha d’anar a **Settings → Pages → Build and deployment → Source** i triar **GitHub Actions**. La publicació es fa en el següent *push* a `main`, o manualment des d’**Actions → Portal → Run workflow**.

## Desplegar-la a Sliplane

Sliplane construeix l’aplicació directament des del repositori de GitHub amb Railpack, sense Dockerfile, seguint [railpack.json](../railpack.json):

1. instal·la Python 3.12 i Node 24, les versions amb què es passen les proves;
2. obté Pyodide i el verifica contra el seu lock;
3. passa tota la bateria de proves, incloses les que executen el motor amb aquest intèrpret (`CEDIAL_EXIGEIX_PYODIDE=1`);
4. construeix el lloc a `_site/`;
5. l’engega amb `python portal/serveix.py --adreca 0.0.0.0`.

Si un pas falla, la construcció falla i Sliplane deixa en marxa la versió anterior: **no es desplega cap versió amb una prova en vermell.** `tests/test_desplegament.py` fixa aquest ordre i prova el servidor.

### Crear el servei

Cal que una persona administradora del repositori doni accés a l’aplicació de GitHub de Sliplane (**Repository Access**). Després, en crear el servei a partir del repositori:

| Camp | Valor |
|---|---|
| Branca | `main` |
| *Dockerfile Path* | Buit: és el que fa que es construeixi amb Railpack. |
| *Expose Service* | Activat, HTTP. |
| *Health check route* | `/salut` |
| Variable `PORT` | `8080`. El servidor escolta al port que digui aquesta variable. |
| Variables `CEDIAL_USUARI` i `CEDIAL_CONTRASENYA` | Opcionals: vegeu «Qui hi pot entrar». |
| Volum i variable `CEDIAL_DADES` | Opcionals: perquè l’expedient es conservi d’un desplegament al següent. Vegeu «Les carpetes de l’expedient». |
| Variable `CEDIAL_ESCRIPTURES_PER_MINUT` | Opcional. Quantes escriptures per minut pot fer cada adreça abans de rebre un `429`; per defecte, `300`. Avaluar un expedient sencer en són unes 76: si la plataforma presenta totes les persones amb la mateixa adreça i n’hi ha d’haver diverses alhora, convé apujar-la. |

L’aplicació queda a l’adreça `https://NOM-DEL-SERVEI.sliplane.app`, amb HTTPS, i es torna a construir i a desplegar a cada *push* a la branca (es pot desactivar a la configuració del servei). Per comprovar un desplegament, obre l’adreça, entra a «Obre l’expedient» i avalua un mòdul amb l’entrada de l’expedient sintètic: la pàgina ha de dir «Motor a punt», la taula ha de tenir la columna «Carpeta» i, en tornar a carregar la pàgina, el mòdul hi ha de continuar avaluat.

El repositori no ha de tenir cap Dockerfile: Sliplane el faria servir en lloc de Railpack i no passaria les proves ni construiria el lloc amb el motor. Tampoc no s’ha de crear el servei a partir d’una branca sense `railpack.json`: Railpack hi veuria només l’`index.html` de l’arrel i publicaria el repositori sencer, tal com és i sense motor.

### Qui hi pot entrar

L’adreça de Sliplane és **pública**: hi pot entrar qualsevol persona que la tingui, i val tot el que diu «Què es publica i què no» sobre publicar el motor, el formulari d’exemple i el logotip. El servidor demana als cercadors que no la indexin.

Qui hi entra també pot llegir, canviar i buidar l’expedient: les carpetes no tenen usuaris.

Amb les variables `CEDIAL_USUARI` i `CEDIAL_CONTRASENYA`, l’aplicació demana aquest usuari i aquesta contrasenya abans de servir res o de desar res (tret de `/salut`, que només diu si el servei està bé: «ok», o un `503` quan no pot escriure a les carpetes de l’expedient). És una sola contrasenya compartida per totes les persones a qui es dona: evita que hi entri qui només té l’adreça, però no identifica qui hi entra ni en deixa registre. Amb només una de les dues variables, el servidor no s’engega.

### Les carpetes de l’expedient

Cada part del circuit desa el que produeix en una carpeta del servidor i hi recull el que li cal, sense que ningú hagi de descarregar ni carregar fitxers per passar d’una pàgina a la següent:

| Carpeta | Fitxers | Qui hi desa |
|---|---|---|
| `formulari/` | `formulari.json`; `pendent-de-revisio.txt` mentre el revisor encara no l’ha carregat | El formulari, amb «Continua al revisor →». |
| `revisio/` | `revisio.json` | El revisor, a mesura que es revisa. |
| `M00/` … `M18/` | `entrada.json`, `resultat.json`, `informe.md`, `resum.txt` | El revisor (M04, M05 i M06) i la pàgina de l’expedient: l’entrada, en pujar-la o en posar-hi la de l’expedient sintètic; la resta, en avaluar-la. |

- **On són.** A `_dades/`, al costat de `_site/`, o a la carpeta que digui la variable d’entorn `CEDIAL_DADES` (o l’opció `--dades`). Si el servidor no hi pot escriure, no s’engega i ho diu.
- **A Sliplane, sense volum, l’expedient es buida a cada desplegament**: cada versió s’engega en un contenidor nou. Perquè es conservi cal afegir un volum al servei i posar a `CEDIAL_DADES` la ruta on es munta (per exemple, `/dades`). Un servei amb volum no es pot desplegar sense interrupció: mentre canvia de versió, l’aplicació deixa de respondre uns moments.
- **Com es fan servir.** `GET /dades/expedient.js` és el que carrega cada pàgina en obrir-se: el contingut de totes les carpetes. `GET`, `PUT` i `DELETE /dades/CARPETA/FITXER` llegeixen, desen i treuen un fitxer; `DELETE /dades/` les buida totes. Qualsevol fitxer es pot obrir al navegador amb la seva adreça, per exemple `/dades/M05/informe.md`.
- **Què s’hi pot desar.** Només els fitxers de la taula (`CARPETES`), com a text UTF-8 i fins a 1 MB cadascun; qualsevol altra ruta es rebutja. El servidor no interpreta el que hi desa. Són les pàgines les que, en carregar-se, comproven que cada resultat és el de la seva entrada; si no ho és, el mòdul consta com a pendent d’avaluar.
- **Són compartides.** No hi ha usuaris ni historial: hi ha un sol expedient, tothom qui entra a l’aplicació el veu i el canvia, i si dues persones desen el mateix fitxer queda el de l’última. **Està pensat per a casos ficticis**: no s’hi han de posar dades reals.
- **En un lloc estàtic no n’hi ha.** A GitHub Pages, o amb qualsevol altre servidor, `dades/expedient.js` és un fitxer del lloc que no defineix res, i les pàgines desen l’expedient a la pestanya del navegador.

### Què fa el servidor

[serveix.py](serveix.py) llegeix a memòria el lloc construït i només respon amb aquests fitxers; a part, llegeix i escriu les carpetes de l’expedient. No executa res i no consulta cap altre servei. A cada resposta:

- `Cache-Control: no-cache`, perquè qui valida vegi sempre la versió desplegada i no una còpia que el navegador hagi guardat;
- una política de seguretat de continguts (`POLITICA`) que prohibeix al navegador carregar res d’un altre lloc i enviar-hi dades: el que s’escriu a l’aplicació només va a les carpetes de l’expedient d’aquest mateix servidor;
- el tipus exacte de cada fitxer, sense el qual el navegador no carrega el motor, i compressió.

## Canviar la demostració

L’expedient d’exemple es defineix a [expedient_demo.py](expedient_demo.py): les entrades dels 19 mòduls es construeixen amb l’API del motor i cada mòdul incorpora l’entrada i l’empremta dels seus antecedents. Per veure’n el resum:

```sh
python portal/expedient_demo.py
```

`tests/test_portal.py` fixa l’estat i la conclusió esperats de cada mòdul: un canvi del motor que alteri la demostració fa fallar el test, i s’ha de revisar abans d’actualitzar-lo.
