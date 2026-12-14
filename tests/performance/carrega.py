"""Mesura el rendiment de l’Avaluador CEDIAL: càrrega, estrès, concurrència i temps del motor (T-007).

Ús, des de l’arrel del projecte i sense instal·lar res:

    python tests/performance/carrega.py                        # tots els escenaris, tret de l’estrès
    python tests/performance/carrega.py --estres               # també l’estrès, que és llarg
    python tests/performance/carrega.py --escenari motor       # només un; es pot repetir
    python tests/performance/carrega.py --adreca https://…     # la càrrega contra un servei que ja funciona

No és cap fitxer de proves: la bateria (`python -m unittest discover -s tests`) no l’executa, perquè el
desplegament no pot dependre de temps. Els llindars són els del resum del projecte (RNF-001, RNF-003, RNF-010 i
KPI-04) i no es poden canviar des de la línia d’ordres.

Què mesura (docs/specs/incrementos/I01/diseno_tecnico.md §5.7):

    carrega       20 clients alhora. Cadascun demana sense pausa la portada i l’estat de l’expedient i, de cada cinc
                  peticions, en fa una d’escriptura. Llindar: p95 ≤ 500 ms i cap error (RNF-001, RNF-003).
    estres        El mateix amb 100 clients. El resum no hi posa llindar: se’n diu el p95 i els errors, i es
                  comprova que `/salut` respon en acabar. Només amb `--estres`.
    concurrencia  20 clients desen el mateix fitxer amb continguts diferents mentre uns altres el llegeixen i uns
                  altres hi volen desar text que no és UTF-8. Cada lectura ha de ser un dels continguts, sencer; al
                  final el fitxer n’ha de ser un, i el que es rebutja no s’ha de desar (RNF-010).
    limit         Amb el límit d’escriptures que el servidor té per defecte: les que en passen reben un 429, llegir
                  no es limita i, passada la finestra, es torna a poder desar.
    motor         Cada mòdul de l’expedient sintètic per la línia d’ordres. Llindar: ≤ 5 s per mòdul (RNF-001).
    expedient     Les 19 entrades amb l’intèrpret del navegador (Pyodide) sota node, amb el motor ja carregat i fent
                  el que fa «Avalua tots els mòduls que tenen entrada». Llindar: ≤ 120 s (KPI-04). És una
                  aproximació: no és un navegador, i el que la pàgina desa a les carpetes es compta però no
                  s’envia a cap servidor.

Contra què. Si no es diu cap adreça, engega un servidor de prova (`portal/serveix.py`) en un altre procés, a
127.0.0.1 i en un port lliure, amb el lloc construït, una carpeta temporal, contrasenya, registre i auditoria, com
el desplegament, i amb el límit d’escriptures desactivat: es mesura la capacitat, no el límit. En acabar l’atura i
esborra la carpeta, passi el que passi; si algú mata aquest procés, el servidor s’atura sol, però la carpeta
temporal es queda. Amb `--adreca` mesura un servei que ja funciona i només hi llegeix: desar-hi canviaria
l’expedient de qui l’està validant, i el seu límit d’escriptures ho refusaria. La credencial, si en té, es diu amb
les variables d’entorn `CEDIAL_USUARI` i `CEDIAL_CONTRASENYA`, mai a la línia d’ordres.

Com es mesura. Cada client és un fil d’aquest procés, i cada petició obre una connexió nova, que és el que el
servidor dona a un navegador. El temps d’una petició va d’abans de connectar fins al darrer octet de la resposta;
se’n diu a part el que s’ha esperat la connexió, que el servidor no veu ni compta a les seves mètriques. Un error
és qualsevol resposta que no sigui l’esperada, i qualsevol petició sense resposta en 30 segons.

Què en surt. Una taula, i un informe JSON a `_qualitat/rendiment.json` amb la màquina, la versió de Python i la
data: els temps depenen de la màquina. Acaba amb 0 si tot el que s’ha mesurat compleix, amb 1 si algun llindar o
alguna comprovació no es compleix i amb 2 si alguna cosa no s’ha pogut mesurar (arguments o entorn).

`--escriptura-a-trossos` és la prova de la prova: engega el servidor de prova amb una escriptura mal feta a
propòsit, per demostrar que l’escenari de concurrència veu un fitxer a mitges. Ha d’acabar amb 1.
"""

import argparse
import gzip
import hashlib
import http.client
import json
import math
import os
import platform
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import zlib
from collections import Counter
from contextlib import suppress
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, NamedTuple, Optional
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from portal import auditoria, construeix, obte_pyodide, serveix  # noqa: E402

INFORME = ROOT / '_qualitat' / 'rendiment.json'
FORMAT = 'cedial-rendiment-1.0'

# --- Llindars del resum (docs/RESUMEN_PROYECTO.md). No són opcions: qui els vol canviar, canvia el resum. ----------
CLIENTS = 20  # RNF-001 i RNF-003: «20 clients concurrents»
CLIENTS_ESTRES = 100  # disseny §5.7; el resum no en diu res
P95_MAXIM = 0.5  # RNF-001: p95 ≤ 500 ms
MODUL_MAXIM = 5.0  # RNF-001: cada mòdul de l’expedient sintètic ≤ 5 s per la línia d’ordres
EXPEDIENT_MAXIM = 120.0  # RNF-001 i KPI-04: expedient complet ≤ 120 s amb el motor ja carregat

# --- Com es mesura -------------------------------------------------------------------------------------------------
# Segons que s’espera una resposta, i segons que es deixa a una ordre (el motor, node) abans de tallar-la.
TEMPS_PETICIO, TEMPS_ORDRE = 30, 600
# Segons que duren la càrrega i l’estrès, si no es diu res.
DURADA, DURADA_ESTRES = 15.0, 120.0
# Concurrència: qui desa, qui llegeix, qui hi vol desar el que no es pot, quants cops cadascú i mida de cada contingut.
ESCRIPTORS, LECTORS, INVALIDS, VOLTES, MIDA_CONTINGUT = 20, 10, 5, 50, 256 * 1024
FITXER = serveix.API + 'M05/entrada.json'
# Vegades que s’executa cada mòdul per la línia d’ordres: en compta la pitjor.
REPETICIONS = 3
# El «límit desactivat» del servidor de prova: més escriptures per minut de les que es poden fer.
SENSE_LIMIT = 10**9
COMPLEIX, NO_COMPLEIX, INFORMATIU, NO_MESURAT = 'COMPLEIX', 'NO COMPLEIX', 'INFORMATIU', 'NO MESURAT'
DE_PROVA = (
    'servidor de prova a 127.0.0.1, en un altre procés d’aquesta mateixa màquina: sense xarxa, sense intermediari i '
    'sense TLS. No és l’entorn de validació desplegat.'
)

