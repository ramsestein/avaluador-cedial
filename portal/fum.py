"""Prova de fum d’un desplegament: mira des de fora si l’aplicació desplegada respon com ha de respondre (RF-031).

Ús, des de l’arrel del projecte:

    python portal/fum.py https://adreça-del-servei                         # només llegeix
    python portal/fum.py https://adreça-del-servei --escriu                # a més, desa, llegeix i treu un fitxer
    python portal/fum.py https://adreça-del-servei --exigeix-moduls 20     # falla si no hi ha tots els resultats

Si el servei demana usuari i contrasenya, es posen a les variables d’entorn `CEDIAL_USUARI` i `CEDIAL_CONTRASENYA`,
les dues o cap. No es poden escriure a la línia d’ordres ni dins de l’adreça, i no surten mai a la pantalla
(amenaça A-26). Només s’envien a un servei que les ha demanades.

Escriu una línia per comprovació, amb `BÉ`, `AVÍS`, `OMESA` o `FALLA` i el motiu. Acaba amb 0 si no en falla cap,
amb 1 si en falla alguna i amb 2 si els arguments o les variables no són correctes. Les comprovacions (`NOMS`):

1. Salut: `SALUT` respon 200 «ok», sense credencial.
2. Accés: avisa, i no falla, si el servei respon sense demanar credencial o si l’adreça no és https ni local.
3. Pàgina principal: arriba amb 200 i és HTML.
4. Capçaleres de seguretat: hi ha les de `SEGURETAT`, amb el valor que hi posa el servidor.
5. Carpetes de l’expedient: `ESTAT` porta el format `FORMAT_CARPETES`.
6. Fitxers del motor: cada un arriba amb el seu tipus exacte (`fitxers_del_motor`).
7. Mòduls avaluats: quants dels vint (M00–M19) tenen resultat (KPI-01). Amb `--exigeix-moduls N`, falla si són menys.
8. Cicle desa–llegeix–treu: només amb `--escriu`.
9. Mètriques: `METRIQUES` respon i diu quina versió i quin entorn hi ha.

No destrueix l’expedient compartit (amenaça A-20). Sense `--escriu` només llegeix. Amb `--escriu` fa servir un sol
fitxer, `FITXER_DE_PROVA`, i només si no hi és: si hi és, és d’algú que fa servir l’aplicació, la comprovació
s’omet i no es toca. En acabar, vagi com vagi, treu el que hi ha desat, si encara és el que hi ha desat aquesta
prova; si no ho pot fer, ho diu.

No avalua cap mòdul: el motor s’executa al navegador (RN-015). Que els dinou mòduls tinguin resultat vol dir que
algú ha premut abans «Avalua tots els mòduls que tenen entrada» a la pàgina de l’expedient.

Cada petició porta un `X-Correlation-ID` propi, `fum-<prova>-<número>`: la primera línia diu el de la prova, que és
el que es busca al registre del servei. Cap petició dura més de `TEMPS_PETICIO` segons, i cap redirecció se segueix.
"""

import argparse
import http.client
import ipaddress
import json
import os
import re
import secrets
import socket
import ssl
import sys
import time
from collections.abc import Iterator, Mapping
from pathlib import Path
from typing import NamedTuple, NoReturn, Optional, TextIO
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from portal import construeix, obte_pyodide, serveix  # noqa: E402

