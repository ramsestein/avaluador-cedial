"""Serveix el lloc construït per portal/construeix.py. És el que engega l’aplicació desplegada (railpack.json).

Ús, des de l’arrel del projecte:

    python portal/construeix.py                  # abans: escriu el lloc a _site/
    python portal/serveix.py                     # el serveix a http://127.0.0.1:8080/
    python portal/serveix.py --adreca 0.0.0.0    # en un contenidor: accepta connexions de fora

El port és el de la variable d’entorn `PORT`, si n’hi ha; si no, el 8080.

Fa dues coses, i només amb la biblioteca estàndard de Python:

- Serveix el lloc. En engegar llegeix a memòria els fitxers de la carpeta i només respon amb aquests.
- Desa l’expedient (`Magatzem`). És un conjunt tancat de carpetes, una per cada part del circuit, a `_dades/` o a
  la carpeta de la variable d’entorn `CEDIAL_DADES`:

      formulari/   formulari.json                               el que envia el formulari
      revisio/     revisio.json                                 la revisió en curs
      M00/ … M18/  entrada.json  resultat.json  informe.md      el que rep i el que escriu el motor a cada mòdul

  Les pàgines hi desen el que produeixen (`PUT`), cada pàgina hi recull el que li cal en obrir-se (`ESTAT`) i
  qualsevol fitxer es pot obrir amb la seva adreça. No hi ha usuaris: tothom qui entra a l’aplicació veu i
  canvia el mateix expedient. Està pensat per a dades fictícies.

El servidor no executa res ni consulta cap altre servei: el motor s’executa al navegador.

- Cada resposta porta `Cache-Control: no-cache`: el navegador torna a preguntar sempre, i qui valida les regles
  veu la versió desplegada i no una còpia antiga.
- `POLITICA` prohibeix al navegador carregar res d’un altre lloc o enviar dades a cap altre lloc.
- Amb les variables d’entorn `CEDIAL_USUARI` i `CEDIAL_CONTRASENYA`, el lloc demana aquest usuari i aquesta
  contrasenya. Sense, és obert a qui en tingui l’adreça. `SALUT` respon sempre, perquè la plataforma pugui
  comprovar que el servidor funciona.
"""

import argparse
import base64
import gzip
import hashlib
import hmac
import json
import os
import re
import signal
import sys
import threading
from collections import namedtuple
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
LLOC = ROOT / '_site'
PORT = 8080
# Ruta que respon sempre «ok», sense contrasenya: la que mira la plataforma per saber si el servidor funciona.
SALUT = '/salut'
USUARI, CONTRASENYA = 'CEDIAL_USUARI', 'CEDIAL_CONTRASENYA'

# --- Carpetes de l’expedient ---------------------------------------------------------------------------------------
# On es desen, si la variable d’entorn CARPETA_DADES no en diu una altra.
DADES = ROOT / '_dades'
CARPETA_DADES = 'CEDIAL_DADES'
# Tot el que hi ha a les carpetes es demana i es desa sota aquesta ruta: /dades/M05/entrada.json.
API = '/dades/'
# El que llegeix cada pàgina en obrir-se: un script que deixa a window.CEDIAL_DADES el contingut de les carpetes.
# El lloc construït porta en aquesta mateixa ruta un fitxer que no defineix res (portal/construeix.py), per a
# quan el serveix un altre servidor.
ESTAT = API + 'expedient.js'
FORMAT_CARPETES = 'cedial-carpetes-1.0'
# Mida màxima de cada fitxer. Una entrada del motor fa desenes de kB.
LIMIT = 1024 * 1024
MODULS = ['M%02d' % numero for numero in range(19)]
# Llista tancada: carpeta → fitxers que hi pot haver. No s’hi desa res més.
CARPETES = {
    'formulari': ('formulari.json', 'pendent-de-revisio.txt'),
    'revisio': ('revisio.json',),
    **{modul: ('entrada.json', 'resultat.json', 'informe.md', 'resum.txt') for modul in MODULS},
}