# Avalua l’expedient sintètic com la pàgina del motor: els seus dos scripts, el motor del lloc construït sense el fil
# i la sessió de les carpetes, amb un servidor que ho accepta tot a l’instant i compta què s’hi desa. Compta a part
# el que triga a carregar-se el motor i el que triguen les 19 entrades.
NODE = r"""
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { pathToFileURL } from 'node:url';
const [lloc, sortida, format] = process.argv.slice(1);
const motor = path.join(lloc, 'motor');
const out = { moduls: {}, escriptures: 0 };
try {
  const inici = performance.now();
  const { loadPyodide } = await import(pathToFileURL(path.join(motor, 'pyodide', 'pyodide.mjs')).href);
  const { munta, avalua } = await import(pathToFileURL(path.join(motor, 'executor.mjs')).href);
  const manifest = JSON.parse(fs.readFileSync(path.join(motor, 'paquet.json'), 'utf8'));
  const pyodide = await loadPyodide({
    indexURL: path.join(motor, 'pyodide') + path.sep, stdout: () => {}, stderr: () => {},
  });
  const delPaquet = async ruta => new Uint8Array(await fs.promises.readFile(path.join(motor, 'paquet', ruta)));
  await munta(pyodide, manifest, delPaquet);
  out.carrega_ms = performance.now() - inici;
  globalThis.window = {
    CEDIAL_DADES: { format, carpetes: {} },
    fetch: async () => { out.escriptures += 1; return { ok: true }; },
  };
  for (const rel of ['revisor/antecedents.js', 'motor/expedient.js']) {
    vm.runInThisContext(fs.readFileSync(path.join(lloc, rel), 'utf8'), { filename: rel });
  }
  const E = window.CEDIAL_EXPEDIENT, sessio = E.sessio();
  out.lloc = sessio.lloc;
  const fil = { avalua: async (modul, entrada) => avalua(pyodide, modul, new Uint8Array(entrada)) };
  const delLloc = nom => Object.fromEntries(
    E.MODULS.map(modul => [modul, fs.readFileSync(path.join(lloc, 'demo', modul, nom), 'utf8')]));
  const entrades = delLloc('entrada.json'), publicats = delLloc('resultat.json');
  const comenca = performance.now();
  for (const modul of E.MODULS) {
    const abans = performance.now();
    const preparada = E.incorpora(modul, entrades[modul], sessio.estat()).text;
    const avaluacio = await E.avalua(fil, modul, E.bytes(preparada));
    if (avaluacio.acceptat) sessio.anota(modul, avaluacio.pas);
    const igual = avaluacio.acceptat && avaluacio.pas.resultat === publicats[modul];
    out.moduls[modul] = { ms: performance.now() - abans, acceptat: avaluacio.acceptat, igual };
  }
  await sessio.desat();
  out.expedient_ms = performance.now() - comenca;
} catch (error) {
  out.error = String(error && error.message || error);
}
fs.writeFileSync(sortida, JSON.stringify(out));
"""


class ErrorMesura(Exception):
    """No s’ha pogut mesurar: falta alguna cosa a l’entorn, o els arguments no valen."""


class Operacio(NamedTuple):
    """Una petició i l’estat que n’ha de tornar."""

    nom: str
    metode: str
    ruta: str
    cos: Optional[bytes] = None
    esperat: int = 200


class Mostra(NamedTuple):
    """El que ha passat amb una petició. `estat` és 0 si no hi ha hagut resposta; `falla`, buit si és l’esperada.

    `segons` és tot el temps, i `connectant`, la part que se n’ha anat esperant que el servidor accepti la connexió.
    """

    operacio: str
    segons: float
    connectant: float
    estat: int
    falla: str


class Veredicte(NamedTuple):
    """Un llindar del resum, o una comprovació de la tasca, i el que s’ha mesurat."""

    escenari: str
    requisit: str
    llindar: str
    mesurat: str
    resultat: str


# El que torna cada escenari: les mesures, per a l’informe, i els veredictes.
Mesura = tuple[dict[str, Any], list[Veredicte]]


# --- Peticions -----------------------------------------------------------------------------------------------------
class Desti:
    """On es fan les peticions: el servidor de prova o un servei que ja funciona.

    Cada petició obre una connexió nova: el servidor la tanca després de cada resposta, també a un navegador.
    """

    def __init__(self, adreca: str, clau: Optional[bytes] = None) -> None:
        parts = urlsplit(adreca)
        self.nom = f'{parts.scheme}://{parts.netloc}'
        self.segur = parts.scheme == 'https'
        self.amfitrio, self.port = parts.hostname or '', parts.port
        # El que envia un navegador: accepta gzip i, si el lloc en demana, la credencial compartida.
        self.capcaleres = {'Accept-Encoding': 'gzip', 'User-Agent': 'cedial-rendiment'}
        if clau:
            self.capcaleres['Authorization'] = 'Basic ' + clau.decode('ascii')

    def demana(
        self, metode: str, ruta: str, cos: Optional[bytes] = None, connectat: Optional[Callable[[], None]] = None
    ) -> tuple[int, http.client.HTTPMessage, bytes]:
        """Fa una petició i en torna l’estat, les capçaleres i el cos tal com ha viatjat.

        Si es diu `connectat`, el crida quan el servidor ha acceptat la connexió i encara no s’ha enviat res.
        """
        connexio = (http.client.HTTPSConnection if self.segur else http.client.HTTPConnection)(
            self.amfitrio, self.port, timeout=TEMPS_PETICIO
        )
        try:
            connexio.connect()
            if connectat:
                connectat()
            connexio.request(metode, ruta, body=cos, headers=self.capcaleres)
            resposta = connexio.getresponse()
            return resposta.status, resposta.headers, resposta.read()
        finally:
            connexio.close()


def contingut(capcaleres: http.client.HTTPMessage, cos: bytes) -> bytes:
    """El cos tal com és al servidor: es descomprimeix si ha viatjat comprimit."""
    return gzip.decompress(cos) if capcaleres.get('Content-Encoding') == 'gzip' else cos


def peticio(desti: Desti, operacio: Operacio) -> Mostra:
    """Fa una petició i en torna quant ha trigat, de connectar al darrer octet, i si la resposta és l’esperada."""
    inici = time.perf_counter()
    connectat: list[float] = []
    try:
        estat = desti.demana(
            operacio.metode, operacio.ruta, operacio.cos, lambda: connectat.append(time.perf_counter())
        )[0]
        falla = '' if estat == operacio.esperat else f'estat {estat}'
    except (OSError, http.client.HTTPException) as exc:
        # Només la mena d’error i el seu número: el text pot portar adreces o rutes d’aquesta màquina.
        numero = getattr(exc, 'winerror', None) or getattr(exc, 'errno', None)
        estat, falla = 0, type(exc).__name__ + (f' {numero}' if numero else '')
    fi = time.perf_counter()
    return Mostra(operacio.nom, fi - inici, (connectat[0] if connectat else fi) - inici, estat, falla)


