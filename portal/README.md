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
| `pipeline/` | El recorregut de l’expedient: què s’ha avaluat, què ha quedat desfasat i quins mòduls segueixen, amb l’enllaç per avaluar-los a la pàgina de l’expedient. També reconeix un fitxer del motor que s’hi carregui, i per a qui treballa amb la línia d’ordres en dona l’ordre. |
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

Les pàgines publicades són les del repositori, amb una sola diferència: al final del formulari, del revisor i del pipeline s’hi afegeixen tres scripts (`AFEGITS`): les carpetes de l’expedient i el pont cap al motor; al pipeline, a més, les empremtes que calculen quins mòduls avaluats són vigents. Al repositori no el porten perquè es puguin obrir sols, amb doble clic.

Abans d’activar la publicació cal tenir present que:

- Un lloc de GitHub Pages és **públic** encara que el repositori sigui privat (i, en un repositori privat, GitHub Pages requereix un pla de pagament). **Publicar l’aplicació és publicar el codi del motor, les taules de decisió i les fonts.** És una decisió de qui respon del projecte.
- El formulari d’exemple (`exemples/formulari-peticionari-complet-sintetic.json`) és fictici, però el seu text situa el pilot en un hospital real. Convé revisar-lo abans de fer-lo públic. L’exemple de software comercial (`exemples/M19/baix-risc.json`, l’entrada M19 de la pàgina de l’expedient) és d’un proveïdor fictici.
- Totes les pàgines mostren el logotip «Clínic Barcelona» (`marca/clinic-barcelona.png`) amb l’etiqueta «Regles pendents d’aprovació» a la mateixa barra; un test comprova que el logotip no apareix mai sense l’etiqueta. El fitxer és el logotip en color de la branca de l’equip (`assets/logo-clinic-barcelona-color.png`, al commit `d424dba`), retallat i reduït a 315 × 120 px, el triple de la mida de la barra, amb el fons transparent. És una marca de l’hospital i el seu avís legal en reserva l’ús: abans de publicar el lloc cal l’autorització de qui gestiona la marca, i convé substituir-lo pel fitxer oficial.
- L’aplicació no emet dictàmens aprovats: les regles estan pendents d’aprovació i el motor marca cada resultat com a no aprovat. M19, que ve de la branca de l’equip, prepara l’esborrany d’un dictamen o d’una orientació per al software comercial amb IA. El dictamen necessita la firma interna de la persona responsable: és una confirmació interna, no és una firma electrònica qualificada ni una decisió aprovada del CEDIAL (si M19 entra a l’abast està pendent: `Q-223`). No s’hi han d’introduir dades identificatives de pacients. Les dades es desen sense xifrar: l’esborrany del formulari, al navegador de cada persona (`localStorage`), i l’expedient, a les carpetes del servidor (`serveix.py`) o, en un lloc estàtic com GitHub Pages, a la pestanya (`sessionStorage`).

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
| Variables `CEDIAL_ENTORN`, `CEDIAL_VERSIO` i `CEDIAL_NIVELL` | Opcionals: el nom de l’entorn i de la versió que surten a cada línia del registre (per defecte, `local` i una empremta del lloc servit) i el nivell mínim del registre (`DEBUG`, `INFO`, `WARN` o `ERROR`; per defecte, `INFO`). Vegeu [.env.example](../.env.example). |