BE, AVIS, OMESA, FALLA = 'BÉ', 'AVÍS', 'OMESA', 'FALLA'
# Les comprovacions, en l’ordre en què es fan i es diuen.
NOMS = (
    'Salut',
    'Accés',
    'Pàgina principal',
    'Capçaleres de seguretat',
    'Carpetes de l’expedient',
    'Fitxers del motor',
    'Mòduls avaluats',
    'Cicle desa–llegeix–treu',
    'Mètriques',
)
# Segons que pot durar una petició, des que es connecta fins que ha arribat tota la resposta.
TEMPS_PETICIO: float = 30
# L’únic fitxer que la prova escriu, i només si no hi és.
FITXER_DE_PROVA = 'formulari/pendent-de-revisio.txt'
# Segons que, com a molt, s’espera per tornar a provar de treure’l si el fre d’escriptures ho ha refusat.
ESPERA_MAXIMA = serveix.LIMIT_ESCRIPTURES[1]
# Les capçaleres que protegeixen qui obre les pàgines. Han d’arribar amb el valor de `serveix.CAPCALERES`.
SEGURETAT = ('Content-Security-Policy', 'X-Content-Type-Options', 'X-Frame-Options', 'Referrer-Policy')
# On publica el constructor el manifest del motor i l’intèrpret (`construeix.lloc_motor`).
MANIFEST, INTERPRET = 'motor/paquet.json', 'motor/pyodide/'
# El nom o el número d’un ordinador a l’adreça: lletres, xifres, punts i guions, i dos punts als números llargs.
NOM = re.compile(r'[a-z0-9._:-]+')
# Com comença el que respon `serveix.ESTAT` (`Magatzem.estat`).
INICI_ESTAT = 'window.CEDIAL_DADES = '
# La mostra de les mètriques que diu què respon, i les seves etiquetes.
INFO = re.compile(r'^cedial_info\{([^}\n]*)\} 1(?:\.0+)?$', re.M)
ETIQUETA = re.compile(r'([a-z_]+)="([A-Za-z0-9.+_-]*)"')
US = (
    'Ús: python portal/fum.py <adreça> [--escriu] [--exigeix-moduls N]\n'
    'Per exemple: python portal/fum.py https://nom-del-servei'
)
NO_HI_ENTRA = 'no s’ha pogut mirar: no s’ha pogut entrar al servei.'
# Per què no hi ha hagut resposta, dit sense res de dins: ni adreces ni textos del sistema. La primera que encaixa.
SENSE_RESPOSTA = (
    (serveix.TEMPS_ESGOTAT, 'no ha respost a temps'),
    (http.client.IncompleteRead, 'la resposta no ha arribat sencera'),
    (ssl.SSLCertVerificationError, 'el certificat de la connexió segura (https) no és vàlid'),
    (ssl.SSLError, 'la connexió segura (https) no s’ha pogut establir'),
    (socket.gaierror, 'no es troba cap servei amb aquest nom'),
    (ConnectionRefusedError, 'no hi ha cap servei que escolti en aquesta adreça'),
)


class ErrorFum(Exception):
    """Els arguments o les variables d’entorn no són correctes. El text no repeteix mai el que s’ha escrit."""


class Adreca(NamedTuple):
    esquema: str
    nom: str
    port: Optional[int]

    def text(self) -> str:
        """L’adreça per escriure-la: l’esquema, el nom i el port, i res més."""
        nom = f'[{self.nom}]' if ':' in self.nom else self.nom
        return f'{self.esquema}://{nom}' + (f':{self.port}' if self.port else '')


class Resposta(NamedTuple):
    # 0 si no n’hi ha hagut cap; llavors `error` en diu el motiu.
    estat: int
    capcaleres: http.client.HTTPMessage
    cos: bytes
    error: str = ''


class Resultat(NamedTuple):
    estat: str
    nom: str
    motiu: str


def adreca_de(text: str) -> Adreca:
    """L’adreça del servei, si només és això: http o https, un nom i, si de cas, un port.

    `ErrorFum` si porta res més. L’error no repeteix l’adreça: hi podria haver una contrasenya.
    """
    try:
        parts = urlsplit(text.strip())
        port = parts.port
    except ValueError:
        raise ErrorFum('L’adreça no es pot llegir.') from None
    if '@' in parts.netloc:
        raise ErrorFum(
            'L’adreça no pot portar usuari ni contrasenya: es posen a les variables '
            f'{serveix.USUARI} i {serveix.CONTRASENYA}.'
        )
    nom = parts.hostname or ''
    sobra = parts.path not in ('', '/') or parts.query or parts.fragment
    if parts.scheme not in ('http', 'https') or not NOM.fullmatch(nom) or sobra:
        raise ErrorFum('L’adreça ha de ser la del servei i res més, com ara https://nom-del-servei.')
    return Adreca(parts.scheme, nom, port)