UTF8 = '; charset=utf-8'
# Tipus de cada fitxer del lloc. No es deixa al sistema: el navegador no carrega el motor (.mjs, .wasm) si el
# tipus no és exacte, i el que diu cada sistema operatiu és diferent.
TIPUS = {
    '.css': 'text/css' + UTF8,
    '.html': 'text/html' + UTF8,
    '.js': 'text/javascript' + UTF8,
    '.json': 'application/json' + UTF8,
    '.md': 'text/plain' + UTF8,
    '.mjs': 'text/javascript' + UTF8,
    '.pdf': 'application/pdf',
    '.png': 'image/png',
    '.py': 'text/plain' + UTF8,
    '.txt': 'text/plain' + UTF8,
    '.wasm': 'application/wasm',
    '.zip': 'application/zip',
}
ALTRES = 'application/octet-stream'
# Fitxers que s’envien comprimits als navegadors que ho accepten. Els altres ja ho estan.
COMPRIMIBLES = {'.css', '.html', '.js', '.json', '.md', '.mjs', '.py', '.wasm'}

# Què pot fer el navegador amb aquestes pàgines: tot ve d’aquest lloc i res no en surt. Les pàgines porten els
# scripts i els estils a dins ('unsafe-inline') i el motor és WebAssembly ('wasm-unsafe-eval').
POLITICA = '; '.join(
    [
        "default-src 'self'",
        "script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval'",
        "style-src 'self' 'unsafe-inline'",
        "img-src 'self' data: blob:",
        "connect-src 'self'",
        "worker-src 'self' blob:",
        "object-src 'none'",
        "base-uri 'self'",
        "form-action 'none'",
        "frame-ancestors 'none'",
    ]
)
# Capçaleres de totes les respostes, també les d’error.
CAPCALERES = {
    'Cache-Control': 'no-cache',
    'Content-Security-Policy': POLITICA,
    'Referrer-Policy': 'no-referrer',
    'X-Content-Type-Options': 'nosniff',
    'X-Frame-Options': 'DENY',
    'X-Robots-Tag': 'noindex, nofollow',
}

Recurs = namedtuple('Recurs', 'tipus dades comprimit empremta')


class ErrorServidor(Exception):
    pass


def carrega(carpeta):
    """Els fitxers del lloc: ruta que demana el navegador → Recurs. Només es respon amb el que hi ha aquí."""
    carpeta = Path(carpeta)
    if not (carpeta / 'index.html').is_file():
        raise ErrorServidor(f'{carpeta} no conté el lloc construït. Abans cal executar: python portal/construeix.py')
    lloc = {}
    for fitxer in sorted(carpeta.rglob('*')):
        rel = fitxer.relative_to(carpeta)
        # Els fitxers que comencen amb un punt són marques del constructor, no pàgines.
        if not fitxer.is_file() or any(part.startswith('.') for part in rel.parts):
            continue
        dades, sufix = fitxer.read_bytes(), fitxer.suffix.lower()
        comprimit = gzip.compress(dades, 6, mtime=0) if sufix in COMPRIMIBLES else None
        if comprimit is not None and len(comprimit) >= len(dades):
            comprimit = None
        lloc['/' + rel.as_posix()] = Recurs(
            TIPUS.get(sufix, ALTRES), dades, comprimit, hashlib.sha256(dades).hexdigest()[:32]
        )
    return lloc