def alhora(desti: Desti, torns: list[list[Operacio]], segons: float = 0.0) -> tuple[list[Mostra], float]:
    """Un client per torn, tots alhora. Torna totes les mostres i els segons que ha durat.

    Amb `segons`, cada client repeteix el seu torn d’operacions sense pausa fins que s’acaba el temps; sense, el fa
    una sola vegada.
    """
    barrera = threading.Barrier(len(torns) + 1)
    mostres: list[list[Mostra]] = [[] for _ in torns]
    fi = [0.0]

    def client(numero: int) -> None:
        torn, fetes = torns[numero], 0
        barrera.wait()
        while time.monotonic() < fi[0] if segons else fetes < len(torn):
            mostres[numero].append(peticio(desti, torn[fetes % len(torn)]))
            fetes += 1

    fils = [threading.Thread(target=client, args=(numero,), daemon=True) for numero in range(len(torns))]
    for fil in fils:
        fil.start()
    # Ningú no comença fins que hi són tots: el temps compta des que aquest fil deixa anar la barrera.
    fi[0] = time.monotonic() + segons
    inici = time.perf_counter()
    barrera.wait()
    for fil in fils:
        fil.join()
    return [mostra for propies in mostres for mostra in propies], time.perf_counter() - inici


# --- Resum de les mostres ------------------------------------------------------------------------------------------
def percentil(ordenats: list[float], p: int) -> float:
    """El valor que el `p` per cent de les mesures no supera (rang més proper)."""
    return ordenats[max(0, math.ceil(len(ordenats) * p / 100) - 1)]


def ms(segons: float) -> float:
    return round(segons * 1000, 1)


def resum(mostres: list[Mostra], segons: float) -> dict[str, dict[str, float]]:
    """De cada operació i del total: peticions, errors, p50, p95, p99, màxim i peticions per segon.

    I, d’aquest temps, el que se n’ha anat esperant la connexió: el servidor no el veu ni el compta.
    """
    if not mostres:
        raise ErrorMesura('No s’ha arribat a fer cap petició.')
    files = {}
    for nom in [*dict.fromkeys(mostra.operacio for mostra in mostres), 'total']:
        propies = [mostra for mostra in mostres if nom in (mostra.operacio, 'total')]
        temps = sorted(mostra.segons for mostra in propies)
        connectant = sorted(mostra.connectant for mostra in propies)
        files[nom] = {
            'peticions': len(propies),
            'errors': sum(bool(mostra.falla) for mostra in propies),
            'p50_ms': ms(percentil(temps, 50)),
            'p95_ms': ms(percentil(temps, 95)),
            'p99_ms': ms(percentil(temps, 99)),
            'max_ms': ms(temps[-1]),
            'per_segon': round(len(propies) / segons, 1),
            'connectant_p95_ms': ms(percentil(connectant, 95)),
            'connectant_p99_ms': ms(percentil(connectant, 99)),
            'connectant_max_ms': ms(connectant[-1]),
        }
    return files


def falles(mostres: list[Mostra]) -> dict[str, int]:
    """Quantes peticions han fallat de cada manera."""
    return dict(sorted(Counter(mostra.falla for mostra in mostres if mostra.falla).items()))


def comptadors(desti: Desti) -> Optional[dict[str, int]]:
    """El que el servidor compta de si mateix (`METRIQUES`), o None si no ho publica.

    Respostes enviades, quantes amb un 5xx, quantes de refusades pel límit i quantes han trigat fins a cada límit del
    seu histograma. La durada que compta el servidor va de començar a llegir la petició a haver-la respost: no hi
    entra el que el client ha esperat per connectar.
    """
    try:
        estat, capcaleres, cos = desti.demana('GET', serveix.METRIQUES)
        text = contingut(capcaleres, cos).decode('utf-8') if estat == 200 else ''
    except (OSError, http.client.HTTPException, EOFError, zlib.error, UnicodeDecodeError):
        return None
    if not text:
        return None

    def suma(patro: str) -> int:
        return sum(int(float(valor)) for valor in re.findall(patro, text, re.M))

    valors = {
        'respostes': suma(r'^cedial_durada_segons_count (\S+)$'),
        'errors_5xx': suma(r'^cedial_peticions_total\{metode="[^"]*",estat="5\d\d"\} (\S+)$'),
        'limitades': suma(r'^cedial_peticions_limitades_total (\S+)$'),
    }
    for limit, quantes in re.findall(r'^cedial_durada_segons_bucket\{le="([\d.]+)"\} (\S+)$', text, re.M):
        valors[f'fins_a_{limit}_s'] = int(float(quantes))
    return valors


def vist_pel_servidor(abans: Optional[dict[str, int]], despres: Optional[dict[str, int]]) -> Optional[dict[str, int]]:
    """El que el servidor ha comptat entre dues consultes de les mètriques (hi compta també la primera consulta)."""
    if abans is None or despres is None:
        return None
    return {nom: valor - abans.get(nom, 0) for nom, valor in despres.items()}


def salut(desti: Desti) -> bool:
    """Si `SALUT` respon «ok»."""
    try:
        estat, capcaleres, cos = desti.demana('GET', serveix.SALUT)
        return estat == 200 and contingut(capcaleres, cos).strip() == b'ok'
    except (OSError, http.client.HTTPException, EOFError, zlib.error):
        return False


# --- El servidor de prova ------------------------------------------------------------------------------------------
class MagatzemATrossos(serveix.Magatzem):
    """Una escriptura mal feta a propòsit, per a la prova de la prova (`--escriptura-a-trossos`).

    Escriu el fitxer al seu lloc, en dos trossos i sense el pany: qui el llegeix mentrestant en veu la meitat, i dues
    escriptures alhora es barregen. És el que `Magatzem.desa` evita.
    """

    def desa(self, fitxer: Path, dades: bytes, anota: Optional[Callable[..., None]] = None) -> None:
        if anota:
            anota(self.empremta_ara(fitxer), hashlib.sha256(dades).hexdigest(), len(dades))
        meitat = len(dades) // 2
        with open(fitxer, 'wb') as obert:
            obert.write(dades[:meitat])
            obert.flush()
            time.sleep(0.005)
            obert.write(dades[meitat:])


def serveix_la_prova(lloc: str, dades: str, per_defecte: bool, a_trossos: bool) -> int:
    """El procés del servidor de prova: el servidor de l’aplicació tal com és, a 127.0.0.1 i en un port lliure.

    Com el desplegament: el lloc construït, contrasenya (la de les variables d’entorn que li passa qui l’engega),
    registre i auditoria. Escriu el port per la sortida i serveix fins que qui l’ha engegat tanca el canal
    d’entrada o desapareix: no pot quedar engegat.
    """
    carpeta = Path(dades)
    magatzem = (MagatzemATrossos if a_trossos else serveix.Magatzem)(carpeta)
    limits = None if per_defecte else (serveix.Limit(SENSE_LIMIT, 60), serveix.Limit(*serveix.LIMIT_ENTRADES))
    with open(carpeta.with_name(carpeta.name + '-registre.jsonl'), 'w', encoding='utf-8') as sortida:
        servidor = serveix.Servidor(
            ('127.0.0.1', 0),
            serveix.carrega(lloc),
            serveix.credencial(os.environ),
            magatzem,
            serveix.Registre(sortida, 'rendiment', 'prova', 'INFO', sys.stderr),
            auditoria.Auditoria(magatzem.carpeta),
            limits,
        )
        threading.Thread(target=servidor.serve_forever, daemon=True).start()
        print(servidor.server_address[1], flush=True)
        try:
            sys.stdin.read()
        finally:
            servidor.shutdown()
            servidor.server_close()
    return 0