def es_local(nom: str) -> bool:
    """Si el nom és d’aquest mateix ordinador: el que s’hi envia no surt a cap xarxa."""
    if nom == 'localhost' or nom.endswith('.localhost'):
        return True
    try:
        return ipaddress.ip_address(nom).is_loopback
    except ValueError:
        return False


def credencial_de(entorn: Mapping[str, str]) -> Optional[bytes]:
    """La credencial de les variables d’entorn, com l’envia un navegador, o None si no n’hi ha cap."""
    if bool(entorn.get(serveix.USUARI)) != bool(entorn.get(serveix.CONTRASENYA)):
        raise ErrorFum(
            f'Per entrar al servei calen les dues variables, {serveix.USUARI} i {serveix.CONTRASENYA}, '
            'i només n’hi ha una.'
        )
    try:
        return serveix.credencial(entorn)
    except serveix.ErrorServidor as exc:
        raise ErrorFum(str(exc)) from None


def moduls_exigits(text: Optional[str]) -> Optional[int]:
    """Quants mòduls han de tenir resultat perquè la prova passi, o None si no se n’exigeix cap."""
    if text is None:
        return None
    if not re.fullmatch(r'[0-9]{1,2}', text) or int(text) > len(serveix.MODULS):
        raise ErrorFum(f'--exigeix-moduls ha de ser un número de 0 a {len(serveix.MODULS)}.')
    return int(text)


def net(text: str) -> str:
    """El començament d’un text que ve del servei, només amb lletres i signes que es poden escriure a tot arreu."""
    return re.sub(r'[^\x20-\x7e]', '?', text)[:80]


def tipus_de(resposta: Resposta) -> str:
    """El tipus amb què arriba una resposta, escrit com l’escriu el servidor: en minúscules i amb «; »."""
    return re.sub(r'\s*;\s*', '; ', resposta.capcaleres.get('Content-Type', '').strip().lower())


def que_diu(resposta: Resposta) -> str:
    """El que ha respost el servei, per dir-ho en una línia: l’estat i, si n’hi ha, el codi de l’error."""
    if not resposta.estat:
        return resposta.error
    codi = net(resposta.capcaleres.get(serveix.CODI_ERROR, ''))
    text = f'respon {resposta.estat}' + (f' ({codi})' if codi else '')
    if 300 <= resposta.estat < 400:
        text += ' i envia a una altra adreça, que la prova no segueix'
    return text


def falla(nom: str, resposta: Resposta, esperat: str) -> Resultat:
    """La comprovació falla per una resposta que no és l’esperada, o perquè no n’hi ha hagut."""
    motiu = que_diu(resposta) + (f'; {esperat}' if resposta.estat else '')
    return Resultat(FALLA, nom, motiu + '.')