class Magatzem:
    """Les carpetes de l’expedient. Només hi ha els fitxers de `CARPETES`, i cada un és text UTF-8."""

    def __init__(self, carpeta):
        self.carpeta = Path(carpeta).resolve()
        self.pany = threading.Lock()
        try:
            for nom in CARPETES:
                (self.carpeta / nom).mkdir(parents=True, exist_ok=True)
            prova = self.carpeta / '.prova'
            prova.write_bytes(b'')
            prova.unlink()
        except OSError as exc:
            raise ErrorServidor(
                f'No es pot escriure a la carpeta de l’expedient ({self.carpeta}): {exc}. '
                f'Se’n pot indicar una altra amb la variable {CARPETA_DADES}.'
            ) from exc

    def fitxer(self, ruta):
        """El fitxer d’una ruta com /dades/M05/entrada.json, o None si no és de la llista tancada."""
        parts = ruta[len(API) :].split('/') if ruta.startswith(API) else []
        if len(parts) == 2 and parts[1] in CARPETES.get(parts[0], ()):
            return self.carpeta / parts[0] / parts[1]
        return None

    def llegeix(self, fitxer):
        with self.pany:
            try:
                return fitxer.read_bytes()
            except OSError:
                return None

    def desa(self, fitxer, dades):
        """Escriu el fitxer sencer o no el toca: qui el llegeix alhora no en veu mai la meitat."""
        provisional = fitxer.with_name('.' + fitxer.name + '.nou')
        with self.pany:
            provisional.write_bytes(dades)
            os.replace(provisional, fitxer)

    def treu(self, fitxer):
        with self.pany:
            fitxer.unlink(missing_ok=True)

    def buida(self):
        with self.pany:
            for carpeta, noms in CARPETES.items():
                for nom in noms:
                    (self.carpeta / carpeta / nom).unlink(missing_ok=True)

    def tot(self):
        """Carpeta → {fitxer: text} amb el que hi ha ara. Les carpetes buides també hi són."""
        contingut: dict[str, dict[str, str]] = {}
        with self.pany:
            for carpeta, noms in CARPETES.items():
                contingut[carpeta] = {}
                for nom in noms:
                    try:
                        contingut[carpeta][nom] = (self.carpeta / carpeta / nom).read_bytes().decode('utf-8')
                    except (OSError, UnicodeDecodeError):
                        continue
        return contingut

    def estat(self):
        """El script que carreguen les pàgines: el contingut de les carpetes, a window.CEDIAL_DADES."""
        dades = {'format': FORMAT_CARPETES, 'limit': LIMIT, 'carpetes': self.tot()}
        # ensure_ascii: el text de les carpetes no pot tancar el script ni canviar-ne el sentit.
        return ('window.CEDIAL_DADES = ' + json.dumps(dades, ensure_ascii=True, sort_keys=True) + ';\n').encode('ascii')


def credencial(entorn):
    """El que ha d’enviar el navegador per entrar, o None si el lloc és obert."""
    usuari, contrasenya = entorn.get(USUARI, ''), entorn.get(CONTRASENYA, '')
    if not usuari and not contrasenya:
        return None
    if not usuari or not contrasenya:
        # Amb només una de les dues el lloc quedaria obert sense que ningú ho hagués decidit.
        raise ErrorServidor(f'Per demanar contrasenya calen les dues variables: {USUARI} i {CONTRASENYA}.')
    if ':' in usuari:
        raise ErrorServidor(f'{USUARI} no pot contenir dos punts.')
    return base64.b64encode((usuari + ':' + contrasenya).encode('utf-8'))


def carpeta_dades(entorn, indicada=None):
    """On es desa l’expedient: la carpeta que es demana, la de la variable d’entorn o `DADES`."""
    return Path(indicada or entorn.get(CARPETA_DADES, '').strip() or DADES)


def port_de(entorn):
    valor = entorn.get('PORT', '').strip()
    if not valor:
        return PORT
    if not valor.isdigit() or not 0 < int(valor) < 65536:
        raise ErrorServidor('La variable PORT ha de ser un número de port.')
    return int(valor)


def accepta_gzip(capcalera):
    trobat = re.search(r'(?:^|,)\s*gzip\s*(?:;\s*q=([0-9.]+))?\s*(?:,|$)', capcalera or '', re.I)
    if trobat is None:
        return False
    try:
        return trobat.group(1) is None or float(trobat.group(1)) > 0
    except ValueError:
        return False