class ServidorDeProva:
    """El servidor de prova, engegat en un altre procés perquè els clients no li prenguin el temps de càlcul."""

    def __init__(self, lloc: Path, dades: Path, per_defecte: bool = False, a_trossos: bool = False) -> None:
        self.dades = dades
        # Una credencial per a aquesta mesura i prou: no s’escriu enlloc.
        usuari, contrasenya = 'rendiment', secrets.token_urlsafe(24)
        entorn = {**os.environ, serveix.USUARI: usuari, serveix.CONTRASENYA: contrasenya}
        ordre = [sys.executable, str(Path(__file__).resolve()), '--servidor', str(lloc), str(dades)]
        ordre += ['--limit-per-defecte'] * per_defecte + ['--escriptura-a-trossos'] * a_trossos
        self.proces = subprocess.Popen(
            ordre, cwd=ROOT, env=entorn, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True
        )
        port = self.proces.stdout.readline().strip() if self.proces.stdout else ''
        if not port.isdigit():
            self.tanca()
            raise ErrorMesura('El servidor de prova no s’ha engegat.')
        clau = serveix.credencial({serveix.USUARI: usuari, serveix.CONTRASENYA: contrasenya})
        self.desti = Desti(f'http://127.0.0.1:{port}/', clau)

    def tanca(self) -> None:
        """Atura el procés: li tanca el canal d’entrada i, si no n’hi ha prou, el mata."""
        for canal in (self.proces.stdin, self.proces.stdout):
            if canal:
                with suppress(OSError):
                    canal.close()
        try:
            self.proces.wait(timeout=10)
        except subprocess.TimeoutExpired:
            self.proces.kill()
            self.proces.wait()


def falta_pyodide() -> bool:
    """Si l’intèrpret del navegador no és on el busca el constructor del lloc, o no és el del seu lock."""
    return bool(obte_pyodide.falten(obte_pyodide.DESTI, obte_pyodide.carrega_lock()))


def falta_interpret() -> str:
    """Què falta per executar el motor amb l’intèrpret del navegador, o res."""
    if not shutil.which('node'):
        return 'no hi ha node'
    if falta_pyodide():
        return 'Pyodide no és a .pyodide/ (python portal/obte_pyodide.py)'
    return ''


def desti_de_fora(adreca: str) -> Desti:
    """Un servei que ja funciona. La credencial, si en té, ve de les variables d’entorn i no de l’adreça."""
    parts = urlsplit(adreca)
    if parts.scheme not in ('http', 'https') or not parts.hostname:
        raise ErrorMesura('L’adreça ha de començar per http:// o https:// i dir un servidor.')
    if parts.username or parts.password:
        raise ErrorMesura(
            f'L’adreça no pot portar l’usuari ni la contrasenya: van a les variables {serveix.USUARI} i '
            f'{serveix.CONTRASENYA}.'
        )
    if parts.path not in ('', '/') or parts.query or parts.fragment:
        raise ErrorMesura('L’adreça ha de ser la de l’aplicació, sense cap ruta ni consulta.')
    return Desti(adreca, serveix.credencial(os.environ))


class Entorn:
    """El que comparteixen els escenaris: les opcions, la carpeta temporal, el lloc construït i els servidors."""

    def __init__(self, args: argparse.Namespace) -> None:
        self.args = args
        self.extern = desti_de_fora(args.adreca) if args.adreca else None
        self.tmp = Path(tempfile.mkdtemp(prefix='cedial-rendiment-'))
        self.servidors: dict[str, ServidorDeProva] = {}
        self.construit: Optional[Path] = None
        self.ple: Optional[dict[str, int]] = None

    def lloc(self) -> Path:
        """El lloc construït, amb el motor si hi ha l’intèrpret. Es construeix un sol cop."""
        if self.construit is None:
            desti = self.tmp / 'lloc'
            try:
                construeix.construeix(desti, versio='rendiment', motor=not falta_pyodide())
            except construeix.ErrorPortal as exc:
                raise ErrorMesura('No s’ha pogut construir el lloc: ' + str(exc)) from exc
            self.construit = desti
        return self.construit

    def servidor(self, nom: str, **opcions: bool) -> ServidorDeProva:
        """Un servidor de prova amb aquest nom i la seva carpeta de dades. S’engega el primer cop que es demana."""
        if nom not in self.servidors:
            self.servidors[nom] = ServidorDeProva(self.lloc(), self.tmp / ('dades-' + nom), **opcions)
        return self.servidors[nom]

    def capacitat(self) -> ServidorDeProva:
        """El servidor de prova sense límit d’escriptures: mesura la capacitat, no el límit."""
        return self.servidor('capacitat', a_trossos=self.args.escriptura_a_trossos)

    def desti(self) -> Desti:
        return self.extern or self.capacitat().desti

    def omple(self) -> dict[str, int]:
        """Posa a les carpetes del servidor de prova l’expedient sintètic sencer, com després d’avaluar-ho tot."""
        if self.ple is None:
            desti, fitxers, octets = self.capacitat().desti, 0, 0
            for modul in serveix.MODULS:
                for nom in ('entrada.json', 'resultat.json', 'informe.md'):
                    cos = (self.lloc() / 'demo' / modul / nom).read_bytes()
                    if desti.demana('PUT', f'{serveix.API}{modul}/{nom}', cos)[0] != 200:
                        raise ErrorMesura('No s’ha pogut posar l’expedient sintètic al servidor de prova.')
                    fitxers, octets = fitxers + 1, octets + len(cos)
            self.ple = {'fitxers': fitxers, 'octets': octets}
        return self.ple

    def tanca(self) -> None:
        """Atura els servidors de prova i esborra la carpeta temporal."""
        for servidor in self.servidors.values():
            servidor.tanca()
        shutil.rmtree(self.tmp, ignore_errors=True)


# --- Càrrega i estrès ----------------------------------------------------------------------------------------------
def torns_de_carrega(entorn: Entorn, quants: int) -> list[list[Operacio]]:
    """El que fa cada client, en ordre: portada, estat, portada, estat i una escriptura. Fora, només llegeix."""
    portada, estat = Operacio('portada', 'GET', '/'), Operacio('estat', 'GET', serveix.ESTAT)
    if entorn.extern:
        return [[portada, estat] for _ in range(quants)]
    torns = []
    for numero in range(quants):
        # Cada client desa l’entrada sintètica d’un mòdul: el que desa la pàgina, amb la mida que té de veritat.
        modul = serveix.MODULS[numero % len(serveix.MODULS)]
        entrada = (entorn.lloc() / 'demo' / modul / 'entrada.json').read_bytes()
        escriptura = Operacio('escriptura', 'PUT', f'{serveix.API}{modul}/entrada.json', entrada)
        torns.append([portada, estat, portada, estat, escriptura])
    return torns