class Servei:
    """El servei que es prova. Cada petició obre la seva connexió, porta el seu identificador i té un temps màxim."""

    def __init__(self, adreca: Adreca, clau: Optional[bytes] = None) -> None:
        self.adreca, self.clau = adreca, clau
        self.identificador = 'fum-' + secrets.token_hex(6)
        self.fetes = 0
        # La credencial només s’envia quan el servei l’ha demanada i l’ha acceptada (`entra`).
        self.hi_entra = False

    def connexio(self) -> http.client.HTTPConnection:
        if self.adreca.esquema == 'https':
            return http.client.HTTPSConnection(
                self.adreca.nom, self.adreca.port, timeout=TEMPS_PETICIO, context=ssl.create_default_context()
            )
        return http.client.HTTPConnection(self.adreca.nom, self.adreca.port, timeout=TEMPS_PETICIO)

    def demana(self, metode: str, ruta: str, cos: Optional[bytes] = None, amb_clau: Optional[bool] = None) -> Resposta:
        """Fa una petició i en torna la resposta. Si no n’hi ha, la resposta té l’estat 0 i en diu el motiu.

        Sense dir res, la credencial hi va si el servei l’ha demanada. No segueix cap redirecció: la credencial
        no pot acabar en una altra adreça.
        """
        self.fetes += 1
        capcaleres = {serveix.CORRELACIO: '%s-%02d' % (self.identificador, self.fetes), 'User-Agent': 'cedial-fum'}
        if self.clau and (self.hi_entra if amb_clau is None else amb_clau):
            capcaleres['Authorization'] = 'Basic ' + self.clau.decode('ascii')
        termini = time.monotonic() + TEMPS_PETICIO
        connexio = self.connexio()
        try:
            connexio.connect()
            # El temps que li queda a la petició es posa a l’endoll abans de cada espera. Es guarda perquè, si el
            # servei tanca la connexió en respondre, `connexio` ja no el té: se’l queda la resposta.
            endoll = connexio.sock
            connexio.request(metode, ruta, body=cos, headers=capcaleres)
            endoll.settimeout(temps_fins(termini))
            with connexio.getresponse() as resposta:
                trossos: list[bytes] = []
                # Mentre la resposta no s’ha acabat de llegir, l’endoll és obert. Es llegeix el que va arribant
                # (`read1`): esperar un tros sencer deixaria passar el termini a un servei que respon a poc a poc.
                while not resposta.isclosed():
                    endoll.settimeout(temps_fins(termini))
                    tros = resposta.read1(65536)
                    if not tros:
                        break
                    trossos.append(tros)
                if resposta.length:
                    raise http.client.IncompleteRead(b'')
                return Resposta(resposta.status, resposta.headers, b''.join(trossos))
        except (OSError, http.client.HTTPException) as exc:
            return Resposta(0, http.client.HTTPMessage(), b'', motiu_de(exc))
        finally:
            connexio.close()


def temps_fins(termini: float) -> float:
    """Els segons que li queden a una petició. `TimeoutError` si ja no n’hi queda cap."""
    resta = termini - time.monotonic()
    if resta <= 0:
        raise TimeoutError
    return resta


def motiu_de(exc: Exception) -> str:
    """Per què no hi ha hagut resposta, per dir-ho a qui fa la prova."""
    for mena, motiu in SENSE_RESPOSTA:
        if isinstance(exc, mena):
            return motiu
    return f'la connexió ha fallat ({type(exc).__name__})'


def salut(resposta: Resposta) -> Resultat:
    """1. El servei diu que està bé: 200 «ok». Un 503 vol dir que no pot desar l’expedient (`SAL-503`)."""
    if resposta.estat == 200 and resposta.cos.strip() == b'ok':
        return Resultat(BE, NOMS[0], 'el servei respon «ok».')
    if resposta.estat == 503:
        return Resultat(FALLA, NOMS[0], f'el servei diu que no pot desar l’expedient: {que_diu(resposta)}.')
    return falla(NOMS[0], resposta, 'hauria de respondre 200 «ok»')


def entra(servei: Servei) -> tuple[Resultat, Resposta, bool]:
    """2. Mira si el servei demana credencial i hi entra amb la de les variables, si n’hi ha.

    Torna la comprovació de l’accés, el que ha respost la portada i si s’ha pogut entrar al servei.
    """
    segura = servei.adreca.esquema == 'https' or es_local(servei.adreca.nom)
    portada = servei.demana('GET', '/', amb_clau=False)
    if portada.estat != 401:
        return acces_obert(portada, segura), portada, bool(portada.estat)
    variables = f'les variables {serveix.USUARI} i {serveix.CONTRASENYA}'
    if servei.clau is None:
        motiu = f'el servei demana usuari i contrasenya, i no són a {variables}.'
        return Resultat(FALLA, NOMS[1], motiu), portada, False
    portada = servei.demana('GET', '/', amb_clau=True)
    if portada.estat == 401:
        return (
            Resultat(FALLA, NOMS[1], f'el servei no accepta l’usuari i la contrasenya de {variables}.'),
            portada,
            False,
        )
    if portada.estat in (0, 429):
        return falla(NOMS[1], portada, 'no s’ha pogut entrar'), portada, False
    servei.hi_entra = True
    motiu = 'el servei demana usuari i contrasenya, i els de les variables hi entren'
    if segura:
        return Resultat(BE, NOMS[1], motiu + '.'), portada, True
    return Resultat(AVIS, NOMS[1], motiu + '; però l’adreça no és https, i hi viatgen sense xifrar.'), portada, True


