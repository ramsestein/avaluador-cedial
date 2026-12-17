"""Serveix el lloc construït per portal/construeix.py. És el que engega l’aplicació desplegada (railpack.json).

Ús, des de l’arrel del projecte:

    python portal/construeix.py                  # abans: escriu el lloc a _site/
    python portal/serveix.py                     # el serveix a http://127.0.0.1:8080/
    python portal/serveix.py --adreca 0.0.0.0    # en un contenidor: accepta connexions de fora

El port és el de la variable d’entorn `PORT`, si n’hi ha; si no, el 8080.

Fa tres coses, i només amb la biblioteca estàndard de Python:

- Serveix el lloc. En engegar llegeix a memòria els fitxers de la carpeta i només respon amb aquests.
- Desa l’expedient (`Magatzem`). És un conjunt tancat de carpetes, una per cada part del circuit, a `_dades/` o a
  la carpeta de la variable d’entorn `CEDIAL_DADES`:

      formulari/   formulari.json                               el que envia el formulari
      revisio/     revisio.json                                 la revisió en curs
      M00/ … M19/  entrada.json  resultat.json  informe.md      el que rep i el que escriu el motor a cada mòdul
      M19/         dictamen.md  orientacio.md                 el document de M19 en lloc de l’informe (ADR-012)
                   dictamen-signat.md  signatura.json         la firma interna d’un dictamen M19

  Les pàgines hi desen el que produeixen (`PUT`), cada pàgina hi recull el que li cal en obrir-se (`ESTAT`) i
  qualsevol fitxer es pot obrir amb la seva adreça. No hi ha usuaris: tothom qui entra a l’aplicació veu i
  canvia el mateix expedient. Està pensat per a dades fictícies.
- Desa la correcció de les regles (`SERIE`): a `regles/`, un md per cada canvi que fa una persona revisora a la
  pàgina de regles, `canvi-0001.md`, `canvi-0002.md`… La sèrie només creix: s’hi afegeix el número següent
  (si no, `DAD-409`), un canvi no es treu (`DAD-405`) i buidar l’expedient no la toca. La pàgina de regles la
  rep sencera a `SERIE_REGLES`.

El servidor no executa res ni consulta cap altre servei: el motor s’executa al navegador.

- Cada resposta porta `Cache-Control: no-cache`: el navegador torna a preguntar sempre, i qui valida les regles
  veu la versió desplegada i no una còpia antiga.
- `POLITICA` prohibeix al navegador carregar res d’un altre lloc o enviar dades a cap altre lloc.
- Amb les variables d’entorn `CEDIAL_USUARI` i `CEDIAL_CONTRASENYA`, el lloc demana aquest usuari i aquesta
  contrasenya. Sense, és obert a qui en tingui l’adreça. `SALUT` respon sempre, perquè la plataforma pugui
  comprovar que el servidor funciona i que pot desar l’expedient.

Què en queda escrit (`Registre`): una línia JSON per petició a la sortida estàndard, amb l’operació, l’estat, la
durada i un identificador (`X-Correlation-ID`) que també rep qui l’ha feta. Cada error porta un codi d’`ERRORS`,
el mateix a la resposta (`X-Error-Code`) i al registre. Al registre no hi arriba mai el contingut de l’expedient,
la consulta d’una adreça ni cap credencial. Les variables `CEDIAL_ENTORN`, `CEDIAL_VERSIO` i `CEDIAL_NIVELL` en
diuen l’entorn, la versió i el nivell mínim.

Què se’n pot demostrar (`portal/auditoria.py`): desar, treure, buidar i voler entrar amb una credencial que no és
l’esperada deixen un registre a `<carpeta de dades>/.auditoria/registre.jsonl`, encadenat amb l’anterior, i una
còpia al registre del servei marcada amb `"audit": true`. El que no s’hi pot anotar no es fa (`AUD-500`).

Quin fre té (`Limit`): cada adreça pot fer `LIMIT_ESCRIPTURES` escriptures per minut i `LIMIT_ENTRADES` intents amb
una credencial que no és l’esperada cada cinc minuts. El que en passa rep un 429 (`LIM-429`) amb `Retry-After`, no
es fa i no s’anota a l’auditoria. Llegir no es limita, ni tampoc qui entra amb la credencial bona. Les escriptures
per minut es poden fixar en desplegar amb la variable `ESCRIPTURES`: avaluar un expedient sencer en són unes 76, i
darrere d’un intermediari totes les persones poden compartir adreça.

Què se’n pot mesurar (`Metriques`): a `METRIQUES`, en el format de text de Prometheus, les respostes per mètode
i estat, quant triguen, els errors per codi, els canvis fets a l’expedient i quants fitxers hi ha. Compten
respostes i no persones.
"""

import argparse
import base64
import gzip
import hashlib
import hmac
import io
import json
import math
import os
import re
import secrets
import signal
import socket
import sys
import threading
import time
import traceback
from collections import deque, namedtuple
from contextlib import suppress
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from portal import auditoria  # noqa: E402

LLOC = ROOT / '_site'
PORT = 8080
# Ruta que respon «ok» sense contrasenya: la que mira la plataforma per saber si el servidor funciona.
SALUT = '/salut'
# Les mètriques del servei, en el format de text de Prometheus. Amb contrasenya, també la demana.
METRIQUES = '/metriques'
USUARI, CONTRASENYA = 'CEDIAL_USUARI', 'CEDIAL_CONTRASENYA'

# --- Carpetes de l’expedient ---------------------------------------------------------------------------------------
# On es desen, si la variable d’entorn CARPETA_DADES no en diu una altra.
DADES = ROOT / '_dades'
CARPETA_DADES = 'CEDIAL_DADES'
# Quantes escriptures per minut pot fer cada adreça, si no han de ser les del disseny (`LIMIT_ESCRIPTURES`).
ESCRIPTURES = 'CEDIAL_ESCRIPTURES_PER_MINUT'
MAXIM_ESCRIPTURES = 100_000
# Tot el que hi ha a les carpetes es demana i es desa sota aquesta ruta: /dades/M05/entrada.json.
API = '/dades/'
# El que llegeix cada pàgina en obrir-se: un script que deixa a window.CEDIAL_DADES el contingut de les carpetes.
# El lloc construït porta en aquesta mateixa ruta un fitxer que no defineix res (portal/construeix.py), per a
# quan el serveix un altre servidor.
ESTAT = API + 'expedient.js'
FORMAT_CARPETES = 'cedial-carpetes-1.0'
# Mida màxima de cada fitxer. Una entrada del motor fa desenes de kB.
LIMIT = 1024 * 1024
MODULS = ['M%02d' % numero for numero in range(20)]
# Llista tancada: carpeta → fitxers que hi pot haver. No s’hi desa res més. M19 escriu un dictamen o una orientació
# en lloc de l’informe, i la firma interna d’un dictamen hi afegeix el dictamen signat i el registre (ADR-012).
CARPETES = {
    'formulari': ('formulari.json', 'pendent-de-revisio.txt'),
    'revisio': ('revisio.json',),
    **{modul: ('entrada.json', 'resultat.json', 'informe.md', 'resum.txt') for modul in MODULS[:-1]},
    'M19': (
        'entrada.json',
        'resultat.json',
        'informe.md',
        'resum.txt',
        'dictamen.md',
        'orientacio.md',
        'dictamen-signat.md',
        'signatura.json',
    ),
}
# La correcció de les regles (P-005, ADR-011): a part de la llista tancada, una sèrie de canvis que només creix,
# regles/canvi-0001.md, canvi-0002.md… S’hi afegeix el número següent; no se sobreescriu ni es treu res, i buidar
# l’expedient no la toca. La pàgina de regles la rep sencera a `SERIE_REGLES`; les altres pàgines no la carreguen.
SERIE = 'regles'
CANVI = re.compile(r'canvi-([0-9]{4})\.md')
MAXIM_CANVIS = 9999
SERIE_REGLES = API + 'regles.js'
FORMAT_SERIE = 'cedial-canvis-regles-1.0'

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