def sota_carrega(entorn: Entorn, quants: int, segons: float) -> dict[str, Any]:
    """`quants` clients alhora durant `segons`: el resum de les mostres i el que n’ha comptat el servidor."""
    desti = entorn.desti()
    expedient = None if entorn.extern else entorn.omple()
    torns = torns_de_carrega(entorn, quants)
    abans = comptadors(desti)
    mostres, durada = alhora(desti, torns, segons)
    # El servidor compta cada resposta quan ja l’ha enviat: se li deixa un moment.
    time.sleep(0.2)
    despres = comptadors(desti)
    return {
        'clients': quants,
        'segons': round(durada, 1),
        'torn_de_cada_client': [operacio.nom for operacio in torns[0]],
        'expedient': expedient,
        'operacions': resum(mostres, durada),
        'falles': falles(mostres),
        'servidor': vist_pel_servidor(abans, despres),
        'salut_en_acabar': salut(desti),
    }


def de_quina_mena(fallades: dict[str, int]) -> str:
    """Els errors, per mena, per posar-los darrere del seu nombre; res si no n’hi ha hagut cap."""
    return ' (' + ', '.join(f'{quants} de «{mena}»' for mena, quants in fallades.items()) + ')' if fallades else ''


def carrega(entorn: Entorn) -> Mesura:
    """20 clients alhora: p95 ≤ 500 ms, de cada operació i del total, i cap error (RNF-001, RNF-003)."""
    mesura = sota_carrega(entorn, CLIENTS, entorn.args.durada)
    operacions = mesura['operacions']
    total, pitjor = operacions['total'], max(operacions, key=lambda nom: operacions[nom]['p95_ms'])
    lectures = ' (només lectures)' if entorn.extern else ''
    if total['errors'] == total['peticions']:
        # El temps d’una resposta que no és l’esperada no diu res del servei: no hi ha res a comparar amb el llindar.
        rapid = NO_MESURAT
    else:
        rapid = COMPLEIX if operacions[pitjor]['p95_ms'] <= P95_MAXIM * 1000 else NO_COMPLEIX
    return mesura, [
        Veredicte(
            'carrega',
            'RNF-001',
            f'p95 ≤ {P95_MAXIM * 1000:.0f} ms amb {CLIENTS} clients alhora{lectures}',
            f'p95 del total {num(total["p95_ms"])} ms; el pitjor, «{pitjor}», {num(operacions[pitjor]["p95_ms"])} ms',
            rapid,
        ),
        Veredicte(
            'carrega',
            'RNF-001, RNF-003',
            f'0 errors amb {CLIENTS} clients alhora{lectures}',
            f'{total["errors"]} errors en {total["peticions"]} peticions' + de_quina_mena(mesura['falles']),
            COMPLEIX if total['errors'] == 0 else NO_COMPLEIX,
        ),
    ]


def estres(entorn: Entorn) -> Mesura:
    """100 clients alhora. Sense llindar al resum: informa, i comprova que el servei segueix dret en acabar."""
    mesura = sota_carrega(entorn, CLIENTS_ESTRES, entorn.args.durada_estres)
    total = mesura['operacions']['total']
    return mesura, [
        Veredicte(
            'estres',
            'RNF-003',
            f'sense llindar al resum: {CLIENTS_ESTRES} clients alhora',
            f'p95 del total {num(total["p95_ms"])} ms; {total["errors"]} errors en {total["peticions"]} peticions'
            + de_quina_mena(mesura['falles']),
            INFORMATIU,
        ),
        Veredicte(
            'estres',
            'T-007',
            f'{serveix.SALUT} respon en acabar l’estrès',
            'respon «ok»' if mesura['salut_en_acabar'] else 'no respon «ok»',
            COMPLEIX if mesura['salut_en_acabar'] else NO_COMPLEIX,
        ),
    ]


# --- Concurrència --------------------------------------------------------------------------------------------------
def continguts() -> list[bytes]:
    """Un contingut per escriptor, tots de la mateixa mida i cadascun amb una lletra pròpia: una barreja es veu."""
    return [
        b'{"client": %d, "farciment": "' % numero + bytes([ord('a') + numero]) * MIDA_CONTINGUT + b'"}\n'
        for numero in range(ESCRIPTORS)
    ]


def lectura(desti: Desti, ruta: str, menes: dict[bytes, str]) -> str:
    """Llegeix el fitxer un cop i diu què hi ha: la mena del contingut, si és un dels de `menes`; «a_mitges», si
    no n’és cap, i «errors», si no s’ha pogut llegir."""
    try:
        estat, capcaleres, cos = desti.demana('GET', ruta)
    except (OSError, http.client.HTTPException):
        return 'errors'
    if estat != 200:
        return 'errors'
    try:
        return menes.get(contingut(capcaleres, cos), 'a_mitges')
    except (OSError, EOFError, zlib.error):
        return 'a_mitges'


def lectors(desti: Desti, menes: dict[bytes, str], acabat: threading.Event) -> Callable[[], Counter]:
    """Engega els clients que llegeixen el fitxer sense parar. El que torna els espera i en dona el recompte."""
    recomptes: list[Counter] = [Counter() for _ in range(LECTORS)]

    def lector(recompte: Counter) -> None:
        while not acabat.is_set():
            recompte[lectura(desti, FITXER, menes)] += 1

    fils = [threading.Thread(target=lector, args=(recompte,), daemon=True) for recompte in recomptes]
    for fil in fils:
        fil.start()

    def recull() -> Counter:
        for fil in fils:
            fil.join()
        return sum(recomptes, Counter())

    return recull


def al_disc(servidor: ServidorDeProva, menes: dict[bytes, str]) -> dict[str, Any]:
    """El que queda a la carpeta del servidor de prova: el fitxer, cap de provisional i la cadena d’auditoria."""
    fitxer = servidor.dades / FITXER[len(serveix.API) :]
    try:
        registres = auditoria.comprova(auditoria.fitxer_de(servidor.dades))[0]
    except auditoria.ErrorAuditoria:
        registres = None
    return {
        'fitxer': menes.get(fitxer.read_bytes(), 'a_mitges'),
        'provisionals': len(list(fitxer.parent.glob('.*.nou'))),
        'registres_auditoria': registres,
    }