def acces_obert(portada: Resposta, segura: bool) -> Resultat:
    """L’accés a un servei que no ha demanat cap credencial."""
    if portada.estat != 200:
        return falla(NOMS[1], portada, 'no es pot saber si demana usuari i contrasenya')
    motiu = 'el servei respon sense demanar usuari ni contrasenya: hi pot entrar qualsevol que en tingui l’adreça'
    if not segura:
        motiu += '; a més, l’adreça no és https i tot hi viatja sense xifrar'
    return Resultat(AVIS, NOMS[1], motiu + '.')


def pagina(portada: Resposta) -> Resultat:
    """3. La pàgina principal arriba, i arriba com a HTML."""
    if portada.estat != 200:
        return falla(NOMS[2], portada, 'hauria de respondre 200')
    if tipus_de(portada) != serveix.TIPUS['.html'] or not portada.cos:
        return Resultat(FALLA, NOMS[2], f'no arriba com una pàgina HTML (arriba com a «{net(tipus_de(portada))}»).')
    return Resultat(BE, NOMS[2], 'arriba, i és una pàgina HTML.')


def seguretat(resposta: Resposta) -> Resultat:
    """4. La resposta porta les capçaleres de seguretat, amb el valor que hi posa el servidor."""
    dolentes = []
    for nom in SEGURETAT:
        valors = [valor.strip() for valor in resposta.capcaleres.get_all(nom) or []]
        if not valors:
            dolentes.append(f'falta {nom}')
        elif serveix.CAPCALERES[nom] not in valors:
            dolentes.append(f'{nom} no té el valor que hi posa el servidor')
    if dolentes:
        return Resultat(FALLA, NOMS[3], '; '.join(dolentes) + '.')
    return Resultat(BE, NOMS[3], f'hi són totes {len(SEGURETAT)}.')


def carpetes_de(cos: bytes) -> Optional[dict]:
    """Les carpetes que porta l’estat de l’expedient, o None si no és l’estat o és d’un altre format."""
    try:
        text = cos.decode('utf-8').strip()
        if not (text.startswith(INICI_ESTAT) and text.endswith(';')):
            return None
        estat = json.loads(text[len(INICI_ESTAT) : -1])
    except ValueError:
        return None
    correcte = isinstance(estat, dict) and estat.get('format') == serveix.FORMAT_CARPETES
    return estat['carpetes'] if correcte and isinstance(estat.get('carpetes'), dict) else None


def carpetes(servei: Servei) -> tuple[Resultat, Optional[dict]]:
    """5. El servei desa l’expedient en carpetes, amb el format que esperen les pàgines. Torna també les carpetes."""
    resposta = servei.demana('GET', serveix.ESTAT)
    if resposta.estat != 200:
        return falla(NOMS[4], resposta, 'hauria de respondre 200'), None
    if tipus_de(resposta) != serveix.TIPUS['.js']:
        motiu = f'{serveix.ESTAT} arriba com a «{net(tipus_de(resposta))}» i hauria de ser «{serveix.TIPUS[".js"]}».'
        return Resultat(FALLA, NOMS[4], motiu), None
    trobades = carpetes_de(resposta.cos)
    if trobades is None:
        motiu = (
            f'{serveix.ESTAT} no porta el format {serveix.FORMAT_CARPETES}: aquest servei no desa l’expedient en '
            'carpetes, o és d’una altra versió.'
        )
        return Resultat(FALLA, NOMS[4], motiu), None
    motiu = f'el servei desa l’expedient en carpetes (format {serveix.FORMAT_CARPETES}).'
    return Resultat(BE, NOMS[4], motiu), trobades