class Peticio(BaseHTTPRequestHandler):
    server: 'Servidor'
    server_version = 'CEDIAL'
    sys_version = ''

    def do_GET(self):
        self.respon(amb_cos=True)

    def do_HEAD(self):
        self.respon(amb_cos=False)

    def do_PUT(self):
        self.canvia(desa=True)

    def do_DELETE(self):
        self.canvia(desa=False)

    def end_headers(self):
        for nom, valor in CAPCALERES.items():
            self.send_header(nom, valor)
        super().end_headers()

    def envia(self, estat, tipus, cos, amb_cos, capcaleres=()):
        self.send_response(estat)
        if tipus:
            self.send_header('Content-Type', tipus)
        for nom, valor in capcaleres:
            self.send_header(nom, valor)
        self.send_header('Content-Length', str(len(cos)))
        self.end_headers()
        if amb_cos and cos:
            self.wfile.write(cos)

    def text(self, estat, missatge, amb_cos, capcaleres=()):
        self.envia(estat, 'text/plain' + UTF8, (missatge + '\n').encode('utf-8'), amb_cos, capcaleres)

    def demana_credencial(self, amb_cos):
        self.text(
            401,
            'Cal l’usuari i la contrasenya que t’han donat amb l’adreça.',
            amb_cos,
            [('WWW-Authenticate', 'Basic realm="Avaluador CEDIAL", charset="UTF-8"')],
        )

    def autoritzada(self):
        esperada = self.server.credencial
        if esperada is None:
            return True
        esquema, _, valor = self.headers.get('Authorization', '').partition(' ')
        return esquema.lower() == 'basic' and hmac.compare_digest(valor.strip().encode('utf-8'), esperada)

    def respon(self, amb_cos):
        ruta = unquote(urlsplit(self.path).path)
        if ruta == SALUT:
            return self.text(200, 'ok', amb_cos)
        if not self.autoritzada():
            return self.demana_credencial(amb_cos)
        if self.server.magatzem is not None and ruta.startswith(API):
            return self.carpetes(ruta, amb_cos)
        lloc = self.server.lloc
        if ruta.endswith('/'):
            ruta += 'index.html'
        recurs = lloc.get(ruta)
        if recurs is None:
            if ruta + '/index.html' in lloc:
                # Una carpeta sense la barra final: les pàgines enllacen els seus fitxers amb rutes relatives.
                return self.envia(301, '', b'', amb_cos, [('Location', quote(ruta) + '/')])
            return self.text(404, 'Aquesta pàgina no existeix.', amb_cos)
        comprimit = recurs.comprimit is not None and accepta_gzip(self.headers.get('Accept-Encoding'))
        etiqueta = '"' + recurs.empremta + ('-gzip' if comprimit else '') + '"'
        capcaleres = [('ETag', etiqueta)]
        if recurs.comprimit is not None:
            capcaleres.append(('Vary', 'Accept-Encoding'))
        demanades = {valor.strip().removeprefix('W/') for valor in self.headers.get('If-None-Match', '').split(',')}
        if etiqueta in demanades or '*' in demanades:
            # El navegador ja té aquesta mateixa versió.
            self.send_response(304)
            for nom, valor in capcaleres:
                self.send_header(nom, valor)
            return self.end_headers()
        if comprimit:
            capcaleres.append(('Content-Encoding', 'gzip'))
        self.envia(200, recurs.tipus, recurs.comprimit if comprimit else recurs.dades, amb_cos, capcaleres)

    def carpetes(self, ruta, amb_cos):
        """El que hi ha a les carpetes de l’expedient: tot alhora (`ESTAT`) o un fitxer."""
        magatzem = self.server.magatzem
        if ruta == ESTAT:
            cos, tipus = magatzem.estat(), TIPUS['.js']
        else:
            fitxer = magatzem.fitxer(ruta)
            cos = magatzem.llegeix(fitxer) if fitxer else None
            if cos is None:
                return self.text(404, 'Aquest fitxer no és a les carpetes de l’expedient.', amb_cos)
            tipus = TIPUS[fitxer.suffix]
        capcaleres = [('Vary', 'Accept-Encoding')]
        if accepta_gzip(self.headers.get('Accept-Encoding')) and len(cos) > 1024:
            cos = gzip.compress(cos, 6, mtime=0)
            capcaleres.append(('Content-Encoding', 'gzip'))
        self.envia(200, tipus, cos, amb_cos, capcaleres)

    def canvia(self, desa):
        """Desa un fitxer a la seva carpeta (PUT) o el treu (DELETE). `DELETE /dades/` les buida totes."""
        self.close_connection = True
        ruta = unquote(urlsplit(self.path).path)
        magatzem = self.server.magatzem
        # El cos es llegeix abans de respondre, també el d’una petició que es rebutja: si no, qui l’envia veu que
        # la connexió es talla i no la resposta que en diu el motiu. Un cos més gran que el límit no es llegeix.
        mida = self.headers.get('Content-Length', '')
        dades = self.rfile.read(int(mida)) if mida.isdigit() and int(mida) <= LIMIT else b''
        if ruta == SALUT:
            return self.text(405, 'Aquesta ruta només es pot llegir.', True, [('Allow', 'GET, HEAD')])
        if not self.autoritzada():
            return self.demana_credencial(True)
        fitxer = magatzem.fitxer(ruta) if magatzem is not None else None
        if fitxer is None and not (magatzem is not None and ruta == API and not desa):
            return self.text(404, 'Aquí no s’hi pot desar res: no és cap fitxer de les carpetes de l’expedient.', True)
        try:
            if not desa:
                if fitxer is None:
                    magatzem.buida()
                else:
                    magatzem.treu(fitxer)
                return self.text(200, 'tret', True)
            if not mida.isdigit():
                return self.text(411, 'Cal dir la mida del fitxer.', True)
            if int(mida) > LIMIT:
                return self.text(413, f'El fitxer és massa gran: el límit és de {LIMIT // 1024} kB.', True)
            if len(dades) != int(mida):
                return self.text(400, 'El fitxer no ha arribat sencer.', True)
            try:
                dades.decode('utf-8')
            except UnicodeDecodeError:
                return self.text(400, 'A les carpetes de l’expedient només s’hi desa text UTF-8.', True)
            magatzem.desa(fitxer, dades)
            self.text(200, 'desat', True)
        except OSError as exc:
            self.text(500, 'El servidor no ha pogut escriure a les carpetes de l’expedient: ' + str(exc), True)