def concurrencia(entorn: Entorn) -> Mesura:
    """20 clients desen el mateix fitxer mentre uns altres el llegeixen i uns altres hi volen desar el que no es pot."""
    servidor, valids = entorn.capacitat(), continguts()
    # Text que no és UTF-8: s’ha de rebutjar amb un 400 i no ha d’arribar mai al fitxer.
    invalid = b'\xff\xfe' + b'x' * MIDA_CONTINGUT
    desti, menes = servidor.desti, {**dict.fromkeys(valids, 'senceres'), invalid: 'invalides'}
    if desti.demana('PUT', FITXER, valids[0])[0] != 200:
        raise ErrorMesura('No s’ha pogut desar el primer contingut al servidor de prova.')
    torns = [[Operacio('escriptura', 'PUT', FITXER, cos)] * VOLTES for cos in valids]
    torns += [[Operacio('rebuig', 'PUT', FITXER, invalid, 400)] * VOLTES] * INVALIDS
    acabat = threading.Event()
    recull = lectors(desti, menes, acabat)
    try:
        mostres, segons = alhora(desti, torns)
    finally:
        acabat.set()
        lectures = recull()
    disc = al_disc(servidor, menes)
    finals = (lectura(desti, FITXER, menes), disc['fitxer'])
    sencer = set(finals) == {'senceres'} and not disc['provisionals']
    invalides = lectures['invalides'] + finals.count('invalides')
    fallades = {nom: sum(bool(m.falla) for m in mostres if m.operacio == nom) for nom in ('escriptura', 'rebuig')}
    llegides, netes = sum(lectures.values()), lectures['senceres'] == sum(lectures.values())
    mesura = {
        'clients': len(torns) + LECTORS,
        'escriptors': ESCRIPTORS,
        'lectors': LECTORS,
        'invalids': INVALIDS,
        'octets_per_contingut': len(valids[0]),
        'segons': round(segons, 1),
        'operacions': resum(mostres, segons),
        'falles': falles(mostres),
        'lectures': {mena: lectures[mena] for mena in ('senceres', 'a_mitges', 'invalides', 'errors')},
        'fitxer_final': {'llegit': finals[0], 'al_disc': finals[1], 'provisionals': disc['provisionals']},
        'registres_auditoria': disc['registres_auditoria'],
    }
    return mesura, [
        Veredicte(
            'concurrencia',
            'RNF-010',
            f'{ESCRIPTORS} clients desen el mateix fitxer: cada lectura és un contingut sencer i el final n’és un',
            f'{llegides} lectures: {lectures["a_mitges"]} a mitges i {lectures["errors"]} amb error; '
            f'{ESCRIPTORS * VOLTES} escriptures: {fallades["escriptura"]} amb error; '
            f'fitxer final {"sencer" if sencer else "a mitges"}',
            NO_MESURAT
            if not llegides
            else COMPLEIX
            if netes and sencer and not fallades['escriptura']
            else NO_COMPLEIX,
        ),
        Veredicte(
            'concurrencia',
            'RNF-010',
            '0 fitxers escrits davant d’una entrada invàlida',
            f'{INVALIDS * VOLTES - fallades["rebuig"]} de {INVALIDS * VOLTES} escriptures de text que no és UTF-8 '
            f'rebutjades amb un 400; {invalides} vegades s’ha trobat aquest text al fitxer',
            COMPLEIX if not invalides and not fallades['rebuig'] else NO_COMPLEIX,
        ),
        Veredicte(
            'concurrencia',
            'RF-029',
            'la cadena d’auditoria queda íntegra després de les escriptures alhora',
            'trencada' if disc['registres_auditoria'] is None else f'íntegra, {disc["registres_auditoria"]} registres',
            NO_COMPLEIX if disc['registres_auditoria'] is None else COMPLEIX,
        ),
    ]


# --- Límit d’escriptures -------------------------------------------------------------------------------------------
def limit(entorn: Entorn) -> Mesura:
    """Amb el límit per defecte: el que en passa rep un 429 i no es desa, llegir no es limita i el fre s’acaba."""
    desti = entorn.servidor('limit', per_defecte=True).desti
    maxim, finestra = serveix.LIMIT_ESCRIPTURES
    # Un terç més d’escriptures de les que el límit deixa fer en una finestra, repartides entre tots els clients.
    voltes = math.ceil(maxim * 4 / 3 / CLIENTS)
    torns = [[Operacio('escriptura', 'PUT', FITXER, b'{"client": %d}' % numero)] * voltes for numero in range(CLIENTS)]
    mostres, segons = alhora(desti, torns)
    estats = Counter(mostra.estat for mostra in mostres)
    # Mentre dura el fre: llegir no es limita, i el que es refusa no es desa.
    lectures = [desti.demana('GET', ruta)[0] for ruta in ('/', serveix.ESTAT, FITXER, serveix.SALUT)]
    refusat = b'{"refusat": true}'
    estat, capcaleres, _ = desti.demana('PUT', FITXER, refusat)
    espera = capcaleres.get('Retry-After', '')
    frenat = estat == 429 and capcaleres.get(serveix.CODI_ERROR) == 'LIM-429' and espera.isdigit()
    desat = lectura(desti, FITXER, {refusat: 'refusat'}) == 'refusat'
    limitades = (comptadors(desti) or {}).get('limitades')
    despres = 0
    if frenat:
        # El servidor diu quants segons falten perquè la primera escriptura surti de la finestra.
        time.sleep(int(espera) + 0.5)
        despres = desti.demana('PUT', FITXER, b'{"recuperat": true}')[0]
    mesura = {
        'limit': {'escriptures': maxim, 'segons': finestra},
        'clients': CLIENTS,
        'escriptures': len(mostres),
        'segons_de_la_rafega': round(segons, 1),
        'acceptades': estats[200],
        'refusades_amb_429': estats[429],
        'altres_respostes': len(mostres) - estats[200] - estats[429],
        'lectures_durant_el_fre': lectures,
        'retry_after': espera,
        'limitades_segons_el_servidor': limitades,
        'estat_en_tornar_a_desar': despres,
    }
    exacte = estats[200] == maxim and estats[429] == len(mostres) - maxim
    return mesura, [
        Veredicte(
            'limit',
            'RNF-004',
            f'de {len(mostres)} escriptures seguides, {maxim} es fan i la resta reben un 429',
            f'{estats[200]} fetes i {estats[429]} amb un 429, en {num(round(segons, 1))} s',
            NO_MESURAT if segons >= finestra else COMPLEIX if exacte else NO_COMPLEIX,
        ),
        Veredicte(
            'limit',
            'RNF-004',
            'mentre dura el fre, llegir no es limita i el que es refusa no es desa',
            f'lectures: {", ".join(map(str, lectures))}; escriptura: {estat}, {"desada" if desat else "no desada"}',
            COMPLEIX if set(lectures) == {200} and frenat and not desat else NO_COMPLEIX,
        ),
        Veredicte(
            'limit',
            'RNF-004',
            'passada la finestra, es torna a poder desar',
            f'després d’esperar els {espera} s de Retry-After, l’escriptura rep un {despres}'
            if frenat
            else 'sense fre',
            COMPLEIX if despres == 200 else NO_COMPLEIX,
        ),
    ]


# --- El motor ------------------------------------------------------------------------------------------------------
def cronometra(ordre: list[str]) -> tuple[float, int]:
    """Executa una ordre i en torna els segons i el codi de sortida; -1 si passa de `TEMPS_ORDRE` i es talla."""
    inici = time.perf_counter()
    try:
        codi = subprocess.run(ordre, cwd=ROOT, capture_output=True, timeout=TEMPS_ORDRE).returncode
    except subprocess.TimeoutExpired:
        codi = -1
    return time.perf_counter() - inici, codi