def fitxers_del_motor() -> list[str]:
    """Els fitxers sense els quals el motor no s’executa al navegador: les seves pàgines, el manifest i l’intèrpret."""
    interpret = [INTERPRET + fitxer['ruta'] for fitxer in obte_pyodide.carrega_lock()['fitxers']]
    return [*construeix.MOTOR_PAGINA, MANIFEST, *interpret]


def motor(servei: Servei) -> Resultat:
    """6. Cada fitxer del motor hi és i arriba amb el seu tipus exacte: si no, el navegador no el carrega.

    Es demanen les capçaleres i no el fitxer (`HEAD`): l’intèrpret fa uns quants megaoctets.
    """
    fitxers, dolents = fitxers_del_motor(), []
    for rel in fitxers:
        resposta = servei.demana('HEAD', '/' + rel)
        esperat = serveix.TIPUS[Path(rel).suffix]
        if resposta.estat != 200:
            dolents.append(f'{rel}: {que_diu(resposta)}')
        elif tipus_de(resposta) != esperat:
            dolents.append(f'{rel} arriba com a «{net(tipus_de(resposta))}» i hauria de ser «{esperat}»')
    if dolents:
        mes = f'; i {len(dolents) - 3} més' if len(dolents) > 3 else ''
        return Resultat(FALLA, NOMS[5], '; '.join(dolents[:3]) + mes + '.')
    return Resultat(BE, NOMS[5], f'hi són tots {len(fitxers)}, cada un amb el seu tipus.')


def moduls(trobades: Optional[dict], exigits: Optional[int]) -> Resultat:
    """7. Quants mòduls tenen resultat (KPI-01). Només falla si se n’exigien més."""
    if trobades is None:
        motiu = 'no es poden comptar: les carpetes de l’expedient no han respost bé'
        if exigits is None:
            return Resultat(OMESA, NOMS[6], motiu + '.')
        return Resultat(FALLA, NOMS[6], f'{motiu}, i se n’exigien {exigits}.')
    amb_resultat = sum(
        isinstance(trobades.get(modul), dict) and 'resultat.json' in trobades[modul] for modul in serveix.MODULS
    )
    motiu = f'{amb_resultat} de {len(serveix.MODULS)} mòduls tenen resultat'
    if exigits is not None and amb_resultat < exigits:
        motiu += (
            f', i se n’exigien {exigits}. El motor s’executa al navegador: cal prémer «Avalua tots els mòduls que '
            'tenen entrada» a la pàgina de l’expedient'
        )
        return Resultat(FALLA, NOMS[6], motiu + '.')
    return Resultat(BE, NOMS[6], motiu + '.')


def desa_i_llegeix(servei: Servei, ruta: str, text: bytes) -> Optional[str]:
    """Desa el fitxer de prova i el torna a llegir. Torna None si ha anat bé, o què ha fallat."""
    desat = servei.demana('PUT', ruta, text)
    if desat.estat != 200:
        return f'no s’ha pogut desar {FITXER_DE_PROVA}: {que_diu(desat)}'
    llegit = servei.demana('GET', ruta)
    if llegit.estat == 200 and llegit.cos == text:
        return None
    if llegit.estat not in (200, 404):
        return f'{FITXER_DE_PROVA} s’ha desat, però no s’ha pogut llegir: {que_diu(llegit)}'
    # Aquest fitxer és també l’avís de «formulari nou» de l’aplicació: el revisor el treu quan carrega un formulari.
    que = 'ja no hi era' if llegit.estat == 404 else 'no hi havia el que s’hi havia desat'
    return (
        f'{FITXER_DE_PROVA} s’ha desat, però en llegir-lo {que}: algú que fa servir l’aplicació l’ha tocat alhora. '
        'Torna a fer la prova'
    )


def ja_no_hi_es(resposta: Resposta, text: bytes) -> bool:
    """Si el fitxer de prova no hi és, o el que hi ha ja no és el que hi ha desat aquesta prova."""
    return resposta.estat == 404 or (resposta.estat == 200 and resposta.cos != text)