class Servidor(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, adreca, lloc, credencial=None, magatzem=None):
        super().__init__(adreca, Peticio)
        self.lloc = lloc
        self.credencial = credencial
        # Sense magatzem només se serveix el lloc: les pàgines desen l’expedient a la pestanya.
        self.magatzem = magatzem


def atura(*_):
    raise KeyboardInterrupt


def main(argv=None):
    parser = argparse.ArgumentParser(description='Serveix el lloc construït del portal CEDIAL i en desa l’expedient.')
    parser.add_argument('--lloc', type=Path, default=LLOC, help='Carpeta del lloc construït; per defecte, _site/.')
    parser.add_argument(
        '--dades',
        type=Path,
        help=f'Carpeta on es desa l’expedient; per defecte, la de la variable {CARPETA_DADES} o _dades/.',
    )
    parser.add_argument(
        '--adreca',
        default='127.0.0.1',
        help='Adreça on escolta; per defecte, només aquest ordinador. En un contenidor, 0.0.0.0.',
    )
    parser.add_argument('--port', type=int, help='Port on escolta; per defecte, el de la variable PORT o el 8080.')
    args = parser.parse_args(argv)
    try:
        port = args.port if args.port is not None else port_de(os.environ)
        lloc, clau = carrega(args.lloc), credencial(os.environ)
        magatzem = Magatzem(carpeta_dades(os.environ, args.dades))
        servidor = Servidor((args.adreca, port), lloc, clau, magatzem)
    except (ErrorServidor, OSError, OverflowError) as exc:
        print('No s’ha engegat el servidor: ' + str(exc), file=sys.stderr)
        return 2
    # Un contenidor s’atura amb SIGTERM: sense això, el procés principal no hi respon i triga a aturar-se.
    signal.signal(signal.SIGTERM, atura)
    acces = 'amb contrasenya' if servidor.credencial else 'obert'
    print(
        f'{len(servidor.lloc)} fitxers, {acces}, a http://{args.adreca}:{servidor.server_address[1]}/ · '
        f'expedient a {magatzem.carpeta}',
        flush=True,
    )
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        servidor.server_close()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