# --- Registre i errors ---------------------------------------------------------------------------------------------
SERVEI = 'avaluador-cedial'
ENTORN, VERSIO, NIVELL = 'CEDIAL_ENTORN', 'CEDIAL_VERSIO', 'CEDIAL_NIVELL'
NIVELLS = {'DEBUG': 10, 'INFO': 20, 'WARN': 30, 'ERROR': 40}
# Capçalera amb l’identificador de la petició, que qui la fa pot triar, i la que diu quin error ha estat.
CORRELACIO, CODI_ERROR = 'X-Correlation-ID', 'X-Error-Code'
IDENTIFICADOR = re.compile(r'[A-Za-z0-9._-]{8,64}')
# `traceparent` (W3C Trace Context), que envia un servidor intermedi que traça: versió, traça, tram i marques.
TRACA = re.compile(r'(?!ff)[0-9a-f]{2}-(?!0{32})([0-9a-f]{32})-(?!0{16})[0-9a-f]{16}-[0-9a-f]{2}')
# Catàleg d’errors: codi → (estat HTTP, nivell al registre). El codi va a la resposta i al registre; el text de
# la resposta no diu mai res de dins del servidor.
ERRORS = {
    'AUT-401': (401, 'WARN'),  # falta l’usuari i la contrasenya, o no són els esperats
    'LLOC-404': (404, 'WARN'),  # no és cap fitxer del lloc
    'DAD-404': (404, 'WARN'),  # no és cap fitxer de les carpetes de l’expedient
    'DAD-411': (411, 'WARN'),  # no es diu la mida del fitxer que es vol desar
    'DAD-413': (413, 'WARN'),  # el fitxer passa de LIMIT
    'DAD-400-INCOMPLET': (400, 'WARN'),  # han arribat menys octets dels anunciats
    'DAD-400-UTF8': (400, 'WARN'),  # el fitxer no és text UTF-8
    'DAD-409': (409, 'WARN'),  # el canvi no és el següent de la sèrie de les regles: ja hi és o deixaria un forat
    'DAD-405': (405, 'WARN'),  # un canvi de la sèrie de les regles no es pot treure
    'DAD-500': (500, 'ERROR'),  # el sistema no deixa escriure a les carpetes
    'AUD-500': (500, 'ERROR'),  # l’acció no es pot anotar a l’auditoria, i per això no es fa
    'LIM-429': (429, 'WARN'),  # massa escriptures o massa intents d’entrada seguits des d’una adreça
    'SAL-405': (405, 'WARN'),  # SALUT només es pot llegir
    'SAL-503': (503, 'ERROR'),  # no es pot desar l’expedient: el servei no està bé
    'MTR-405': (405, 'WARN'),  # METRIQUES només es pot llegir
    'MET-501': (501, 'WARN'),  # un mètode que el servidor no admet
    'PET-400': (400, 'WARN'),  # la petició no es pot llegir
    'PET-408': (408, 'WARN'),  # la petició no ha acabat d’arribar dins de TEMPS_CONNEXIO
    'PET-414': (414, 'WARN'),  # l’adreça és massa llarga
    'PET-431': (431, 'WARN'),  # les capçaleres són massa llargues
    'PET-505': (505, 'WARN'),  # una versió d’HTTP que el servidor no parla
    'INT-500': (500, 'ERROR'),  # una fallada que no s’esperava
}
# El servei no s’ha pogut engegar. No és cap resposta: només surt al registre.
NO_ENGEGA = 'ENG-001'
# Una línia del registre no s’ha pogut escriure. Tampoc no és cap resposta: surt per la sortida d’errors.
NO_ESCRIU = 'REG-001'
# El que la còpia d’un registre d’auditoria porta al registre del servei: tot menys l’adreça de qui es connecta.
COPIA_AUDITORIA = ('n', 'accio', 'recurs', 'resultat', 'abans_sha256', 'despres_sha256', 'mida', 'anterior', 'empremta')
# Rutes que només es poden llegir: operació i codi de l’error de qui hi vol escriure.
NOMES_LECTURA = {SALUT: ('salut', 'SAL-405'), METRIQUES: ('metriques', 'MTR-405')}

# --- Límits --------------------------------------------------------------------------------------------------------
# (quants, en quants segons) per adreça: escriptures a l’expedient, i intents amb una credencial que no és l’esperada.
LIMIT_ESCRIPTURES = (300, 60)
LIMIT_ENTRADES = (10, 300)
# Adreces que es recorden alhora: la taula no pot créixer sense límit.
ADRECES = 10_000
# Segons que una connexió pot estar sense enviar ni rebre res. Una petició que no acaba d’arribar no pot tenir un
# fil ocupat sense fi.
TEMPS_CONNEXIO = 30
# El que diu el sistema quan s’esgota aquest temps. A Python 3.9, `socket.timeout` encara no és `TimeoutError`.
TEMPS_ESGOTAT = (TimeoutError, socket.timeout)
# Una resposta s’envia a trossos d’aquesta mida: el temps màxim és per a cada tros i no per a tota la resposta.
TROS = 64 * 1024
# La mida d’un cos: d’una a deu xifres planes. `str.isdigit` també accepta xifres d’altres alfabets, que `int` no
# sap llegir, i `int` es nega a llegir milers de xifres: cap de les dues coses no pot acabar en un error intern.
MIDA = re.compile(r'[0-9]{1,10}')
# Un enter d’una variable d’entorn. `str.isdigit` no serveix: accepta «²», que `int` no sap llegir.
ENTER = re.compile(r'[0-9]{1,6}')
# Segons que val el que `SALUT` ha vist en provar d’escriure a les carpetes: la plataforma la mira cada pocs
# segons i no cal escriure a cada mirada.
MEMORIA_SALUT = 5
# El fitxer amb què es prova que s’hi pot escriure. És fora de les carpetes de l’expedient: no surt a l’estat.
PROVA = '.prova'
# El que es deixa al registre d’un text que ve de fora o d’una fallada: el mètode i el que diu una excepció.
MAXIM_METODE, MAXIM_DETALL = 16, 400

# --- Mètriques -----------------------------------------------------------------------------------------------------
TIPUS_METRIQUES = 'text/plain; version=0.0.4' + UTF8
# Els mètodes que es compten amb el seu nom. Qualsevol altre és «altres»: una etiqueta no pot créixer sense límit.
METODES = ('GET', 'HEAD', 'PUT', 'DELETE', 'POST', 'OPTIONS', 'PATCH')
# Límits de l’histograma de durades, en segons.
GALLEDES = (0.05, 0.1, 0.25, 0.5, 1, 2.5)

Recurs = namedtuple('Recurs', 'tipus dades comprimit empremta')