def motor(entorn: Entorn) -> Mesura:
    """Cada mòdul de l’expedient sintètic per la línia d’ordres, com un procés nou: ≤ 5 s (RNF-001)."""
    demo, pitjors = entorn.lloc() / 'demo', {}
    for modul in serveix.MODULS:
        temps = []
        for volta in range(REPETICIONS):
            sortida = entorn.tmp / 'motor' / f'{modul}-{volta}'
            segons, codi = cronometra(
                [sys.executable, '-m', 'motor_cedial', str(demo / modul / 'entrada.json'), '--modul', modul]
                + ['--sortida', str(sortida)]
            )
            temps.append(segons)
            # Un resultat ràpid que no és el que publica el lloc no és cap mesura.
            publicat = (demo / modul / 'resultat.json').read_bytes()
            if codi > 0 or (codi == 0 and (sortida / 'resultat.json').read_bytes() != publicat):
                raise ErrorMesura(f'El motor no ha donat per a {modul} el resultat que publica el lloc.')
        pitjors[modul] = round(max(temps), 3)
    lent = max(pitjors, key=lambda modul: pitjors[modul])
    mesura = {'execucions_per_modul': REPETICIONS, 'pitjor_segons': pitjors}
    return mesura, [
        Veredicte(
            'motor',
            'RNF-001',
            f'cada mòdul de l’expedient sintètic per la línia d’ordres ≤ {MODUL_MAXIM:.0f} s',
            f'el més lent, {lent}: {num(pitjors[lent])} s (la pitjor de {REPETICIONS} execucions de cada un dels '
            f'{len(pitjors)} mòduls)',
            COMPLEIX if pitjors[lent] <= MODUL_MAXIM else NO_COMPLEIX,
        )
    ]


def expedient(entorn: Entorn) -> Mesura:
    """L’expedient complet amb l’intèrpret del navegador sota node, amb el motor ja carregat: ≤ 120 s (KPI-04)."""
    llindar = f'expedient complet ≤ {EXPEDIENT_MAXIM:.0f} s amb el motor carregat (sota node: no és un navegador)'
    falta = falta_interpret()
    if falta:
        return {'no_mesurat': falta}, [Veredicte('expedient', 'KPI-04, RNF-001', llindar, falta, NO_MESURAT)]
    sortida = entorn.tmp / 'expedient.json'
    ordre = [shutil.which('node') or 'node', '--input-type=module', '-e', NODE, str(entorn.lloc()), str(sortida)]
    total, codi = cronometra([*ordre, serveix.FORMAT_CARPETES])
    if codi == -1:
        mesurat = f'tallat als {TEMPS_ORDRE} s'
        return {'tallat': True}, [Veredicte('expedient', 'KPI-04, RNF-001', llindar, mesurat, NO_COMPLEIX)]
    mesura = json.loads(sortida.read_text(encoding='utf-8')) if codi == 0 and sortida.is_file() else {}
    if 'expedient_ms' not in mesura or mesura.get('lloc') != 'servidor':
        raise ErrorMesura('El motor del lloc construït no s’ha pogut executar sota node.')
    moduls = mesura['moduls']
    bons = [modul for modul, pas in moduls.items() if pas['acceptat'] and pas['igual']]
    segons = mesura['expedient_ms'] / 1000
    mesura = {
        'segons_expedient': round(segons, 3),
        'segons_carregar_el_motor': round(mesura['carrega_ms'] / 1000, 3),
        'segons_del_proces': round(total, 3),
        'moduls_iguals_als_publicats': len(bons),
        'escriptures_a_les_carpetes': mesura['escriptures'],
        'segons_per_modul': {modul: round(pas['ms'] / 1000, 3) for modul, pas in moduls.items()},
    }
    complet, maxim = len(bons) == len(serveix.MODULS), serveix.LIMIT_ESCRIPTURES[0]
    return mesura, [
        Veredicte(
            'expedient',
            'KPI-04, RNF-001',
            llindar,
            f'{num(mesura["segons_expedient"])} s per a {len(bons)} de {len(serveix.MODULS)} mòduls, iguals als que '
            f'publica el lloc; carregar el motor, {num(mesura["segons_carregar_el_motor"])} s més',
            COMPLEIX if complet and segons <= EXPEDIENT_MAXIM else NO_COMPLEIX,
        ),
        Veredicte(
            'expedient',
            'RNF-004',
            f'avaluar l’expedient complet no arriba al límit d’escriptures ({maxim} per minut i adreça)',
            f'la pàgina desa {mesura["escriptures_a_les_carpetes"]} fitxers a les carpetes',
            COMPLEIX if complet and mesura['escriptures_a_les_carpetes'] < maxim else NO_COMPLEIX,
        ),
    ]


# --- Informe -------------------------------------------------------------------------------------------------------
ESCENARIS: dict[str, Callable[[Entorn], Mesura]] = {
    'carrega': carrega,
    'estres': estres,
    'concurrencia': concurrencia,
    'limit': limit,
    'motor': motor,
    'expedient': expedient,
}
# El que es mesura si no es diu res. L’estrès és llarg i es demana a part.
PER_DEFECTE = ('carrega', 'concurrencia', 'limit', 'motor', 'expedient')
# Els que escriuen a l’expedient: només contra el servidor de prova.
NOMES_DE_PROVA = ('concurrencia', 'limit')


def num(valor: float) -> str:
    """Un nombre per a la taula: els decimals, amb coma."""
    return str(valor).replace('.', ',')


def maquina() -> dict[str, Any]:
    """On s’ha mesurat. Sense el nom de l’ordinador ni cap ruta."""
    node = shutil.which('node')
    versio = subprocess.run([node, '--version'], capture_output=True, text=True).stdout.strip() if node else None
    return {
        'sistema': platform.platform(),
        'arquitectura': platform.machine(),
        'processador': platform.processor(),
        'nuclis': os.cpu_count(),
        'python': f'{platform.python_implementation()} {platform.python_version()}',
        'node': versio,
    }


def en_columnes(files: list[list[str]]) -> list[str]:
    """Files de text alineades per columnes; els nombres, a la dreta. La primera fila és la capçalera."""
    amples = [max(len(fila[columna]) for fila in files) for columna in range(len(files[0]))]
    linies = []
    for fila in files:
        celles = [
            cella.rjust(ample) if re.fullmatch(r'[\d,]+', cella) else cella.ljust(ample)
            for cella, ample in zip(fila, amples)
        ]
        linies.append('  '.join(celles).rstrip())
    return linies


def temps_en_text(escenaris: dict[str, dict[str, Any]]) -> list[str]:
    """Els temps de cada operació, tal com els han vist els clients, i el que n’ha comptat el servidor."""
    camps = ('peticions', 'errors', 'p50_ms', 'p95_ms', 'p99_ms', 'max_ms', 'per_segon')
    files = [
        ['Escenari', 'Clients', 'Operació', 'Peticions', 'Errors', 'p50 ms', 'p95 ms', 'p99 ms', 'màx ms', 'Per segon']
    ]
    servidor = []
    for nom, mesura in escenaris.items():
        for operacio, fila in mesura.get('operacions', {}).items():
            files.append([nom, str(mesura['clients']), operacio, *(num(fila[camp]) for camp in camps)])
        total, vist = mesura.get('operacions', {}).get('total'), mesura.get('servidor')
        if total:
            servidor.append(
                f'A «{nom}», esperant la connexió: p95 {num(total["connectant_p95_ms"])} ms, '
                f'p99 {num(total["connectant_p99_ms"])} ms i màxim {num(total["connectant_max_ms"])} ms.'
            )
        if vist and vist['respostes']:
            rapides = num(round(100 * vist.get('fins_a_0.5_s', 0) / vist['respostes'], 1))
            servidor.append(
                f'Segons el servidor, a «{nom}»: {vist["respostes"]} respostes, el {rapides} % en mig segon o menys '
                f'des que arriba la petició, i {vist["errors_5xx"]} amb un 5xx.'
            )
    return [*en_columnes(files), *servidor, ''] if len(files) > 1 else []


