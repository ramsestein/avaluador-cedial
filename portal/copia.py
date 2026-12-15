#!/usr/bin/env python3
"""Còpia i restauració de l’expedient: perquè el treball que hi ha a les carpetes no es perdi (RF-030, RNF-011).

Ús, des de l’arrel del projecte:

    python portal/copia.py desa --origen <adreça o carpeta> --sortida <fitxer.zip>
    python portal/copia.py comprova <fitxer.zip>
    python portal/copia.py restaura --copia <fitxer.zip> --desti <adreça o carpeta> [--substitueix]

- `desa` llegeix totes les carpetes de l’expedient i n’escriu una còpia. No trepitja cap fitxer que ja existeixi.
- `comprova` diu si una còpia és correcta. No toca res.
- `restaura` comprova la còpia i, si és correcta, deixa les carpetes exactament com diu. Restaurar substitueix tot
  l’expedient: si al destí ja n’hi ha un, no escriu res si no se li diu `--substitueix`.

L’origen i el destí són l’adreça d’un servei engegat (`https://…`) o la carpeta de dades d’un servidor aturat (la
de `CEDIAL_DADES`): l’ordre no comparteix el pany del servidor. Contra una adreça passa per la mateixa API que les
pàgines, de manera que una restauració també queda dita a l’auditoria del servei i hi compta per al límit
d’escriptures.

Què és una còpia: un zip amb `manifest.json` (`format`, `creada`, `origen` i, de cada fitxer, la `ruta`, la `mida`
i el `sha256`) i els fitxers a `dades/<carpeta>/<fitxer>`. No porta el registre d’auditoria i no va xifrada.

Què no pot fer una còpia dolenta (CA-030, RN-014): escriure. Abans de tocar el destí es comprova sencera: les
entrades del zip són exactament el manifest i els fitxers que diu, sense repetits; cada ruta és de la llista tancada
de `serveix.CARPETES`; cada fitxer fa el que diu el manifest, no passa de `serveix.LIMIT`, té l’empremta que hi diu
i és text UTF-8. El zip no s’extreu mai al disc: cada entrada es llegeix a la memòria, amb aquell límit, i només
s’escriu a rutes de la llista tancada.

Què passa si una restauració falla a mitges, o si qui l’executa la talla: es torna a deixar el que hi havia, que
s’ha llegit abans de començar. Si tampoc no es pot, l’ordre diu quins fitxers d’abans hi falten: és l’únic cas en
què el destí no queda ni com estava ni com la còpia.

La credencial surt de les variables d’entorn `CEDIAL_USUARI` i `CEDIAL_CONTRASENYA`, totes dues o cap. No es pot
passar a l’ordre, una adreça que la porti a dins es rebutja, i no s’escriu mai: ni a la sortida ni al manifest. Quan
l’ordre no s’entén, el missatge tampoc no repeteix el que s’hi ha escrit.

Acaba amb 0 si tot ha anat bé; amb 1 si la còpia no és correcta o l’operació ha fallat; amb 2 si l’ordre no es
pot ni començar: està mal escrita, la carpeta o el fitxer de la còpia no existeixen, el fitxer de sortida ja
existeix, o de les dues variables només n’hi ha una.
"""

import argparse
import hashlib
import http.client
import io
import json
import os
import re
import secrets
import ssl
import struct
import sys
import time
import zipfile
import zlib
from contextlib import suppress
from datetime import datetime, timezone
from email.message import Message
from pathlib import Path
from typing import Mapping, NoReturn, Optional, Sequence, Union
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from portal import serveix  # noqa: E402

