# Portal web de l’Avaluador CEDIAL

Lloc estàtic per compartir el prototip des de GitHub Pages (`https://ORGANITZACIÓ.github.io/avaluador-cedial/`) o per obrir-lo en local.

## Què conté

| Pàgina | Què és |
|---|---|
| `index.html` | Pàgina d’entrada: el circuit formulari → revisor → motor → pipeline i la taula de mòduls. |
| `formulari/`, `revisor/`, `pipeline/` | Les tres eines HTML del repositori, sense cap canvi. |
| `demo/` | Un expedient **sintètic** recorregut pels 19 mòduls, amb l’entrada, el resultat i l’informe de cada pas. |

Tot s’executa al navegador de qui visita el lloc: cap pàgina envia dades a cap servidor ni carrega res d’internet. El motor **no** s’executa al portal; la demostració es calcula amb el motor real en el moment de construir el lloc, de manera que sempre correspon al codi publicat.

## Què es publica i què no

Només es publica la llista tancada `PUBLICAT` de [construeix.py](construeix.py) (les pàgines anteriors, els scripts del revisor i un formulari d’exemple) i la carpeta `demo/` generada. **No** es publiquen el codi del motor, les fonts normatives, el disseny, les sortides ni els tests. `tests/test_portal.py` falla si el lloc conté cap altre fitxer.

Abans d’activar la publicació cal tenir present que:

- Un lloc de GitHub Pages és **públic** encara que el repositori sigui privat (i, en un repositori privat, GitHub Pages requereix un pla de pagament).
- El formulari d’exemple (`exemples/formulari-peticionari-complet-sintetic.json`) és fictici, però el seu text situa el pilot en un hospital real. Convé revisar-lo abans de fer-lo públic.
- El portal és un prototip: no emet dictàmens i no s’hi han d’introduir dades identificatives de pacients. Les eines desen l’esborrany només al navegador (`localStorage`) de cada persona.

## Construir-lo en local

Des de l’arrel del repositori (a macOS i Linux, `python3`):

```sh
python portal/construeix.py            # escriu el lloc a _site/
python -m http.server 8765 --directory _site
```

i obre `http://localhost:8765/`, o bé obre directament `_site/index.html`, sense servidor. Si s’obre `index.html` des de l’arrel del repositori, les eines funcionen igual, però la demostració no hi és: `demo/dades.js` només existeix al lloc construït.

El constructor només reescriu carpetes que ha creat ell mateix (les marca amb `.portal-cedial`) i es nega a escriure sobre el repositori.

## Publicar-lo a GitHub Pages

El workflow [`.github/workflows/portal.yml`](../.github/workflows/portal.yml) construeix el lloc a cada *pull request* (per comprovar que es pot construir). A `main`, passa primer la bateria de proves i el publica **només si les proves passen i GitHub Pages està activat**: amb una prova en vermell el workflow falla i no es publica res. Mentre GitHub Pages no estigui activat, el workflow acaba bé i deixa un avís.

Per activar-lo, una persona administradora del repositori ha d’anar a **Settings → Pages → Build and deployment → Source** i triar **GitHub Actions**. La publicació es fa en el següent *push* a `main`, o manualment des d’**Actions → Portal → Run workflow**.

## Canviar la demostració

L’expedient d’exemple es defineix a [expedient_demo.py](expedient_demo.py): les entrades dels 19 mòduls es construeixen amb l’API del motor i cada mòdul incorpora l’entrada i l’empremta dels seus antecedents. Per veure’n el resum:

```sh
python portal/expedient_demo.py
```

`tests/test_portal.py` fixa l’estat i la conclusió esperats de cada mòdul: un canvi del motor que alteri la demostració fa fallar el test, i s’ha de revisar abans d’actualitzar-lo.