def taula(informe: dict[str, Any]) -> str:
    """L’informe, per llegir: on s’ha mesurat, els temps de cada operació i cada llindar amb el que s’ha mesurat."""
    lloc = informe['maquina']
    linies = [
        f'Avaluador CEDIAL · mesura de rendiment · {informe["data"]}',
        f'Màquina: {lloc["sistema"]}, {lloc["processador"] or lloc["arquitectura"]}, {lloc["nuclis"]} nuclis · '
        f'{lloc["python"]} · node {lloc["node"] or "no hi és"}',
        'Servidor: ' + informe['desti'],
        '',
        *temps_en_text(informe['escenaris']),
        'Llindars del resum i comprovacions de la tasca:',
    ]
    for veredicte in informe['veredictes']:
        linies.append(
            f'  {veredicte["resultat"]:<11}  {veredicte["escenari"]} · {veredicte["requisit"]} · {veredicte["llindar"]}'
        )
        linies.append(' ' * 15 + veredicte['mesurat'])
    return '\n'.join(linies)


def desa(fitxer: Path, informe: dict[str, Any]) -> None:
    fitxer.parent.mkdir(parents=True, exist_ok=True)
    with open(fitxer, 'w', encoding='utf-8', newline='\n') as obert:
        json.dump(informe, obert, ensure_ascii=False, indent=1)
        obert.write('\n')


def codi_de(veredictes: list[dict[str, str]]) -> int:
    """0 si tot compleix; 1 si alguna cosa no compleix; 2 si alguna cosa no s’ha pogut mesurar."""
    resultats = {veredicte['resultat'] for veredicte in veredictes}
    return 1 if NO_COMPLEIX in resultats else 2 if NO_MESURAT in resultats or not resultats else 0


def tria(args: argparse.Namespace) -> list[str]:
    """Els escenaris que es mesuren, en l’ordre de sempre."""
    if args.escriptura_a_trossos and (args.adreca or args.escenari not in (None, ['concurrencia'])):
        raise ErrorMesura('--escriptura-a-trossos només val per a l’escenari de concurrència del servidor de prova.')
    if args.escriptura_a_trossos:
        triats = ['concurrencia']
    else:
        triats = args.escenari or (['carrega'] if args.adreca else list(PER_DEFECTE))
    if args.estres:
        triats = [*triats, 'estres']
    if args.adreca and set(triats) & set(NOMES_DE_PROVA):
        raise ErrorMesura(
            f'Contra una adreça només es llegeix: {" i ".join(NOMES_DE_PROVA)} es mesuren amb el servidor de prova.'
        )
    return [nom for nom in ESCENARIS if nom in triats]


def mesura_tot(entorn: Entorn, triats: list[str]) -> dict[str, Any]:
    """Mesura cada escenari i en fa l’informe. Un que no es pot mesurar no atura els altres."""
    informe: dict[str, Any] = {
        'format': FORMAT,
        'data': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'maquina': maquina(),
        'desti': f'{entorn.extern.nom}, un servei que ja funciona: només s’hi llegeix.' if entorn.extern else DE_PROVA,
        'llindars': {
            'clients': CLIENTS,
            'p95_ms': P95_MAXIM * 1000,
            'modul_s': MODUL_MAXIM,
            'expedient_s': EXPEDIENT_MAXIM,
        },
        'escenaris': {},
        'veredictes': [],
    }
    for nom in triats:
        print(f'Mesurant «{nom}»…', file=sys.stderr, flush=True)
        try:
            mesura, veredictes = ESCENARIS[nom](entorn)
        except ErrorMesura as exc:
            mesura, veredictes = {'no_mesurat': str(exc)}, [Veredicte(nom, '—', '—', str(exc), NO_MESURAT)]
        informe['escenaris'][nom] = mesura
        informe['veredictes'] += [veredicte._asdict() for veredicte in veredictes]
    informe['codi_de_sortida'] = codi_de(informe['veredictes'])
    return informe


def arguments(argv: Optional[list[str]]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description='Mesura el rendiment de l’Avaluador CEDIAL contra els llindars del resum del projecte.'
    )
    parser.add_argument(
        '--escenari',
        action='append',
        choices=list(ESCENARIS),
        help=f'Escenari que es vol mesurar; es pot repetir. Per defecte: {", ".join(PER_DEFECTE)}.',
    )
    parser.add_argument(
        '--estres', action='store_true', help=f'Mesura també l’estrès: {CLIENTS_ESTRES} clients alhora.'
    )
    parser.add_argument('--durada', type=float, default=DURADA, help=f'Segons de càrrega; per defecte, {DURADA:.0f}.')
    parser.add_argument(
        '--durada-estres', type=float, default=DURADA_ESTRES, help=f'Segons d’estrès; per defecte, {DURADA_ESTRES:.0f}.'
    )
    parser.add_argument(
        '--adreca',
        help='Adreça d’un servei que ja funciona, en lloc del servidor de prova. Només s’hi llegeix. La credencial, '
        f'a les variables {serveix.USUARI} i {serveix.CONTRASENYA}.',
    )
    parser.add_argument('--informe', type=Path, default=INFORME, help='On s’escriu l’informe JSON.')
    parser.add_argument(
        '--escriptura-a-trossos',
        action='store_true',
        help='La prova de la prova: el servidor de prova escriu malament a propòsit i la concurrència ho ha de veure.',
    )
    # El que fa servir aquest mateix programa per engegar el servidor de prova en un altre procés.
    parser.add_argument('--servidor', nargs=2, help=argparse.SUPPRESS)
    parser.add_argument('--limit-per-defecte', action='store_true', help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if min(args.durada, args.durada_estres) <= 0:
        parser.error('Les durades han de ser de més de zero segons.')
    return args


def main(argv: Optional[list[str]] = None) -> int:
    args = arguments(argv)
    if args.servidor:
        lloc, dades = args.servidor
        return serveix_la_prova(lloc, dades, args.limit_per_defecte, args.escriptura_a_trossos)
    try:
        triats = tria(args)
        entorn = Entorn(args)
    except (ErrorMesura, serveix.ErrorServidor) as exc:
        print('No s’ha mesurat res: ' + str(exc), file=sys.stderr)
        return 2
    try:
        informe = mesura_tot(entorn, triats)
    finally:
        # Passi el que passi, no queda cap servidor engegat ni cap carpeta temporal.
        entorn.tanca()
    desa(args.informe, informe)
    print(taula(informe))
    return informe['codi_de_sortida']


if __name__ == '__main__':
    for canal in (sys.stdout, sys.stderr):
        if hasattr(canal, 'reconfigure'):
            canal.reconfigure(encoding='utf-8')
    raise SystemExit(main())