def treu(servei: Servei, ruta: str, text: bytes) -> Optional[str]:
    """Treu el fitxer de prova, si encara és el que ha desat aquesta prova. Torna None, o per què pot haver quedat.

    Un fitxer amb un altre contingut ja no és de la prova: és d’algú que fa servir l’aplicació, i no es toca.
    """
    hi_ha = servei.demana('GET', ruta)
    if ja_no_hi_es(hi_ha, text):
        return None
    if hi_ha.estat != 200:
        return f'no s’ha pogut saber si hi ha quedat: {que_diu(hi_ha)}'
    tret = servei.demana('DELETE', ruta)
    if tret.estat == 429:
        # El fre d’escriptures diu quant cal esperar. S’espera i es torna a provar, un sol cop.
        espera = tret.capcaleres.get('Retry-After', '')
        time.sleep(min(int(espera), ESPERA_MAXIMA) if re.fullmatch(r'[0-9]{1,4}', espera) else 1)
        tret = servei.demana('DELETE', ruta)
    queda = servei.demana('GET', ruta)
    if ja_no_hi_es(queda, text):
        return None
    if tret.estat != 200:
        return f'no s’ha pogut treure: {que_diu(tret)}'
    return f'no s’ha pogut comprovar que ja no hi és: {que_diu(queda)}'


def cicle(servei: Servei) -> Resultat:
    """8. Desa un fitxer de prova, el llegeix i el treu. No el toca si ja hi és, i no en deixa res en acabar."""
    nom, ruta = NOMS[7], serveix.API + FITXER_DE_PROVA
    abans = servei.demana('GET', ruta)
    if abans.estat == 200:
        d_algu = f'{FITXER_DE_PROVA} ja hi és i és d’algú que fa servir l’aplicació'
        return Resultat(OMESA, nom, d_algu + ': no es toca, i no s’ha provat d’escriure.')
    if abans.estat != 404:
        return falla(nom, abans, f'no es pot saber si {FITXER_DE_PROVA} hi és, i no s’hi ha escrit res')
    text = f'Prova de fum {servei.identificador}: aquest fitxer es treu tot sol.\n'.encode('utf-8')
    motiu = queda = None
    try:
        motiu = desa_i_llegeix(servei, ruta, text)
    finally:
        # Passi el que passi, també si la prova s’interromp: el que s’hi ha desat no s’hi queda.
        queda = treu(servei, ruta, text)
    if queda:
        avis = f'ATENCIÓ: {FITXER_DE_PROVA} pot haver quedat a l’expedient i cal treure’l a mà; {queda}.'
        return Resultat(FALLA, nom, (motiu + '. ' if motiu else '') + avis)
    if motiu:
        return Resultat(FALLA, nom, motiu + '. No ha quedat a l’expedient res que sigui de la prova.')
    return Resultat(
        BE, nom, f'{FITXER_DE_PROVA} s’ha desat, s’ha llegit igual i s’ha tret: l’expedient queda com estava.'
    )


def metriques(servei: Servei) -> Resultat:
    """9. Les mètriques responen i diuen quina versió i quin entorn hi ha."""
    resposta = servei.demana('GET', serveix.METRIQUES)
    if resposta.estat != 200:
        return falla(NOMS[8], resposta, 'hauria de respondre 200')
    info = INFO.search(resposta.cos.decode('utf-8', 'replace'))
    etiquetes = dict(ETIQUETA.findall(info.group(1))) if info else {}
    if 'versio' not in etiquetes or 'entorn' not in etiquetes:
        motiu = 'responen, però hi falta cedial_info: no diuen quina versió ni quin entorn hi ha.'
        return Resultat(FALLA, NOMS[8], motiu)
    versio, entorn = (etiquetes[nom] or 'sense nom' for nom in ('versio', 'entorn'))
    return Resultat(BE, NOMS[8], f'respon la versió {versio}, a l’entorn {entorn}.')


