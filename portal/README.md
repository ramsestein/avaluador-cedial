# Aplicació web de l’Avaluador CEDIAL

L’Avaluador CEDIAL es distribueix com un lloc estàtic: tot el circuit (formulari, revisió i avaluació) funciona al navegador, sense servidor ni base de dades. Es pot servir en local o publicar a GitHub Pages (`https://ORGANITZACIÓ.github.io/avaluador-cedial/`).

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

Tot s’executa al navegador de qui visita el lloc: cap pàgina envia dades a cap servidor ni carrega res d’internet. El motor és el mateix codi Python que la línia d’ordres, executat amb Pyodide, i dona els mateixos resultats, byte a byte. La demostració es calcula amb el motor en el moment de construir el lloc, de manera que sempre correspon al codi publicat.

## Construir-la en local

Des de l’arrel del repositori (a macOS i Linux, `python3`):

```sh
python portal/obte_pyodide.py          # un sol cop: descarrega l’intèrpret Pyodide (6,4 MB) i el verifica
python portal/construeix.py            # escriu l’aplicació a _site/
python -m http.server 8765 --bind 127.0.0.1 --directory _site
```

i obre `http://localhost:8765/`. Cal servir el lloc: obrint `_site/index.html` amb doble clic el navegador no deixa carregar l’intèrpret, i el motor no funciona.

El constructor només reescriu carpetes que ha creat ell mateix (les marca amb `.portal-cedial`) i es nega a escriure sobre el repositori.

## Què es publica i què no

El lloc conté:

- la llista tancada `PUBLICAT` de [construeix.py](construeix.py): les pàgines anteriors, els scripts del revisor, un formulari d’exemple, el logotip i el full d’estils;
- la carpeta `demo/`, generada;
- el motor (`motor/`): la pàgina de l’expedient, el codi de `motor_cedial/`, les taules de decisió de `disseny/` i els documents de `referencies/` que els paquets verifiquen (uns 7 MB), i l’intèrpret Pyodide (uns 13 MB), que no és al repositori i es descarrega verificat contra [pyodide.lock.json](pyodide.lock.json).

**No** es publiquen els tests, els exemples, les sortides ni les eines de suport. `tests/test_motor_navegador.py` falla si el lloc conté cap altre fitxer.

Les pàgines publicades són les del repositori, amb una sola diferència: al final del formulari i del revisor s’hi afegeixen dos scripts (`AFEGITS`), el pont cap al motor. Al repositori no el porten perquè es puguin obrir sols, amb doble clic.

Abans d’activar la publicació cal tenir present que:

- Un lloc de GitHub Pages és **públic** encara que el repositori sigui privat (i, en un repositori privat, GitHub Pages requereix un pla de pagament). **Publicar l’aplicació és publicar el codi del motor, les taules de decisió i les fonts.** És una decisió de qui respon del projecte.
- El formulari d’exemple (`exemples/formulari-peticionari-complet-sintetic.json`) és fictici, però el seu text situa el pilot en un hospital real. Convé revisar-lo abans de fer-lo públic.
- Totes les pàgines mostren el logotip «Clínic Barcelona» (`marca/clinic-barcelona.png`) amb l’etiqueta «Regles pendents d’aprovació» a la mateixa barra; un test comprova que el logotip no apareix mai sense l’etiqueta. El fitxer és la variant del peu de pàgina del web públic de l’hospital (PNG de 173 × 66 px, descarregat el 06/12/2026). És una marca de l’hospital i el seu avís legal en reserva l’ús: abans de publicar el lloc cal l’autorització de qui gestiona la marca, i convé substituir-lo pel fitxer oficial.
- L’aplicació no emet dictàmens: les regles estan pendents d’aprovació i el motor marca cada resultat com a no aprovat. No s’hi han d’introduir dades identificatives de pacients. Les eines desen dades sense xifrar només al navegador de cada persona: l’esborrany del formulari (`localStorage`) i la sessió de la pestanya (`sessionStorage`).

### El lloc sense motor

```sh
python portal/construeix.py --sense-motor
```

construeix un lloc només amb les eines i la demostració, sense el codi del motor ni cap font: serveix per compartir les eines quan no es vol publicar el motor, o per construir sense haver descarregat Pyodide. En aquest lloc la portada explica el circuit amb el motor a la línia d’ordres ([circuit-sense-motor.html](circuit-sense-motor.html) substitueix el bloc que hi ha entre les marques `<!-- circuit -->` de `index.html`), i el formulari i el revisor són exactament els fitxers del repositori. `tests/test_portal.py` comprova què conté.

## Aspecte

Totes les pàgines carreguen `marca/clinic.css` després dels seus propis estils: paleta (blau pissarra, verd, indi i magenta), tipografia, barra d’identitat amb el logotip, taules, botons i avisos. Segueix l’estètica del playbook de Kodex. No carrega lletres ni imatges de fora: la tipografia és Inter si l’ordinador la té instal·lada i, si no, la del sistema.

## Publicar-la a GitHub Pages

El workflow [`.github/workflows/portal.yml`](../.github/workflows/portal.yml) construeix l’aplicació completa a cada *pull request* (per comprovar que es pot construir). A `main`, passa primer la bateria de proves i la publica **només si les proves passen i GitHub Pages està activat**: amb una prova en vermell el workflow falla i no es publica res. Mentre GitHub Pages no estigui activat, el workflow acaba bé i deixa un avís.

Per activar-lo, una persona administradora del repositori ha d’anar a **Settings → Pages → Build and deployment → Source** i triar **GitHub Actions**. La publicació es fa en el següent *push* a `main`, o manualment des d’**Actions → Portal → Run workflow**.

## Canviar la demostració

L’expedient d’exemple es defineix a [expedient_demo.py](expedient_demo.py): les entrades dels 19 mòduls es construeixen amb l’API del motor i cada mòdul incorpora l’entrada i l’empremta dels seus antecedents. Per veure’n el resum:

```sh
python portal/expedient_demo.py
```

`tests/test_portal.py` fixa l’estat i la conclusió esperats de cada mòdul: un canvi del motor que alteri la demostració fa fallar el test, i s’ha de revisar abans d’actualitzar-lo.