**El servei de validació va sense contrasenya ni volum**, per decisió del responsable del 2026-12-15. Hi pot entrar qualsevol persona que en tingui l’adreça, i l’expedient es buida a cada desplegament: per conservar-lo, [feu-ne una còpia](#fer-una-còpia-de-lexpedient) abans de desplegar i restaureu-la després.

L’aplicació queda a l’adreça `https://NOM-DEL-SERVEI.sliplane.app`, amb HTTPS, i es torna a construir i a desplegar a cada *push* a la branca (es pot desactivar a la configuració del servei). Després de cada desplegament, vegeu [Comprovar un desplegament](#comprovar-un-desplegament).

El repositori no ha de tenir cap Dockerfile: Sliplane el faria servir en lloc de Railpack i no passaria les proves ni construiria el lloc amb el motor. Tampoc no s’ha de crear el servei a partir d’una branca sense `railpack.json`: Railpack hi veuria només l’`index.html` de l’arrel i publicaria el repositori sencer, tal com és i sense motor.

### Qui hi pot entrar

L’adreça de Sliplane és **pública**: hi pot entrar qualsevol persona que la tingui, i val tot el que diu «Què es publica i què no» sobre publicar el motor, el formulari d’exemple i el logotip. El servidor demana als cercadors que no la indexin.

Qui hi entra també pot llegir, canviar i buidar l’expedient: les carpetes no tenen usuaris.

Amb les variables `CEDIAL_USUARI` i `CEDIAL_CONTRASENYA`, l’aplicació demana aquest usuari i aquesta contrasenya abans de servir res o de desar res (tret de `/salut`, que només diu si el servei està bé: «ok», o un `503` quan no pot escriure a les carpetes de l’expedient). També la demanen les mètriques (`/metriques`). És una sola contrasenya compartida per totes les persones a qui es dona: evita que hi entri qui només té l’adreça, però no distingeix una persona d’una altra. El registre d’auditoria anota què s’ha desat, tret o buidat amb l’usuari compartit, no amb el nom de cada persona, i cada intent d’entrar amb una credencial que no és l’esperada com a `anonim` (vegeu [Què en queda constància](#què-en-queda-constància)). Amb només una de les dues variables, el servidor no s’engega.

L’usuari no pot contenir dos punts («:»): si en té, el servidor no s’engega.

Amb una adreça `http://` la contrasenya viatja sense xifrar: fora del mateix ordinador, feu servir sempre l’adreça `https://` del servei.

### Les carpetes de l’expedient

Cada part del circuit desa el que produeix en una carpeta del servidor i hi recull el que li cal, sense que ningú hagi de descarregar ni carregar fitxers per passar d’una pàgina a la següent:

| Carpeta | Fitxers | Qui hi desa |
|---|---|---|
| `formulari/` | `formulari.json`; `pendent-de-revisio.txt` mentre el revisor encara no l’ha carregat | El formulari, amb «Continua al revisor →». |
| `revisio/` | `revisio.json` | El revisor, a mesura que es revisa i en prémer «Desa supervisió». |
| `M00/` … `M19/` | `entrada.json`, `resultat.json`, `informe.md`, `resum.txt` | El revisor (M04, M05, M06 i M19) i la pàgina de l’expedient: l’entrada, en pujar-la o en posar-hi la de l’expedient sintètic; la resta, en avaluar-la. |
| `M19/` (a més) | `dictamen.md` o `orientacio.md` en lloc de l’informe; `dictamen-signat.md` i `signatura.json` | La pàgina de l’expedient i el revisor, en avaluar M19 (el document que correspon al resultat); la pàgina de l’expedient, en signar el dictamen. Una firma només hi compta si és la del resultat i el dictamen que hi ha ([ADR-012](../docs/specs/adr/ADR-012_ficheros_de_m19_en_las_carpetas.md)). |

- **On són.** A `_dades/`, al costat de `_site/`, o a la carpeta que digui la variable d’entorn `CEDIAL_DADES` (o l’opció `--dades`). Si el servidor no hi pot escriure, no s’engega i ho diu.
- **A Sliplane, sense volum, l’expedient es buida a cada desplegament**: cada versió s’engega en un contenidor nou. Perquè es conservi cal afegir un volum al servei i posar a `CEDIAL_DADES` la ruta on es munta (per exemple, `/dades`). Un servei amb volum no es pot desplegar sense interrupció: mentre canvia de versió, l’aplicació deixa de respondre uns moments.
- **Com es fan servir.** `GET /dades/expedient.js` és el que carrega cada pàgina en obrir-se: el contingut de totes les carpetes. `GET`, `PUT` i `DELETE /dades/CARPETA/FITXER` llegeixen, desen i treuen un fitxer; `DELETE /dades/` les buida totes. Qualsevol fitxer es pot obrir al navegador amb la seva adreça, per exemple `/dades/M05/informe.md`.
- **Què s’hi pot desar.** Només els fitxers de la taula (`CARPETES`), com a text UTF-8 i fins a 1 MB cadascun; qualsevol altra ruta es rebutja. El servidor no interpreta el que hi desa. Són les pàgines les que, en carregar-se, comproven que cada resultat és el de la seva entrada; si no ho és, el mòdul consta com a pendent d’avaluar.
- **Són compartides.** No hi ha usuaris ni versions anteriors: hi ha un sol expedient, tothom qui entra a l’aplicació el veu i el canvia, i si dues persones desen el mateix fitxer queda el de l’última. L’auditoria diu què ha canviat i quan, però no en guarda el contingut. **Està pensat per a casos ficticis**: no s’hi han de posar dades reals.
- **En un lloc estàtic no n’hi ha.** A GitHub Pages, o amb qualsevol altre servidor, `dades/expedient.js` és un fitxer del lloc que no defineix res, i les pàgines desen l’expedient a la pestanya del navegador.

### La correcció de les regles

La pàgina de regles («Revisió de les regles», el quart pas de la portada) desa cada canvi que hi fa una persona revisora (aprovar o treure l’aprovació d’una regla, comentar-la, proposar-ne, editar-ne o retirar-ne una de nova, recuperar un estat anterior o importar una correcció) com un fitxer md a `regles/`: `canvi-0001.md`, `canvi-0002.md`… fins a `canvi-9999.md`. Cada fitxer diu qui l’ha fet (el nom que ha escrit la persona), quan i què ha fet, i porta el canvi en un comentari que la pàgina torna a llegir.

- **La sèrie només creix.** `PUT /dades/regles/canvi-NNNN.md` només desa el número següent al darrer; si no ho és (algú n’ha desat un altre abans, o el número salta), respon `409` (`DAD-409`) i no toca res. Un canvi no es pot treure (`405`, `DAD-405`) i `DELETE /dades/` no buida aquesta carpeta.
- **Com es llegeix.** `GET /dades/regles.js` és el que carrega la pàgina de regles en obrir-se: tota la sèrie, en ordre. Cada canvi també es pot obrir amb la seva adreça, per exemple `/dades/regles/canvi-0001.md`.
- **Els mateixos controls que la resta.** Text UTF-8 de fins a 1 MB, el límit d’escriptures i l’auditoria, que també anota els canvis que es rebutgen. A Sliplane, sense volum, també es perd a cada desplegament: la pàgina permet descarregar la correcció en md o en pdf i tornar-la a importar.
- **En un lloc estàtic** `dades/regles.js` no defineix res i la pàgina desa la correcció a la pestanya del navegador.

### Què fa el servidor

[serveix.py](serveix.py) llegeix a memòria el lloc construït i només respon amb aquests fitxers; a part, llegeix i escriu les carpetes de l’expedient. No executa res i no consulta cap altre servei. A cada resposta:

- `Cache-Control: no-cache`, perquè qui valida vegi sempre la versió desplegada i no una còpia que el navegador hagi guardat;
- una política de seguretat de continguts (`POLITICA`) que prohibeix al navegador carregar res d’un altre lloc i enviar-hi dades: el que s’escriu a l’aplicació només va a les carpetes de l’expedient d’aquest mateix servidor;
- el tipus exacte de cada fitxer, sense el qual el navegador no carrega el motor, i compressió.

### Què en queda constància

- **El registre del servei.** Una línia JSON per petició a la sortida estàndard (a Sliplane, els registres del servei): l’operació, l’estat, la durada i un identificador (`X-Correlation-ID`) que també rep qui ha fet la petició. Cada error porta un codi, el mateix a la resposta (`X-Error-Code`) i al registre. No hi arriba mai el contingut de l’expedient, la consulta d’una adreça ni cap credencial.
- **L’auditoria.** Desar, treure, buidar i voler entrar amb una credencial que no és l’esperada deixen un registre a `<carpeta de dades>/.auditoria/registre.jsonl`: qui (l’usuari compartit; `anonim` si el lloc és obert o si la credencial no era l’esperada; i l’adreça des d’on es connecta tal com la veu el servidor), què, sobre quin fitxer, i l’estat d’abans i el de després com a empremtes, mai el contingut. No surt de la carpeta de dades: no se serveix per HTTP, buidar l’expedient no el toca i la còpia de l’expedient no el porta. Cada registre porta l’empremta de l’anterior. El que no s’hi pot anotar no es fa. Per comprovar que la cadena és íntegra (surt amb codi 0 si ho és i 1 si no):

  ```sh
  python portal/auditoria.py verifica <carpeta de dades>
  ```

### Què se’n pot mesurar i quins límits té

- **Mètriques.** `GET /metriques` dona, en el format de text de Prometheus, les respostes per mètode i estat, quant triguen, els errors per codi, els canvis fets a l’expedient i quants fitxers hi ha. Demana la mateixa credencial que la resta del lloc.
- **Límits.** Cada adreça pot fer 300 escriptures per minut (`CEDIAL_ESCRIPTURES_PER_MINUT`) i 10 intents amb una credencial que no és l’esperada cada cinc minuts. El que en passa rep un `429` amb `Retry-After` («Massa peticions seguides. Torna-ho a provar d’aquí a una estona.»), no es fa i no s’anota a l’auditoria. Llegir no es limita. Cada petició ha d’acabar d’arribar en 30 segons, sencera: si no, rep un `408` i la connexió es tanca; si en aquest temps no n’arriba ni la primera línia, la connexió es tanca sense resposta.

### Comprovar un desplegament

1. **Des del navegador** (és l’única manera de comprovar que el motor carrega): obre l’adreça, entra a «Obre l’expedient» i avalua un mòdul amb l’entrada de l’expedient sintètic. La pàgina ha de dir «Motor a punt», la taula ha de tenir la columna «Carpeta» i, en tornar a carregar la pàgina, el mòdul hi ha de continuar avaluat. Si el servei demana contrasenya, fes-ho amb la contrasenya.
2. **Amb la prova de fum**, que comprova sense obrir cap navegador la salut, l’accés, la pàgina principal, les capçaleres de seguretat, les carpetes, que cada fitxer del motor arriba amb el seu tipus, quants mòduls tenen resultat i les mètriques:

   ```sh
   python portal/fum.py https://NOM-DEL-SERVEI.sliplane.app            # només llegeix
   python portal/fum.py https://NOM-DEL-SERVEI.sliplane.app --escriu   # a més, desa, llegeix i treu un fitxer de prova
   ```

   `--exigeix-moduls N` fa que falli si tenen resultat menys de N mòduls. Si el servei demana contrasenya, la llegeix de les variables `CEDIAL_USUARI` i `CEDIAL_CONTRASENYA`. Surt amb codi 0 si tot va bé.
3. **Des de GitHub**, sense instal·lar res: **Actions → Verifica el desplegament → Run workflow**, amb l’adreça del servei; opcionalment, `escriu` (prova també un cicle desa–llegeix–treu) i `moduls` (quants mòduls han de tenir resultat; per defecte, cap). Fa la mateixa prova de fum i agafa la contrasenya dels secrets `CEDIAL_USUARI` i `CEDIAL_CONTRASENYA` del repositori. No desplega res.

### Fer una còpia de l’expedient

```sh
python portal/copia.py desa --origen <adreça o carpeta de dades> --sortida <fitxer.zip>
python portal/copia.py comprova <fitxer.zip>
python portal/copia.py restaura --copia <fitxer.zip> --desti <adreça o carpeta de dades> [--substitueix]
```

El fitxer de `--sortida` no pot existir: `desa` no n’escriu cap al damunt i acaba amb codi 2. La còpia porta totes les carpetes de l’expedient i l’empremta de cada fitxer; no porta la correcció de les regles (es descarrega des de la seva pàgina), el registre d’auditoria ni l’esborrany del formulari que cada persona té al seu navegador, i no va xifrada. `comprova` no toca res. `restaura` no escriu sobre un expedient que no és buit si no s’hi afegeix `--substitueix`. Contra una adreça, la credencial surt de les variables `CEDIAL_USUARI` i `CEDIAL_CONTRASENYA`, i cada fitxer restaurat passa pels controls del servidor (la llista tancada, l’auditoria i el límit d’escriptures).

## Canviar la demostració

L’expedient d’exemple es defineix a [expedient_demo.py](expedient_demo.py): les entrades dels 19 mòduls es construeixen amb l’API del motor i cada mòdul incorpora l’entrada i l’empremta dels seus antecedents. Per veure’n el resum:

```sh
python portal/expedient_demo.py
```

`tests/test_portal.py` fixa l’estat i la conclusió esperats de cada mòdul: un canvi del motor que alteri la demostració fa fallar el test, i s’ha de revisar abans d’actualitzar-lo.