def comprovacions(servei: Servei, escriu: bool = False, exigits: Optional[int] = None) -> Iterator[Resultat]:
    """Fa la prova de fum d’un servei i en va tornant el resultat de cada comprovació, en l’ordre de `NOMS`."""
    resposta = servei.demana('GET', serveix.SALUT, amb_clau=False)
    sa = salut(resposta)
    yield sa
    if not resposta.estat:
        # No hi ha ningú: no cal esperar vuit vegades més per dir el mateix.
        yield from (Resultat(OMESA, nom, 'no s’ha pogut mirar: el servei no respon.') for nom in NOMS[1:])
        return
    acces, portada, dins = entra(servei)
    yield acces
    yield pagina(portada) if dins else Resultat(OMESA, NOMS[2], NO_HI_ENTRA)
    # Les capçaleres de seguretat hi han de ser a totes les respostes, també a la que demana la credencial.
    yield seguretat(portada) if portada.estat else Resultat(OMESA, NOMS[3], NO_HI_ENTRA)
    if not dins:
        yield from (Resultat(OMESA, nom, NO_HI_ENTRA) for nom in NOMS[4:])
        return
    desa, trobades = carpetes(servei)
    yield desa
    yield motor(servei)
    yield moduls(trobades, exigits)
    if not escriu:
        yield Resultat(OMESA, NOMS[7], 'no s’ha demanat: només es fa amb --escriu.')
    elif sa.estat != BE or desa.estat != BE:
        yield Resultat(OMESA, NOMS[7], 'no s’hi ha escrit res: abans han d’anar bé la salut i les carpetes.')
    else:
        yield cicle(servei)
    yield metriques(servei)


def diu(text: str, sortida: Optional[TextIO] = None) -> None:
    """Escriu una línia. Si la consola no sap escriure algun signe, hi posa un interrogant: no s’atura."""
    sortida = sortida or sys.stdout
    try:
        print(text, file=sortida, flush=True)
    except UnicodeEncodeError:
        codificacio = getattr(sortida, 'encoding', None) or 'ascii'
        print(text.encode(codificacio, 'replace').decode(codificacio), file=sortida, flush=True)


class Arguments(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        # El missatge d’argparse repeteix el que s’ha escrit, i hi podria haver una contrasenya: no es mostra.
        raise ErrorFum('Els arguments no són correctes.')


def main(argv: Optional[list[str]] = None) -> int:
    parser = Arguments(
        description='Prova de fum d’un desplegament: comprova que el servei d’una adreça respon com ha de respondre.',
        epilog=f'Si el servei demana credencial, va a les variables {serveix.USUARI} i {serveix.CONTRASENYA}.',
    )
    parser.add_argument('adreca', help='L’adreça del servei i res més: https://nom-del-servei')
    parser.add_argument(
        '--escriu',
        action='store_true',
        help=f'A més, desa, llegeix i treu {FITXER_DE_PROVA}, només si no hi és. Sense això, la prova només llegeix.',
    )
    parser.add_argument(
        '--exigeix-moduls',
        metavar='N',
        help='Falla si tenen resultat menys de N mòduls. Per tenir-los tots cal haver-los avaluat abans al navegador.',
    )
    try:
        args = parser.parse_args(argv)
        adreca, exigits = adreca_de(args.adreca), moduls_exigits(args.exigeix_moduls)
        clau = credencial_de(os.environ)
    except ErrorFum as exc:
        diu(f'{exc}\n{US}', sys.stderr)
        return 2
    servei = Servei(adreca, clau)
    diu(f'Prova de fum de {adreca.text()} · identificador {servei.identificador}')
    fallen = []
    for resultat in comprovacions(servei, args.escriu, exigits):
        diu(f'{resultat.estat:<6}{resultat.nom}: {resultat.motiu}')
        if resultat.estat == FALLA:
            fallen.append(resultat.nom)
    if fallen:
        diu('La prova de fum NO ha passat. Falla: ' + ', '.join(fallen) + '.')
        return 1
    diu('La prova de fum ha passat: no falla cap comprovació.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