FORMAT = 'cedial-copia-1.0'
MANIFEST = 'manifest.json'
# Dins del zip, cada fitxer de l’expedient és sota aquesta carpeta: dades/M05/entrada.json.
DADES = 'dades/'
# La llista tancada de `serveix.CARPETES`, com a rutes «carpeta/fitxer». Ni a la còpia ni al destí no hi cap res més.
RUTES = tuple(sorted(carpeta + '/' + nom for carpeta, noms in serveix.CARPETES.items() for nom in noms))
# El que el manifest diu de cada fitxer, i la forma d’una empremta SHA-256.
CAMPS = {'ruta', 'mida', 'sha256'}
EMPREMTA = re.compile(r'[0-9a-f]{64}')
MASSA_GRAN = f'passa de {serveix.LIMIT // 1024} kB, que és el màxim de cada fitxer de l’expedient.'
INTERROMPUT = 'S’ha interromput abans d’acabar.'
# Com pot venir comprimida una entrada. Qualsevol altra manera no és d’una còpia feta amb aquesta ordre, i `zipfile`
# només sap aturar-se al límit de mida amb aquestes dues: amb les altres desplega tot el que troba.
COMPRESSIONS = (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
# El que passa en llegir un zip malmès, tallat, xifrat o preparat per fer fallar qui el llegeix.
ZIP_IL_LEGIBLE = (
    zipfile.BadZipFile,
    zlib.error,
    struct.error,
    EOFError,
    OSError,
    ValueError,
    RuntimeError,
    NotImplementedError,
)
# Segons que s’espera cada resposta del servei.
TEMPS = 30
# Un servei que diu que s’hi han fet massa escriptures seguides (429) no ha fet la que se li demanava. S’espera el
# que diu (`Retry-After`) i es repeteix, fins a INTENTS vegades per escriptura. Una espera més llarga que la finestra
# del límit no és d’aquest servei, i no es fa.
INTENTS = 5
ESPERA_MAXIMA = serveix.LIMIT_ESCRIPTURES[1]
# El màxim que es llegeix d’una resposta. L’estat de les carpetes és un JSON en ASCII: cada octet d’un fitxer hi
# pot ocupar fins a sis caràcters.
MAXIM_RESPOSTA = (len(RUTES) * 6 + 1) * serveix.LIMIT
US = f"""Com es fa servir:

  python portal/copia.py desa --origen <adreça o carpeta> --sortida <fitxer.zip>
      Desa totes les carpetes de l’expedient en un fitxer nou.
  python portal/copia.py comprova <fitxer.zip>
      Diu si una còpia és correcta. No toca res.
  python portal/copia.py restaura --copia <fitxer.zip> --desti <adreça o carpeta> [--substitueix]
      Deixa l’expedient exactament com diu la còpia. Si ja n’hi ha un, cal --substitueix: el que hi ha es perd.

L’adreça és la del servei i res més (https://exemple.cat); la carpeta, la de dades d’un servidor aturat.
L’usuari i la contrasenya, si el servei en demana, es posen a les variables d’entorn {serveix.USUARI} i
{serveix.CONTRASENYA}: mai a l’ordre ni dins de l’adreça."""


class ErrorCopia(Exception):
    """La còpia no és correcta o l’operació ha fallat: l’ordre acaba amb 1. El text és el que es diu a qui l’executa."""


class ErrorUs(Exception):
    """L’ordre està mal escrita o l’entorn no és el que cal: l’ordre acaba amb 2 i diu com es fa servir."""


def empremta(dades: bytes) -> str:
    return hashlib.sha256(dades).hexdigest()


def quants(nombre: int) -> str:
    return {0: 'cap fitxer', 1: '1 fitxer'}.get(nombre, f'{nombre} fitxers')


def mostra(nom: object) -> str:
    """Un nom que ve de dins d’una còpia o d’un servei, per escriure’l: curt i sense res que una consola interpreti."""
    return ''.join(lletra if lletra.isprintable() else '?' for lletra in str(nom))[:80]


def valida(ruta: str, dades: bytes) -> bytes:
    """Els octets d’un fitxer de l’expedient, si hi caben (RN-014): text UTF-8 i no més de `serveix.LIMIT` octets."""
    if len(dades) > serveix.LIMIT:
        raise ErrorCopia(f'El fitxer {ruta} {MASSA_GRAN}')
    try:
        dades.decode('utf-8')
    except UnicodeDecodeError as exc:
        raise ErrorCopia(f'El fitxer {ruta} no és text UTF-8, i a l’expedient només hi ha text.') from exc
    return dades


# --- On és l’expedient: una carpeta o un servei -----------------------------------------------------------------------


class Carpeta:
    """Les carpetes de l’expedient en un disc: la carpeta de dades d’un servidor, amb el servidor aturat."""

    def __init__(self, carpeta: Path) -> None:
        self.carpeta, self.nom = carpeta, str(carpeta)
        # Només s’obre per escriure-hi: llegir no hi crea cap carpeta ni hi deixa res.
        self.magatzem: Optional[serveix.Magatzem] = None

    def llegeix(self) -> dict[str, bytes]:
        """Els fitxers de la llista tancada que hi ha, ruta → octets. El que hi hagi de més ni es mira ni es toca."""
        fitxers = {}
        for ruta in RUTES:
            fitxer = self.carpeta / ruta
            if not fitxer.is_file():
                continue
            try:
                with open(fitxer, 'rb') as obert:
                    dades = obert.read(serveix.LIMIT + 1)
            except OSError as exc:
                raise ErrorCopia(f'No s’ha pogut llegir el fitxer {ruta} de {self.nom}.') from exc
            fitxers[ruta] = valida(ruta, dades)
        return fitxers

    def obre(self) -> serveix.Magatzem:
        if self.magatzem is None:
            try:
                self.magatzem = serveix.Magatzem(self.carpeta)
            except serveix.ErrorServidor as exc:
                raise ErrorCopia(f'No es pot escriure a la carpeta {self.nom}.') from exc
        return self.magatzem

    def buida(self) -> None:
        try:
            self.obre().buida()
        except OSError as exc:
            raise ErrorCopia(f'No s’han pogut buidar les carpetes de {self.nom}.') from exc

    def desa(self, ruta: str, dades: bytes) -> None:
        magatzem = self.obre()
        # La mateixa porta que el servidor: fora de la llista tancada no hi ha cap fitxer on escriure.
        fitxer = magatzem.fitxer(serveix.API + ruta)
        if fitxer is None:
            raise ErrorCopia(f'«{mostra(ruta)}» no és cap fitxer de les carpetes de l’expedient.')
        try:
            magatzem.desa(fitxer, dades)
        except OSError as exc:
            raise ErrorCopia(f'No s’ha pogut escriure el fitxer {ruta} a {self.nom}.') from exc


class Servei:
    """L’expedient d’un servei engegat, per la mateixa API que fan servir les pàgines (`serveix.API`).

    Tot el que s’hi escriu passa pels controls del servidor: la llista tancada, l’auditoria i el límit d’escriptures.
    """

    # Com s’espera quan el servei diu que cal esperar. Les proves hi posen el seu rellotge.
    espera = staticmethod(time.sleep)

    def __init__(self, adreca: str, credencial: Optional[bytes]) -> None:
        """`adreca` és `http(s)://servidor[:port]`, sense res més; `credencial`, la de `serveix.credencial`."""
        self.nom = adreca
        parts = urlsplit(adreca)
        self.segur, self.servidor, self.port = parts.scheme == 'https', parts.hostname or '', parts.port
        # Un mateix identificador a totes les peticions: és el que en queda al registre i a l’auditoria del servei.
        self.correlacio = 'copia-' + secrets.token_hex(8)
        self.capcaleres = {serveix.CORRELACIO: self.correlacio}
        if credencial:
            self.capcaleres['Authorization'] = 'Basic ' + credencial.decode('ascii')

    def demana(self, metode: str, ruta: str, cos: Optional[bytes] = None) -> tuple[int, Message, bytes]:
        """Fa una petició i en torna l’estat, les capçaleres i el cos. No segueix cap redirecció."""
        connexio: http.client.HTTPConnection
        if self.segur:
            context = ssl.create_default_context()
            connexio = http.client.HTTPSConnection(self.servidor, self.port, timeout=TEMPS, context=context)
        else:
            connexio = http.client.HTTPConnection(self.servidor, self.port, timeout=TEMPS)
        try:
            connexio.request(metode, ruta, body=cos, headers=self.capcaleres)
            resposta = connexio.getresponse()
            return resposta.status, resposta.headers, resposta.read(MAXIM_RESPOSTA + 1)
        except (OSError, http.client.HTTPException) as exc:
            raise ErrorCopia(
                f'No s’ha pogut parlar amb {self.nom} ({type(exc).__name__}). '
                'Comprova l’adreça i que el servei estigui engegat.'
            ) from exc
        finally:
            connexio.close()

    def motiu(self, que: str, estat: int, capcaleres: Message) -> str:
        """Per què el servei no ha fet el que se li demanava. No repeteix res del que el servei ha escrit."""
        if estat == 401:
            return (
                f'{que}: {self.nom} demana usuari i contrasenya, i a les variables d’entorn {serveix.USUARI} i '
                f'{serveix.CONTRASENYA} no hi són o no són els seus.'
            )
        if estat == 429:
            return f'{que}: {self.nom} diu que s’hi han fet massa peticions seguides des d’aquí (429).'
        codi = capcaleres.get(serveix.CODI_ERROR, '')
        return f'{que}: {self.nom} ha respost {estat}' + (f' ({codi}).' if codi in serveix.ERRORS else '.')

    def llegeix(self) -> dict[str, bytes]:
        """Els fitxers que hi ha a les carpetes del servei, ruta → octets: el que diu `serveix.ESTAT`."""
        estat, capcaleres, cos = self.demana('GET', serveix.ESTAT)
        if estat != 200:
            raise ErrorCopia(self.motiu('No s’ha pogut llegir l’expedient', estat, capcaleres))
        try:
            text = cos.decode('utf-8')
            carpetes = json.loads(text[text.index('{') : text.rindex('}') + 1])
            if carpetes['format'] != serveix.FORMAT_CARPETES:
                raise ValueError(carpetes['format'])
            fitxers = {
                carpeta + '/' + nom: contingut.encode('utf-8')
                for carpeta, noms in carpetes['carpetes'].items()
                for nom, contingut in noms.items()
            }
        except (ValueError, KeyError, TypeError, AttributeError, RecursionError) as exc:
            raise ErrorCopia(
                f'El que respon {self.nom} no és l’expedient d’aquest servei: potser l’adreça és d’un altre lloc, '
                'o el servei no desa l’expedient en carpetes.'
            ) from exc
        de_fora = sorted(set(fitxers) - set(RUTES))
        if de_fora:
            raise ErrorCopia(f'{self.nom} diu que té un fitxer que no és de l’expedient: «{mostra(de_fora[0])}».')
        return {ruta: valida(ruta, fitxers[ruta]) for ruta in sorted(fitxers)}

    def escriu(self, que: str, metode: str, ruta: str, cos: Optional[bytes] = None) -> None:
        """Demana un canvi al servei. Si diu que n’hi ha hagut massa de seguits, espera el que diu i el repeteix."""
        for intent in range(INTENTS + 1):
            estat, capcaleres, _ = self.demana(metode, ruta, cos)
            falta = capcaleres.get('Retry-After', '').strip()
            segons = int(falta) if estat == 429 and falta.isdecimal() and len(falta) < 4 else 0
            if not 0 < segons <= ESPERA_MAXIMA or intent == INTENTS:
                break
            # El que el servei refusa així no s’ha fet ni compta: repetir-ho no escriu res dues vegades.
            print(
                f'{self.nom} demana esperar {segons} segons, perquè s’hi han fet massa canvis seguits. '
                'S’espera i es continua.',
                file=sys.stderr,
            )
            self.espera(segons)
        if estat != 200:
            raise ErrorCopia(self.motiu(que, estat, capcaleres))

    def buida(self) -> None:
        self.escriu('No s’han pogut buidar les carpetes', 'DELETE', serveix.API)

    def desa(self, ruta: str, dades: bytes) -> None:
        self.escriu(f'No s’ha pogut escriure el fitxer {mostra(ruta)}', 'PUT', serveix.API + ruta, dades)


Lloc = Union[Carpeta, Servei]


def lloc_de(valor: str, paper: str, entorn: Mapping[str, str]) -> Lloc:
    """D’on es llegeix o on s’escriu: l’adreça d’un servei o una carpeta que existeix. `ErrorUs` si no és res d’això.

    `paper` diu què és a l’ordre («L’origen», «El destí»). El missatge no repeteix el que s’hi ha escrit: hi podria
    haver una contrasenya.
    """
    if '://' not in valor:
        if not Path(valor).is_dir():
            raise ErrorUs(f'{paper} ha de ser una carpeta que existeixi o l’adreça d’un servei (https://…).')
        return Carpeta(Path(valor))
    try:
        parts = urlsplit(valor)
        # El servidor i, si de cas, el port: ni una pàgina, ni una consulta, ni res més.
        del_servei = (
            parts.scheme in ('http', 'https') and parts.hostname and parts.path in ('', '/') and parts.port != 0
        )
    except ValueError:
        parts, del_servei = urlsplit(''), False
    if '@' in parts.netloc:
        raise ErrorUs(
            f'{paper} és una adreça amb l’usuari o la contrasenya a dins, i no s’admet: es posen a les variables '
            f'd’entorn {serveix.USUARI} i {serveix.CONTRASENYA}.'
        )
    if not del_servei or parts.query or parts.fragment:
        raise ErrorUs(f'{paper} ha de ser l’adreça del servei i res més, com ara https://exemple.cat.')
    try:
        credencial = serveix.credencial(entorn)
    except serveix.ErrorServidor as exc:
        raise ErrorUs(
            f'La credencial de les variables d’entorn {serveix.USUARI} i {serveix.CONTRASENYA} no es pot fer servir: '
            'hi han de ser totes dues, o cap, i l’usuari no pot contenir dos punts.'
        ) from exc
    return Servei(f'{parts.scheme}://{parts.netloc}', credencial)


# --- La còpia: un zip amb un manifest ---------------------------------------------------------------------------------


def empaqueta(fitxers: dict[str, bytes], origen: str) -> bytes:
    """El zip d’una còpia amb aquests fitxers (ruta → octets): el manifest i, després, cada fitxer per ordre de ruta."""
    manifest = {
        'format': FORMAT,
        'creada': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'origen': origen,
        'fitxers': [
            {'ruta': ruta, 'mida': len(dades), 'sha256': empremta(dades)} for ruta, dades in sorted(fitxers.items())
        ],
    }
    memoria = io.BytesIO()
    with zipfile.ZipFile(memoria, 'w', zipfile.ZIP_DEFLATED) as arxiu:
        arxiu.writestr(MANIFEST, (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))
        for ruta, dades in sorted(fitxers.items()):
            arxiu.writestr(DADES + ruta, dades)
    return memoria.getvalue()


def escriu_nou(fitxer: Path, dades: bytes) -> None:
    """Escriu un fitxer que encara no existeix. Si ja n’hi ha un amb aquest nom, no el toca."""
    try:
        # «x»: el crea o falla, sense cap moment entremig en què un altre el pugui posar.
        obert = open(fitxer, 'xb')
    except FileExistsError as exc:
        raise ErrorUs('El fitxer de sortida ja existeix i no s’ha tocat. Tria un altre nom per a la còpia.') from exc
    except OSError as exc:
        raise ErrorCopia('No s’ha pogut crear el fitxer de sortida. No s’ha fet cap còpia.') from exc
    try:
        with obert:
            obert.write(dades)
    except OSError as exc:
        # Mitja còpia no és cap còpia: no se’n deixa res, si es pot.
        with suppress(OSError):
            fitxer.unlink()
        raise ErrorCopia('No s’ha pogut escriure el fitxer de sortida. No s’ha fet cap còpia.') from exc


def llegeix_entrada(arxiu: zipfile.ZipFile, info: zipfile.ZipInfo) -> bytes:
    """Una entrada del zip, llegida a la memòria i mai al disc, i no més enllà del límit de mida d’un fitxer."""
    nom = mostra(info.filename)
    if info.compress_type not in COMPRESSIONS:
        raise ErrorCopia(f'L’entrada «{nom}» està comprimida d’una manera que aquesta ordre no fa servir.')
    try:
        with arxiu.open(info) as oberta:
            dades = oberta.read(serveix.LIMIT + 1)
    except ZIP_IL_LEGIBLE as exc:
        raise ErrorCopia(f'L’entrada «{nom}» no es pot llegir: el fitxer de la còpia està malmès.') from exc
    if len(dades) > serveix.LIMIT:
        raise ErrorCopia(f'L’entrada «{nom}» {MASSA_GRAN}')
    return dades


def entrades_de(arxiu: zipfile.ZipFile) -> dict[str, zipfile.ZipInfo]:
    """Les entrades del zip, pel nom. Cap nom no hi pot ser dues vegades: no se sabria quina de les dues val."""
    entrades: dict[str, zipfile.ZipInfo] = {}
    for info in arxiu.infolist():
        if info.filename in entrades:
            raise ErrorCopia(f'L’entrada «{mostra(info.filename)}» hi és més d’una vegada.')
        entrades[info.filename] = info
    return entrades


def ben_dit(fitxer: object) -> bool:
    """Si el manifest diu d’un fitxer el que n’ha de dir, i res més: la ruta, la mida i l’empremta."""
    return (
        isinstance(fitxer, dict)
        and set(fitxer) == CAMPS
        and isinstance(fitxer['ruta'], str)
        # Un nombre enter de veritat: ni cert o fals, ni un text.
        and type(fitxer['mida']) is int
        and fitxer['mida'] >= 0
        and isinstance(fitxer['sha256'], str)
        and EMPREMTA.fullmatch(fitxer['sha256']) is not None
    )


def declarats_a(octets: bytes) -> dict[str, tuple[int, str]]:
    """El que diu el manifest: ruta → (mida, empremta). Cada ruta és de la llista tancada i hi és una sola vegada."""
    try:
        manifest = json.loads(octets.decode('utf-8'))
        format_del_manifest, fitxers = manifest['format'], manifest['fitxers']
    except (ValueError, KeyError, TypeError, RecursionError) as exc:
        raise ErrorCopia(f'El manifest ({MANIFEST}) no es pot llegir.') from exc
    if format_del_manifest != FORMAT:
        raise ErrorCopia(f'El manifest no diu que el format de la còpia sigui {FORMAT}.')
    if not isinstance(fitxers, list) or not all(ben_dit(fitxer) for fitxer in fitxers):
        raise ErrorCopia('El manifest no diu bé la ruta, la mida i l’empremta de cada fitxer.')
    declarats: dict[str, tuple[int, str]] = {}
    for fitxer in fitxers:
        ruta, mida = fitxer['ruta'], fitxer['mida']
        if ruta not in RUTES:
            raise ErrorCopia(f'«{mostra(ruta)}» no és cap fitxer de les carpetes de l’expedient.')
        if ruta in declarats:
            raise ErrorCopia(f'El manifest diu dues vegades el fitxer {ruta}.')
        if mida > serveix.LIMIT:
            raise ErrorCopia(f'El fitxer {ruta} {MASSA_GRAN}')
        declarats[ruta] = (mida, fitxer['sha256'])
    return declarats


def fitxer_declarat(dades: bytes, ruta: str, mida: int, sha256: str) -> bytes:
    """Els octets d’un fitxer de la còpia, si són els que diu el manifest."""
    if len(dades) != mida:
        raise ErrorCopia(f'El fitxer {ruta} fa {len(dades)} octets i el manifest diu que en fa {mida}.')
    if empremta(dades) != sha256:
        raise ErrorCopia(f'El fitxer {ruta} no és el que diu el manifest: l’empremta no coincideix.')
    return valida(ruta, dades)


def llegeix_copia(fitxer: Path) -> dict[str, bytes]:
    """Comprova una còpia sencera i en torna els fitxers, ruta → octets. `ErrorCopia` amb el primer que no hi encaixa.

    No se n’extreu res al disc ni es toca cap destí: és el que fa `comprova` i el primer que fa `restaura`.
    """
    try:
        arxiu = zipfile.ZipFile(fitxer)
    except ZIP_IL_LEGIBLE as exc:
        raise ErrorCopia('El fitxer no és un zip que es pugui llegir.') from exc
    with arxiu:
        entrades = entrades_de(arxiu)
        if MANIFEST not in entrades:
            raise ErrorCopia(f'No hi ha el manifest ({MANIFEST}).')
        declarats = declarats_a(llegeix_entrada(arxiu, entrades[MANIFEST]))
        esperades = {DADES + ruta for ruta in declarats}
        de_mes = sorted(set(entrades) - esperades - {MANIFEST})
        if de_mes:
            raise ErrorCopia(f'Hi ha una entrada que el manifest no diu: «{mostra(de_mes[0])}».')
        falten = sorted(ruta for ruta in declarats if DADES + ruta not in entrades)
        if falten:
            raise ErrorCopia(f'Hi falta el fitxer {falten[0]}, que el manifest diu que hi és.')
        return {
            ruta: fitxer_declarat(llegeix_entrada(arxiu, entrades[DADES + ruta]), ruta, mida, sha256)
            for ruta, (mida, sha256) in declarats.items()
        }


def copia_bona(fitxer: Path) -> dict[str, bytes]:
    """Els fitxers d’una còpia que s’ha comprovat sencera. `ErrorUs` si el fitxer no hi és."""
    if not fitxer.is_file():
        raise ErrorUs('El fitxer de la còpia no existeix.')
    try:
        return llegeix_copia(fitxer)
    except ErrorCopia as exc:
        raise ErrorCopia(f'La còpia no és correcta. {exc}') from exc


# --- Les tres ordres --------------------------------------------------------------------------------------------------


def posa(lloc: Lloc, fitxers: dict[str, bytes]) -> None:
    """Deixa el lloc amb aquests fitxers i cap més, i ho comprova tornant-lo a llegir."""
    lloc.buida()
    for ruta, dades in fitxers.items():
        lloc.desa(ruta, dades)
    if lloc.llegeix() != fitxers:
        raise ErrorCopia(f'Després d’escriure, el que hi ha a {lloc.nom} no és el que s’hi ha posat.')


def torna_enrere(lloc: Lloc, abans: dict[str, bytes]) -> str:
    """Torna a deixar el que hi havia abans de restaurar, i diu com ha anat."""
    try:
        posa(lloc, abans)
        return f'S’ha tornat a deixar el que hi havia: {quants(len(abans))}.'
    except (ErrorCopia, KeyboardInterrupt) as exc:
        motiu = str(exc) or INTERROMPUT
    ara: Optional[dict[str, bytes]] = None
    # Si ni tan sols es pot saber què hi ha, pot ser que hi faltin tots.
    with suppress(ErrorCopia):
        ara = lloc.llegeix()
    if ara == abans:
        return (
            'Tampoc no s’hi ha pogut tornar a escriure el que hi havia, però s’ha comprovat que no hi ha canviat res: '
            f'hi continua havent el mateix que abans de començar ({quants(len(abans))}).'
        )
    falten = [ruta for ruta, dades in abans.items() if ara is None or ara.get(ruta) != dades]
    return (
        f'ATENCIÓ: tampoc no s’ha pogut tornar a deixar el que hi havia. {motiu} '
        f'{lloc.nom} ha quedat a mitges: no és ni el que hi havia ni el que diu la còpia. '
        f'Dels fitxers que hi havia, hi falten o hi són diferents: {", ".join(falten) or "cap"}.'
    )


def desa(args: argparse.Namespace) -> int:
    """Llegeix l’expedient de l’origen i n’escriu la còpia en un fitxer nou."""
    sortida = Path(args.sortida)
    lloc = lloc_de(args.origen, 'L’origen', os.environ)
    try:
        fitxers = lloc.llegeix()
    except ErrorCopia as exc:
        raise ErrorCopia(f'{exc} No s’ha fet cap còpia.') from exc
    escriu_nou(sortida, empaqueta(fitxers, lloc.nom))
    print(f'Còpia desada a {sortida}: {quants(len(fitxers))} de {lloc.nom}.')
    return 0


def comprova(args: argparse.Namespace) -> int:
    """Diu si una còpia és correcta. No toca res."""
    fitxers = copia_bona(Path(args.copia))
    print(f'Còpia correcta: {quants(len(fitxers))}, tots com diu el manifest.')
    return 0


def restaura(args: argparse.Namespace) -> int:
    """Deixa el destí exactament com diu la còpia; si no pot, com estava."""
    lloc = lloc_de(args.desti, 'El destí', os.environ)
    try:
        # Tot el que pot dir que no abans d’escriure res: la còpia sencera i el que hi ha al destí.
        fitxers = copia_bona(Path(args.copia))
        abans = lloc.llegeix()
        if abans and not args.substitueix:
            raise ErrorCopia(
                f'A {lloc.nom} ja hi ha {quants(len(abans))} de l’expedient, i restaurar els substitueix tots: '
                'el que hi ha es perdria. Si és el que vols, repeteix l’ordre amb --substitueix.'
            )
    except ErrorCopia as exc:
        raise ErrorCopia(f'{exc} No s’ha escrit res.') from exc
    try:
        posa(lloc, fitxers)
    except (ErrorCopia, KeyboardInterrupt) as exc:
        # També si qui executa l’ordre la talla (Ctrl-C): mitja restauració no es deixa sense provar de desfer-la.
        motiu = str(exc) or INTERROMPUT
        raise ErrorCopia(f'La restauració ha fallat. {motiu} {torna_enrere(lloc, abans)}') from exc
    print(f'Restauració feta: {quants(len(fitxers))} a {lloc.nom}, i s’ha comprovat que hi són com diu la còpia.')
    if abans:
        print(f'Ha substituït el que hi havia: {quants(len(abans))}.')
    if isinstance(lloc, Servei):
        print(f'Al registre i a l’auditoria del servei, les peticions d’aquesta restauració són {lloc.correlacio}.')
    return 0


class Arguments(argparse.ArgumentParser):
    """Uns arguments que no s’entenen no es repeteixen a la sortida: hi podria haver una adreça amb contrasenya."""

    def error(self, message: str) -> NoReturn:
        raise ErrorUs('L’ordre no s’entén: hi falta alguna cosa, n’hi sobra o no és cap de les tres ordres.')


def arguments() -> Arguments:
    parser = Arguments(description='Desa, comprova i restaura una còpia de l’expedient.')
    ordres = parser.add_subparsers(dest='ordre', required=True)
    ordre = ordres.add_parser('desa', help='Desa totes les carpetes de l’expedient en un fitxer nou.')
    ordre.add_argument('--origen', required=True, help='L’adreça del servei o la carpeta de dades.')
    ordre.add_argument('--sortida', required=True, help='El fitxer de la còpia. No pot existir.')
    ordre.set_defaults(fes=desa)
    ordre = ordres.add_parser('comprova', help='Diu si una còpia és correcta. No toca res.')
    ordre.add_argument('copia', help='El fitxer de la còpia.')
    ordre.set_defaults(fes=comprova)
    ordre = ordres.add_parser('restaura', help='Deixa l’expedient exactament com diu una còpia.')
    ordre.add_argument('--copia', required=True, help='El fitxer de la còpia.')
    ordre.add_argument('--desti', required=True, help='L’adreça del servei o la carpeta de dades.')
    ordre.add_argument('--substitueix', action='store_true', help='Substitueix l’expedient que hi hagi al destí.')
    ordre.set_defaults(fes=restaura)
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    if isinstance(sys.stdout, io.TextIOWrapper):
        # Una consola que no sap escriure un caràcter l’ha de substituir, no fer fallar una ordre que ha anat bé.
        sys.stdout.reconfigure(errors='replace')
    try:
        args = arguments().parse_args(argv)
        return args.fes(args)
    except ErrorUs as exc:
        print(f'{exc}\n\n{US}', file=sys.stderr)
        return 2
    except ErrorCopia as exc:
        print(exc, file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