class ErrorServidor(Exception):
    pass


class CanviNoSeguent(Exception):
    """El canvi de la sèrie de les regles no és el número següent al darrer: ja hi és o deixaria un forat."""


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


def versio_del_lloc(lloc):
    """Nom de la versió que se serveix quan ningú no n’ha dit cap: una empremta de tots els fitxers del lloc."""
    resum = hashlib.sha256()
    for ruta in sorted(lloc):
        resum.update((ruta + '\0' + lloc[ruta].empremta + '\n').encode('utf-8'))
    return 'lloc-' + resum.hexdigest()[:12]


def retalla(text, maxim):
    """El text, o el seu començament amb uns punts suspensius si passa del màxim."""
    return text if len(text) <= maxim else text[:maxim] + '…'


def detall_de(exc):
    """Una fallada, per al registre: de quina mena és, què diu (acotat) i on ha passat."""
    passos = traceback.extract_tb(exc.__traceback__)
    lloc = f' ({Path(passos[-1].filename).name}:{passos[-1].lineno})' if passos else ''
    return f'{type(exc).__name__}: {retalla(str(exc), MAXIM_DETALL)}{lloc}'


class Registre:
    """El registre del servei: una línia JSON per fet, amb els mateixos camps a totes.

    No hi arriba mai el contingut de l’expedient, la consulta d’una adreça ni cap credencial: qui crida `escriu`
    només hi passa camps que es poden llegir. Sense `sortida` no s’escriu enlloc.
    """

    def __init__(self, sortida=None, entorn='local', versio='', nivell='INFO', errors=None):
        self.sortida, self.entorn, self.versio = sortida, entorn, versio
        # Per on es diu el que no es pot dir al registre: la sortida d’errors.
        self.errors = errors
        # Línies que no s’han pogut escriure des que el procés està engegat: surt a les mètriques.
        self.fallades = 0
        self.minim = NIVELLS[nivell]
        self.pany = threading.Lock()
        # Identificador de les línies que no són de cap petició: les d’engegar i aturar aquest procés.
        self.proces = secrets.token_hex(16)

    def linia(self, nivell, missatge, operacio, correlation_id, trace_id, camps):
        """El text d’una línia. Els camps sense valor no hi surten."""
        ara = datetime.now(timezone.utc)
        linia = {
            'timestamp': ara.strftime('%Y-%m-%dT%H:%M:%S.') + '%03dZ' % (ara.microsecond // 1000),
            'level': nivell,
            'service': SERVEI,
            'environment': self.entorn,
            'version': self.versio,
            'message': missatge,
            'correlation_id': correlation_id or self.proces,
            'trace_id': trace_id or self.proces,
            'operation': operacio,
        }
        linia.update((nom, valor) for nom, valor in camps.items() if valor is not None)
        # ensure_ascii: la línia es pot escriure a qualsevol consola i cap text no la pot partir en dues.
        return json.dumps(linia, ensure_ascii=True) + '\n'

    def escriu(self, nivell, missatge, operacio, correlation_id=None, trace_id=None, **camps):
        """Escriu una línia. Si no es pot escriure, es compta i es diu per la sortida d’errors: no atura res."""
        if self.sortida is None or NIVELLS[nivell] < self.minim:
            return
        text = self.linia(nivell, missatge, operacio, correlation_id, trace_id, camps)
        try:
            with self.pany:
                self.sortida.write(text)
                self.sortida.flush()
        except (OSError, ValueError) as exc:
            self.fallades += 1
            self.avisa(
                'No s’ha pogut escriure una línia al registre.',
                operacio,
                correlation_id,
                trace_id,
                error_code=NO_ESCRIU,
                detail=detall_de(exc),
            )

    def avisa(self, missatge, operacio, correlation_id=None, trace_id=None, **camps):
        """Una línia d’ERROR per la sortida d’errors: el que no es pot dir al registre, o no en pot dependre."""
        if self.errors is None:
            return
        text = self.linia('ERROR', missatge, operacio, correlation_id, trace_id, camps)
        try:
            with self.pany:
                self.errors.write(text)
                self.errors.flush()
        except (OSError, ValueError):
            # Tampoc no es pot escriure per la sortida d’errors: en queda el comptador de les mètriques.
            self.fallades += 1


class Limit:
    """No més de `maxim` fets d’una mateixa adreça cada `finestra` segons, amb una finestra que llisca.

    L’adreça és la de l’altre extrem de la connexió, tal com la veu el procés: darrere d’un intermediari, totes les
    persones poden compartir-la. L’estat és a la memòria: es perd en aturar el procés.
    """

    def __init__(self, maxim, finestra, rellotge=time.monotonic, adreces=ADRECES):
        self.maxim, self.finestra, self.rellotge, self.adreces = maxim, finestra, rellotge, adreces
        self.pany = threading.Lock()
        # Adreça → moments dels seus fets dins de la finestra. L’ordre és el de la darrera vegada que s’han vist.
        self.fets: dict[str, deque[float]] = {}

    def passa(self, adreca):
        """Compta un fet d’aquesta adreça, si encara en pot fer. Torna 0, o els segons que ha d’esperar.

        El que es refusa no es compta: insistir no allarga l’espera.
        """
        ara = self.rellotge()
        with self.pany:
            fets = self.fets.pop(adreca, None) or deque()
            while fets and fets[0] <= ara - self.finestra:
                fets.popleft()
            self.fets[adreca] = fets
            if len(self.fets) > self.adreces:
                self.fa_lloc(ara, adreca)
            if len(fets) < self.maxim:
                fets.append(ara)
                return 0
            return max(1, math.ceil(fets[0] + self.finestra - ara))

    def fa_lloc(self, ara, adreca):
        """Oblida adreces fins que la taula hi cap: primer les que ja han sortit de la finestra, després les que fa
        més que no es veuen. La que s’està mirant no s’oblida."""
        vençudes = [
            altra
            for altra, fets in self.fets.items()
            if altra != adreca and (not fets or fets[-1] <= ara - self.finestra)
        ]
        for altra in vençudes:
            del self.fets[altra]
        while len(self.fets) > self.adreces:
            del self.fets[next(iter(self.fets))]


class Metriques:
    """Els comptadors del servei. Són a la memòria del procés: tornen a zero cada cop que s’engega.

    Compten respostes, no persones: cap etiqueta porta res que hagi escrit qui fa la petició.
    """

    def __init__(self):
        self.pany = threading.Lock()
        self.inici = time.monotonic()
        self.peticions: dict[tuple[str, int], int] = {}
        self.errors: dict[str, int] = {}
        self.escriptures: dict[str, int] = {}
        self.fallides = self.limitades = 0
        self.galledes = [0] * (len(GALLEDES) + 1)
        self.suma = 0.0

    def anota(self, metode, estat, segons, codi=None, escriptura=None, fallida=False):
        """Compta una resposta: el mètode, l’estat, quant ha trigat i, si n’hi ha, l’error o l’escriptura."""
        clau = (metode if metode in METODES else 'altres', estat)
        galleda = sum(segons > limit for limit in GALLEDES)
        with self.pany:
            self.peticions[clau] = self.peticions.get(clau, 0) + 1
            self.galledes[galleda] += 1
            self.suma += segons
            if codi:
                self.errors[codi] = self.errors.get(codi, 0) + 1
            if escriptura:
                self.escriptures[escriptura] = self.escriptures.get(escriptura, 0) + 1
            self.fallides += bool(fallida)
            self.limitades += codi == 'LIM-429'

    def text(self, registre, magatzem, auditoria=None):
        """El que es publica a `METRIQUES`."""
        with self.pany:
            peticions, errors, escriptures = dict(self.peticions), dict(self.errors), dict(self.escriptures)
            galledes, suma, fallides, limitades = list(self.galledes), self.suma, self.fallides, self.limitades
        linies = []

        def metrica(nom, tipus, ajuda, mostres):
            linies.append(f'# HELP {nom} {ajuda}')
            linies.append(f'# TYPE {nom} {tipus}')
            linies.extend(mostres)

        # Només lletres, xifres i uns quants signes: el nom de la versió i el de l’entorn els tria qui desplega.
        versio, entorn = (re.sub(r'[^A-Za-z0-9.+_-]', '_', text) for text in (registre.versio, registre.entorn))
        metrica(
            'cedial_info',
            'gauge',
            'Versió i entorn del servei.',
            [f'cedial_info{{versio="{versio}",entorn="{entorn}"}} 1'],
        )
        metrica(
            'cedial_engegat_segons',
            'gauge',
            'Segons que fa que el procés està engegat.',
            ['cedial_engegat_segons %.3f' % (time.monotonic() - self.inici)],
        )
        metrica(
            'cedial_peticions_total',
            'counter',
            'Respostes enviades, per mètode i estat.',
            [
                f'cedial_peticions_total{{metode="{metode}",estat="{estat}"}} {quantes}'
                for (metode, estat), quantes in sorted(peticions.items())
            ],
        )
        acumulat, durades = 0, []
        for limit, quantes in zip([*GALLEDES, '+Inf'], galledes):
            acumulat += quantes
            durades.append(f'cedial_durada_segons_bucket{{le="{limit}"}} {acumulat}')
        durades += ['cedial_durada_segons_sum %.6f' % suma, f'cedial_durada_segons_count {acumulat}']
        metrica('cedial_durada_segons', 'histogram', 'Temps que triga cada resposta, en segons.', durades)
        metrica(
            'cedial_errors_total',
            'counter',
            'Respostes d’error, pel codi del catàleg.',
            [f'cedial_errors_total{{codi="{codi}"}} {quantes}' for codi, quantes in sorted(errors.items())],
        )
        metrica(
            'cedial_escriptures_total',
            'counter',
            'Canvis fets a les carpetes de l’expedient: desa, treu o buida.',
            [
                f'cedial_escriptures_total{{operacio="{operacio}"}} {quantes}'
                for operacio, quantes in sorted(escriptures.items())
            ],
        )
        metrica(
            'cedial_autenticacions_fallides_total',
            'counter',
            'Peticions amb un usuari o una contrasenya que no són els esperats.',
            [f'cedial_autenticacions_fallides_total {fallides}'],
        )
        metrica(
            'cedial_peticions_limitades_total',
            'counter',
            'Peticions refusades perquè una adreça n’ha fet massa de seguides (429).',
            [f'cedial_peticions_limitades_total {limitades}'],
        )
        metrica(
            'cedial_errors_registre_total',
            'counter',
            'Línies del registre i registres d’auditoria que no s’han pogut escriure.',
            [
                f'cedial_errors_registre_total{{desti="auditoria"}} {auditoria.fallades if auditoria else 0}',
                f'cedial_errors_registre_total{{desti="log"}} {registre.fallades}',
            ],
        )
        if auditoria is not None:
            metrica(
                'cedial_auditoria_registres',
                'gauge',
                'Número del darrer registre d’auditoria.',
                [f'cedial_auditoria_registres {auditoria.n}'],
            )
        if magatzem is not None:
            fitxers, moduls = magatzem.recompte()
            metrica(
                'cedial_fitxers_expedient',
                'gauge',
                'Fitxers que hi ha ara a les carpetes de l’expedient.',
                [f'cedial_fitxers_expedient {fitxers}'],
            )
            metrica(
                'cedial_moduls_avaluats',
                'gauge',
                'Mòduls que ara tenen resultat.',
                [f'cedial_moduls_avaluats {moduls}'],
            )
        return '\n'.join(linies) + '\n'


def registre_de(entorn, lloc, sortida, errors=None):
    """El registre que diuen les variables d’entorn: l’entorn, la versió i el nivell mínim."""
    nivell = entorn.get(NIVELL, '').strip().upper() or 'INFO'
    if nivell not in NIVELLS:
        raise ErrorServidor(f'La variable {NIVELL} ha de ser una de: {", ".join(NIVELLS)}.')
    return Registre(
        sortida,
        entorn.get(ENTORN, '').strip() or 'local',
        entorn.get(VERSIO, '').strip() or versio_del_lloc(lloc),
        nivell,
        errors,
    )


def numero_canvi(nom):
    """El número d’un canvi de la sèrie de les regles (canvi-0007.md → 7), o 0 si el nom no és el d’un canvi."""
    trobat = CANVI.fullmatch(nom)
    return int(trobat.group(1)) if trobat else 0


class Magatzem:
    """Les carpetes de l’expedient. Només hi ha els fitxers de `CARPETES` i la sèrie `SERIE`, i cada un és text UTF-8."""

    def __init__(self, carpeta):
        self.carpeta = Path(carpeta).resolve()
        self.pany = threading.Lock()
        # El que `SALUT` ha vist la darrera vegada que ha provat d’escriure-hi, i quan.
        self.pany_salut = threading.Lock()
        self.memoria_salut: float = MEMORIA_SALUT
        self.rellotge = time.monotonic
        self.s_hi_escrivia, self.provat = True, -math.inf
        try:
            for nom in (*CARPETES, SERIE):
                (self.carpeta / nom).mkdir(parents=True, exist_ok=True)
            self.prova_d_escriure()
        except OSError as exc:
            raise ErrorServidor(
                f'No es pot escriure a la carpeta de l’expedient ({self.carpeta}): {exc}. '
                f'Se’n pot indicar una altra amb la variable {CARPETA_DADES}.'
            ) from exc

    def prova_d_escriure(self):
        """Escriu i treu el fitxer de comprovació. `OSError` si no es pot: el disc ple, un permís, només lectura."""
        prova = self.carpeta / PROVA
        prova.write_bytes(b'')
        prova.unlink()

    def s_hi_pot_escriure(self):
        """Si s’hi pot escriure, provant-ho de veritat. El que s’ha vist val durant `memoria_salut` segons."""
        with self.pany_salut:
            ara = self.rellotge()
            if ara - self.provat >= self.memoria_salut:
                try:
                    self.prova_d_escriure()
                    self.s_hi_escrivia = True
                except OSError:
                    self.s_hi_escrivia = False
                self.provat = ara
            return self.s_hi_escrivia

    def disponible(self):
        """Si ara mateix s’hi pot desar: hi ha totes les carpetes i s’hi pot escriure. És el que mira `SALUT`."""
        return all((self.carpeta / nom).is_dir() for nom in (*CARPETES, SERIE)) and self.s_hi_pot_escriure()

    def fitxer(self, ruta):
        """El fitxer d’una ruta com /dades/M05/entrada.json, o None si no és de la llista tancada ni de la sèrie."""
        parts = ruta[len(API) :].split('/') if ruta.startswith(API) else []
        if len(parts) == 2 and (parts[1] in CARPETES.get(parts[0], ()) or self.es_canvi(*parts)):
            return self.carpeta / parts[0] / parts[1]
        return None

    @staticmethod
    def es_canvi(carpeta, nom):
        """Si «carpeta/nom» és un canvi de la sèrie de les regles: canvi-0001.md … canvi-9999.md."""
        return carpeta == SERIE and 1 <= numero_canvi(nom) <= MAXIM_CANVIS

    def noms_canvis(self):
        """Els noms dels canvis que hi ha a la sèrie, en ordre. Un altre fitxer no hi surt. Per a qui ja té el pany."""
        try:
            return sorted(
                fitxer.name for fitxer in (self.carpeta / SERIE).iterdir() if self.es_canvi(SERIE, fitxer.name)
            )
        except OSError:
            return []

    def canvis(self):
        """Nom → text dels canvis de la sèrie, en ordre."""
        trobats = {}
        with self.pany:
            for nom in self.noms_canvis():
                try:
                    trobats[nom] = (self.carpeta / SERIE / nom).read_bytes().decode('utf-8')
                except (OSError, UnicodeDecodeError):
                    continue
        return trobats

    def darrer_canvi(self):
        """El número del darrer canvi de la sèrie, o 0 si no n’hi ha cap. Per a qui ja té el pany."""
        return max(map(numero_canvi, self.noms_canvis()), default=0)

    def llegeix(self, fitxer):
        with self.pany:
            try:
                return fitxer.read_bytes()
            except OSError:
                return None

    @staticmethod
    def empremta_ara(fitxer):
        """El SHA-256 del que hi ha al fitxer, o None si no hi és. Per a qui ja té el pany."""
        try:
            return hashlib.sha256(fitxer.read_bytes()).hexdigest()
        except OSError:
            return None

    def empremta(self, fitxer):
        """El SHA-256 del que hi ha ara al fitxer, o None si no hi és."""
        with self.pany:
            return self.empremta_ara(fitxer)

    def empremtes(self):
        """«carpeta/fitxer» → SHA-256 dels fitxers que hi ha. Per a qui ja té el pany."""
        trobades = {}
        for carpeta, noms in CARPETES.items():
            for nom in noms:
                empremta = self.empremta_ara(self.carpeta / carpeta / nom)
                if empremta:
                    trobades[carpeta + '/' + nom] = empremta
        return trobades

    # `anota(abans, despres, mida)` deixa constància de cada canvi quan ja està preparat i abans de fer-lo, amb el
    # mateix pany: l’ordre dels registres és el dels canvis, i si no se’n pot deixar constància el canvi no es fa.

    def desa(self, fitxer, dades, anota=None):
        """Escriu el fitxer sencer o no el toca: qui el llegeix alhora no en veu mai la meitat."""
        with self.pany:
            self.escriu_ara(fitxer, dades, anota)

    def afegeix(self, fitxer, dades, anota=None):
        """Afegeix un canvi a la sèrie de les regles. `CanviNoSeguent` si no és el número següent al darrer."""
        with self.pany:
            if numero_canvi(fitxer.name) != self.darrer_canvi() + 1:
                raise CanviNoSeguent(fitxer.name)
            self.escriu_ara(fitxer, dades, anota)

    def escriu_ara(self, fitxer, dades, anota):
        """Escriu un fitxer provisional i el posa al seu lloc. Per a qui ja té el pany."""
        provisional = fitxer.with_name('.' + fitxer.name + '.nou')
        try:
            provisional.write_bytes(dades)
            if anota:
                anota(self.empremta_ara(fitxer), hashlib.sha256(dades).hexdigest(), len(dades))
            os.replace(provisional, fitxer)
        finally:
            # Si no s’ha arribat a posar al seu lloc, no en queda res.
            with suppress(OSError):
                provisional.unlink()

    def treu(self, fitxer, anota=None):
        with self.pany:
            if anota:
                anota(self.empremta_ara(fitxer), None, None)
            fitxer.unlink(missing_ok=True)

    def buida(self, anota=None):
        with self.pany:
            if anota:
                anota(auditoria.empremta_del_conjunt(self.empremtes()), None, None)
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

    def recompte(self):
        """Quants fitxers hi ha ara a les carpetes i quants mòduls tenen resultat."""
        fitxers = moduls = 0
        for carpeta, noms in CARPETES.items():
            for nom in noms:
                if (self.carpeta / carpeta / nom).is_file():
                    fitxers += 1
                    moduls += nom == 'resultat.json'
        return fitxers, moduls

    def estat(self):
        """El script que carreguen les pàgines: el contingut de les carpetes, a window.CEDIAL_DADES."""
        dades = {'format': FORMAT_CARPETES, 'limit': LIMIT, 'carpetes': self.tot()}
        # ensure_ascii: el text de les carpetes no pot tancar el script ni canviar-ne el sentit.
        return ('window.CEDIAL_DADES = ' + json.dumps(dades, ensure_ascii=True, sort_keys=True) + ';\n').encode('ascii')

    def serie(self):
        """El script que carrega la pàgina de regles: la sèrie de canvis, a window.CEDIAL_CANVIS_REGLES."""
        dades = {'format': FORMAT_SERIE, 'limit': LIMIT, 'maxim': MAXIM_CANVIS, 'canvis': self.canvis()}
        text = json.dumps(dades, ensure_ascii=True, sort_keys=True)
        return ('window.CEDIAL_CANVIS_REGLES = ' + text + ';\n').encode('ascii')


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
    if not ENTER.fullmatch(valor) or not 0 < int(valor) < 65536:
        raise ErrorServidor('La variable PORT ha de ser un número de port.')
    return int(valor)


def limits_de(entorn):
    """Els frens de cada adreça que s’han fixat en desplegar. Sense dir res torna None: valen els del disseny."""
    valor = entorn.get(ESCRIPTURES, '').strip()
    if not valor:
        return None
    if not ENTER.fullmatch(valor) or not 0 < int(valor) <= MAXIM_ESCRIPTURES:
        raise ErrorServidor(f'La variable {ESCRIPTURES} ha de ser un número enter entre 1 i {MAXIM_ESCRIPTURES}.')
    return Limit(int(valor), LIMIT_ESCRIPTURES[1]), Limit(*LIMIT_ENTRADES)


def accepta_gzip(capcalera):
    trobat = re.search(r'(?:^|,)\s*gzip\s*(?:;\s*q=([0-9.]+))?\s*(?:,|$)', capcalera or '', re.I)
    if trobat is None:
        return False
    try:
        return trobat.group(1) is None or float(trobat.group(1)) > 0
    except ValueError:
        return False


class Entrada(io.RawIOBase):
    """El que arriba per una connexió, amb un temps màxim per a la petició sencera i no per a cada lectura (RS-12).

    Amb un temps per lectura n’hi hauria prou d’enviar un octet de tant en tant per tenir un fil ocupat sense fi.
    """

    def __init__(self, connexio, temps):
        super().__init__()
        self.connexio, self.temps = connexio, temps
        self.limit = time.monotonic() + temps

    def readable(self):
        return True

    def comenca(self):
        """Comença una petició: el temps per rebre-la torna a comptar."""
        self.limit = time.monotonic() + self.temps

    def readinto(self, lloc):
        queda = self.limit - time.monotonic()
        if queda <= 0:
            raise socket.timeout('timed out')
        self.connexio.settimeout(queda)
        try:
            return self.connexio.recv_into(lloc)
        finally:
            # El que s’envia després torna a tenir el temps màxim sencer.
            self.connexio.settimeout(self.temps)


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

    def setup(self):
        super().setup()
        # El temps màxim és del servidor. Enviant, val per a cada tros; rebent, per a la petició sencera (RS-12).
        self.connection.settimeout(self.server.temps_connexio)
        self.rfile.close()
        self.entrada = Entrada(self.connection, self.server.temps_connexio)
        self.rfile = io.BufferedReader(self.entrada)

    def handle_one_request(self):
        """Atén una petició i, quan ja s’ha respost, en deixa una línia al registre."""
        self.inici = time.perf_counter()
        self.estat = self.codi_error = self.motiu = self.detall = self.usuari = self.escriptura = None
        self.ruta, self.operacio, self.octets, self.fallida = '', 'peticio', 0, False
        # Els registres d’auditoria d’aquesta petició: se’n deixa una còpia al registre en acabar de respondre.
        self.constancies = []
        # Fins que no s’han llegit les capçaleres, la petició té identificadors nous.
        self.traca = self.correlacio = secrets.token_hex(16)
        self.entrada.comenca()
        try:
            super().handle_one_request()
        except ConnectionError:
            # Qui feia la petició ha tancat la connexió abans de rebre la resposta sencera.
            self.close_connection = True
        except Exception as exc:
            # Una fallada que no s’esperava no pot deixar la petició sense resposta ni sense línia al registre.
            self.close_connection = True
            self.falla(exc)
        if self.estat is not None:
            self.anota()

    def parse_request(self):
        try:
            correcte = super().parse_request()
        except TEMPS_ESGOTAT:
            # La primera línia ha arribat, però les capçaleres no: ja se sap quin HTTP es parla i es pot respondre.
            self.send_error(408)
            return False
        if correcte and not self.llegible():
            # La petició s’ha entès com a HTTP, però diu una mida o una adreça que no es poden llegir.
            self.send_error(400)
            return False
        if correcte:
            traca = TRACA.fullmatch(self.headers.get('traceparent', '').strip())
            if traca:
                self.traca = self.correlacio = traca.group(1)
            rebuda = self.headers.get(CORRELACIO, '').strip()
            if IDENTIFICADOR.fullmatch(rebuda):
                self.correlacio = rebuda
        return correcte

    def llegible(self):
        """Si la mida i l’adreça que diu la petició es poden llegir. Si es pot, en deixa la ruta a `self.ruta`."""
        mida = self.headers.get('Content-Length')
        if mida is not None and not MIDA.fullmatch(mida):
            return False
        try:
            self.ruta = unquote(urlsplit(self.path).path)
        except ValueError:
            return False
        return True

    def send_response(self, code, message=None):
        self.estat = code
        super().send_response(code, message)

    def end_headers(self):
        for nom, valor in CAPCALERES.items():
            self.send_header(nom, valor)
        self.send_header(CORRELACIO, self.correlacio)
        super().end_headers()

    def log_request(self, code='-', size='-'):
        """La línia de cada petició s’escriu en acabar de respondre (`anota`), amb la durada."""

    def log_message(self, format, *args):
        # El que la capa HTTP diu pel seu compte: una petició que no acaba d’arribar.
        self.server.registre.escriu('WARN', format % args, 'peticio', self.correlacio, self.traca)

    def send_error(self, code, message=None, explain=None):
        """Els errors de la capa HTTP, abans d’arribar a cap ruta: un mètode que no s’admet o una petició il·legible."""
        tanca = [('Connection', 'close')]
        if self.request_version == 'HTTP/0.9':
            # Encara no se sap quin HTTP parla qui fa la petició, i a HTTP/0.9 una resposta no té estat ni capçaleres.
            self.request_version = 'HTTP/1.0'
        if code == 501:
            return self.error('MET-501', 'Aquest servidor no admet aquest mètode.', self.command != 'HEAD', tanca)
        if code == 408:
            self.close_connection = True
            return self.error('PET-408', 'La petició ha trigat massa a arribar.', self.command != 'HEAD', tanca)
        codi = 'PET-%d' % code
        self.error(codi if codi in ERRORS else 'PET-400', 'El servidor no ha pogut llegir la petició.', True, tanca)

    def anota(self):
        """Compta aquesta petició i en deixa la línia: què s’ha demanat, què s’ha respost i quant ha trigat."""
        segons = time.perf_counter() - self.inici
        self.server.metriques.anota(self.command, self.estat, segons, self.codi_error, self.escriptura, self.fallida)
        if self.codi_error:
            nivell = ERRORS[self.codi_error][1]
        else:
            # El que la plataforma i el monitoratge demanen cada pocs segons només s’escriu amb el nivell DEBUG.
            nivell = 'DEBUG' if self.operacio in ('salut', 'metriques') else 'INFO'
        for constancia in self.constancies:
            self.server.registre.escriu(
                'INFO',
                'Auditoria: {accio} {recurs} ({resultat}).'.format(**constancia),
                'auditoria',
                self.correlacio,
                self.traca,
                audit=True,
                user_id=self.usuari,
                status=constancia['estat'],
                **{camp: constancia[camp] for camp in COPIA_AUDITORIA},
            )
        ruta = self.ruta[:200] or None
        # El mètode ve de fora i pot ser tan llarg com una línia sencera: al registre n’hi va el començament.
        metode = retalla(self.command, MAXIM_METODE) if self.command else None
        resum = ' '.join(part for part in [metode, ruta, str(self.estat)] if part)
        self.server.registre.escriu(
            nivell,
            resum + (': ' + self.motiu if self.motiu else ''),
            self.operacio,
            self.correlacio,
            self.traca,
            user_id=self.usuari,
            method=metode,
            path=ruta,
            status=self.estat,
            duration_ms=round(segons * 1000, 1),
            bytes=self.octets,
            error_code=self.codi_error,
            detail=self.detall,
        )

    def envia(self, estat, tipus, cos, amb_cos, capcaleres=()):
        self.send_response(estat)
        if tipus:
            self.send_header('Content-Type', tipus)
        for nom, valor in capcaleres:
            self.send_header(nom, valor)
        self.send_header('Content-Length', str(len(cos)))
        self.end_headers()
        if amb_cos and cos:
            dades = memoryview(cos)
            for inici in range(0, len(dades), TROS):
                self.wfile.write(dades[inici : inici + TROS])
            self.octets = len(cos)

    def text(self, estat, missatge, amb_cos, capcaleres=()):
        self.envia(estat, 'text/plain' + UTF8, (missatge + '\n').encode('utf-8'), amb_cos, capcaleres)

    def error(self, codi, missatge, amb_cos, capcaleres=(), detall=None):
        """Respon amb un error del catàleg. `detall` només va al registre: a qui ha fet la petició no se li diu."""
        self.codi_error, self.motiu, self.detall = codi, missatge, detall
        self.text(ERRORS[codi][0], missatge, amb_cos, [(CODI_ERROR, codi), *capcaleres])

    def falla(self, exc):
        """Una fallada que no s’esperava: es respon sense dir què ha estat, si encara es pot, i s’anota."""
        if self.estat is None:
            try:
                self.error(
                    'INT-500', 'El servidor ha tingut un error intern.', self.command != 'HEAD', detall=detall_de(exc)
                )
            except OSError:
                # Tampoc no es pot respondre: la connexió ja no hi és.
                self.estat = self.estat or ERRORS['INT-500'][0]
        else:
            # La resposta ja havia començat i no es pot canviar: només en queda la línia del registre.
            self.codi_error, self.motiu, self.detall = 'INT-500', 'La resposta s’ha interromput.', detall_de(exc)

    def audita(self, accio, recurs, estat, abans=None, despres=None, mida=None):
        """Deixa constància d’una acció sensible. Si no pot, ho diu per la sortida d’errors i `ErrorAuditoria`."""
        if self.server.auditoria is None:
            return
        try:
            self.constancies.append(
                self.server.auditoria.anota(
                    accio, recurs, estat, self.usuari, self.client_address[0], self.correlacio, abans, despres, mida
                )
            )
        except auditoria.ErrorAuditoria as exc:
            self.server.registre.avisa(
                f'No s’ha pogut deixar constància a l’auditoria: {accio}.',
                'auditoria',
                self.correlacio,
                self.traca,
                error_code='AUD-500',
                detail=detall_de(exc.__cause__ or exc),
            )
            raise

    def limita(self, falta, amb_cos):
        """Refusa una petició d’una adreça que n’ha fet massa de seguides, i diu quants segons ha d’esperar."""
        self.error(
            'LIM-429',
            'Massa peticions seguides. Torna-ho a provar d’aquí a una estona.',
            amb_cos,
            [('Retry-After', str(falta))],
        )

    def demana_credencial(self, amb_cos):
        if self.fallida:
            falta = self.server.entrades.passa(self.client_address[0])
            if falta:
                # Massa intents: aquest ja no es mira ni s’anota. Qui té la credencial bona entra igualment.
                return self.limita(falta, amb_cos)
            # Un intent queda dit a l’auditoria. Si no s’hi pot dir, la resposta és la mateixa.
            with suppress(auditoria.ErrorAuditoria):
                self.audita('autenticacio_fallida', self.ruta[:200], ERRORS['AUT-401'][0])
        self.error(
            'AUT-401',
            'Cal l’usuari i la contrasenya que t’han donat amb l’adreça.',
            amb_cos,
            [('WWW-Authenticate', 'Basic realm="Avaluador CEDIAL", charset="UTF-8"')],
            'S’ha enviat una credencial que no és l’esperada.' if self.fallida else None,
        )

    def autoritzada(self):
        esperada = self.server.credencial
        if esperada is None:
            return True
        rebuda = self.headers.get('Authorization', '')
        esquema, _, valor = rebuda.partition(' ')
        if esquema.lower() == 'basic' and hmac.compare_digest(valor.strip().encode('utf-8'), esperada):
            self.usuari = self.server.usuari
            return True
        # Demanar sense credencial és el que fa un navegador abans de preguntar-la; enviar-ne una altra és un intent.
        self.fallida = bool(rebuda.strip())
        return False

    def publica_metriques(self, amb_cos):
        if not self.autoritzada():
            return self.demana_credencial(amb_cos)
        text = self.server.metriques.text(self.server.registre, self.server.magatzem, self.server.auditoria)
        self.envia(200, TIPUS_METRIQUES, text.encode('utf-8'), amb_cos)

    def salut(self, amb_cos):
        """Respon «ok» si el procés atén peticions i, quan desa l’expedient, si ara mateix el pot desar."""
        magatzem = self.server.magatzem
        if magatzem is not None and not magatzem.disponible():
            return self.error('SAL-503', 'El servidor no pot desar l’expedient.', amb_cos)
        self.text(200, 'ok', amb_cos)

    def respon(self, amb_cos):
        ruta = self.ruta
        if ruta in NOMES_LECTURA:
            self.operacio = NOMES_LECTURA[ruta][0]
            return self.salut(amb_cos) if ruta == SALUT else self.publica_metriques(amb_cos)
        amb_carpetes = self.server.magatzem is not None and ruta.startswith(API)
        if amb_carpetes:
            self.operacio = {ESTAT: 'carpetes.estat', SERIE_REGLES: 'regles.serie'}.get(ruta, 'carpetes.llegeix')
        else:
            self.operacio = 'lloc.llegeix'
        if not self.autoritzada():
            return self.demana_credencial(amb_cos)
        if amb_carpetes:
            return self.carpetes(ruta, amb_cos)
        lloc = self.server.lloc
        if ruta.endswith('/'):
            ruta += 'index.html'
        recurs = lloc.get(ruta)
        if recurs is None:
            if ruta + '/index.html' in lloc:
                # Una carpeta sense la barra final: les pàgines enllacen els seus fitxers amb rutes relatives.
                return self.envia(301, '', b'', amb_cos, [('Location', quote(ruta) + '/')])
            return self.error('LLOC-404', 'Aquesta pàgina no existeix.', amb_cos)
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
        """El que hi ha a les carpetes de l’expedient: tot alhora (`ESTAT`), la sèrie de les regles o un fitxer."""
        magatzem = self.server.magatzem
        if ruta == ESTAT:
            cos, tipus = magatzem.estat(), TIPUS['.js']
        elif ruta == SERIE_REGLES:
            cos, tipus = magatzem.serie(), TIPUS['.js']
        else:
            fitxer = magatzem.fitxer(ruta)
            cos = magatzem.llegeix(fitxer) if fitxer else None
            if cos is None:
                return self.error('DAD-404', 'Aquest fitxer no és a les carpetes de l’expedient.', amb_cos)
            tipus = TIPUS[fitxer.suffix]
        capcaleres = [('Vary', 'Accept-Encoding')]
        if accepta_gzip(self.headers.get('Accept-Encoding')) and len(cos) > 1024:
            cos = gzip.compress(cos, 6, mtime=0)
            capcaleres.append(('Content-Encoding', 'gzip'))
        self.envia(200, tipus, cos, amb_cos, capcaleres)

    @staticmethod
    def rebuig(mida, dades):
        """Per què no es pot desar el que ha arribat: el codi de l’error i el que se’n diu. None si es pot desar."""
        if not mida.isdigit():
            return 'DAD-411', 'Cal dir la mida del fitxer.'
        if int(mida) > LIMIT:
            return 'DAD-413', f'El fitxer és massa gran: el límit és de {LIMIT // 1024} kB.'
        if len(dades) != int(mida):
            return 'DAD-400-INCOMPLET', 'El fitxer no ha arribat sencer.'
        try:
            dades.decode('utf-8')
        except UnicodeDecodeError:
            return 'DAD-400-UTF8', 'A les carpetes de l’expedient només s’hi desa text UTF-8.'
        return None

    def refusa(self, accio, recurs, codi, missatge, capcaleres=()):
        """Una escriptura que no es fa queda dita a l’auditoria; si no s’hi pot dir, la resposta és la del refús."""
        with suppress(auditoria.ErrorAuditoria):
            self.audita(accio, recurs, ERRORS[codi][0])
        return self.error(codi, missatge, True, capcaleres)

    def canvia(self, desa):
        """Desa un fitxer a la seva carpeta (PUT) o el treu (DELETE). `DELETE /dades/` les buida totes.

        Cada acció queda dita a l’auditoria abans de fer-se: si no s’hi pot dir, no es fa.
        """
        self.close_connection = True
        ruta, magatzem = self.ruta, self.server.magatzem
        # El cos es llegeix abans de respondre, també el d’una petició que es rebutja: si no, qui l’envia veu que
        # la connexió es talla i no la resposta que en diu el motiu. Un cos més gran que el límit no es llegeix.
        mida = self.headers.get('Content-Length', '')
        try:
            dades = self.rfile.read(int(mida)) if mida.isdigit() and int(mida) <= LIMIT else b''
        except TEMPS_ESGOTAT:
            return self.send_error(408)
        if ruta in NOMES_LECTURA:
            self.operacio, codi = NOMES_LECTURA[ruta]
            return self.error(codi, 'Aquesta ruta només es pot llegir.', True, [('Allow', 'GET, HEAD')])
        self.operacio = 'carpetes.desa' if desa else 'carpetes.buida' if ruta == API else 'carpetes.treu'
        if not self.autoritzada():
            return self.demana_credencial(True)
        falta = self.server.escriptures.passa(self.client_address[0])
        if falta:
            return self.limita(falta, True)
        fitxer = magatzem.fitxer(ruta) if magatzem is not None else None
        if fitxer is None and not (magatzem is not None and ruta == API and not desa):
            return self.error(
                'DAD-404', 'Aquí no s’hi pot desar res: no és cap fitxer de les carpetes de l’expedient.', True
            )
        accio = 'desa' if desa else 'buida' if fitxer is None else 'treu'
        recurs = '*' if fitxer is None else fitxer.parent.name + '/' + fitxer.name
        de_la_serie = fitxer is not None and fitxer.parent.name == SERIE
        if de_la_serie and not desa:
            missatge = 'Els canvis de la correcció de les regles no es poden treure.'
            return self.refusa(accio, recurs, 'DAD-405', missatge, [('Allow', 'GET, HEAD, PUT')])
        rebuig = self.rebuig(mida, dades) if desa else None
        if rebuig:
            # Un fitxer que es rebutja també queda dit. Si no s’hi pot dir, la resposta és la del rebuig.
            with suppress(auditoria.ErrorAuditoria):
                self.audita(accio, recurs, ERRORS[rebuig[0]][0], magatzem.empremta(fitxer))
            return self.error(rebuig[0], rebuig[1], True)

        def anota(abans, despres, escrits):
            self.audita(accio, recurs, 200, abans, despres, escrits)

        try:
            if de_la_serie:
                magatzem.afegeix(fitxer, dades, anota)
            elif desa:
                magatzem.desa(fitxer, dades, anota)
            elif fitxer is None:
                magatzem.buida(anota)
            else:
                magatzem.treu(fitxer, anota)
        except CanviNoSeguent:
            missatge = (
                'Aquest canvi ja hi és o no és el següent: torna a carregar la sèrie i desa’l amb el número següent.'
            )
            return self.refusa(accio, recurs, 'DAD-409', missatge)
        except auditoria.ErrorAuditoria:
            return self.error('AUD-500', 'No s’ha pogut registrar l’acció i no s’ha fet.', True)
        except OSError as exc:
            # L’acció ja s’havia anotat i no s’ha pogut fer: un segon registre ho diu.
            with suppress(auditoria.ErrorAuditoria):
                self.audita(accio, recurs, ERRORS['DAD-500'][0], magatzem.empremta(fitxer) if fitxer else None)
            # El motiu (el disc ple, un permís) és del servidor: va al registre i no a la resposta.
            return self.error(
                'DAD-500',
                'El servidor no ha pogut escriure a les carpetes de l’expedient.',
                True,
                detall=detall_de(exc),
            )
        self.escriptura = accio
        self.text(200, 'desat' if desa else 'tret', True)


class Servidor(ThreadingHTTPServer):
    daemon_threads = True
    # Les connexions que arriben de cop esperen torn al sistema. Amb les 5 que hi ha per defecte, vint persones
    # alhora ja n’esperaven alguna un segon, i amb cent se’n rebutjaven (mesures de T-007; RNF-003).
    request_queue_size = 128

    def __init__(self, adreca, lloc, credencial=None, magatzem=None, registre=None, auditoria=None, limits=None):
        super().__init__(adreca, Peticio)
        self.lloc = lloc
        self.credencial = credencial
        # Qui entra amb la contrasenya surt al registre amb aquest nom; la contrasenya, mai.
        self.usuari = base64.b64decode(credencial).decode('utf-8').partition(':')[0] if credencial else None
        # Sense magatzem només se serveix el lloc: les pàgines desen l’expedient a la pestanya.
        self.magatzem = magatzem
        # Sense registre no s’escriu res.
        self.registre = registre or Registre()
        self.metriques = Metriques()
        # Sense auditoria no queda constància de les accions: només per a proves i per a servir el lloc sense carpetes.
        self.auditoria = auditoria
        # El fre de cada adreça: escriptures i intents d’entrada fallits. Sense dir res, els del disseny.
        escriptures, entrades = limits or (Limit(*LIMIT_ESCRIPTURES), Limit(*LIMIT_ENTRADES))
        self.escriptures: Limit = escriptures
        self.entrades: Limit = entrades
        self.temps_connexio: float = TEMPS_CONNEXIO

    def handle_error(self, request, client_address):
        """Una connexió que es trenca fora de cap petició: una línia del registre, i no una traça. No s’hi diu de qui."""
        exc = sys.exc_info()[1]
        detall = detall_de(exc) if exc is not None else None
        self.registre.escriu('WARN', 'Una connexió s’ha tancat amb un error.', 'peticio', detail=detall)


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
        limits = limits_de(os.environ)
        lloc, clau = carrega(args.lloc), credencial(os.environ)
        registre = registre_de(os.environ, lloc, sys.stdout, sys.stderr)
        magatzem = Magatzem(carpeta_dades(os.environ, args.dades))
        # Continua la cadena de registres que hi hagi: si no la pot continuar, el servei no s’engega.
        constancia = auditoria.Auditoria(magatzem.carpeta)
        servidor = Servidor((args.adreca, port), lloc, clau, magatzem, registre, constancia, limits)
    except (ErrorServidor, auditoria.ErrorAuditoria, OSError, OverflowError) as exc:
        # Encara no hi ha servei: la línia va a la sortida d’errors, amb el que se sap de l’entorn.
        entorn = os.environ.get(ENTORN, '').strip() or 'local'
        versio = os.environ.get(VERSIO, '').strip() or 'desconeguda'
        Registre(sys.stderr, entorn, versio).escriu(
            'ERROR', 'No s’ha engegat el servidor: ' + str(exc), 'servei.engega', error_code=NO_ENGEGA
        )
        return 2
    # Un contenidor s’atura amb SIGTERM: sense això, el procés principal no hi respon i triga a aturar-se.
    signal.signal(signal.SIGTERM, atura)
    adreca = f'http://{args.adreca}:{servidor.server_address[1]}/'
    acces = 'amb contrasenya' if servidor.credencial else 'obert'
    registre.escriu(
        'INFO',
        f'Servei engegat a {adreca}: {len(servidor.lloc)} fitxers, {acces}.',
        'servei.engega',
        address=adreca,
        files=len(servidor.lloc),
        access=acces,
        data_folder=str(magatzem.carpeta),
        audit_records=constancia.n,
    )
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        servidor.server_close()
        registre.escriu('INFO', 'Servei aturat.', 'servei.atura')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
