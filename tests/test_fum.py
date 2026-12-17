"""La prova de fum d’un desplegament: una ordre diu, comprovació per comprovació, si el servei respon bé (RF-031).

`python portal/fum.py <adreça>` mira des de fora el que veu qui fa servir l’aplicació: la salut, qui hi pot entrar,
la portada, les capçaleres de seguretat, les carpetes de l’expedient, els fitxers del motor, quants mòduls tenen
resultat i les mètriques; amb `--escriu`, a més, desa, llegeix i treu un fitxer de prova. No avalua cap mòdul: el
motor s’executa al navegador (RN-015).

Es prova de veritat (CA-031): contra el servidor en un port lliure, amb el motor tal com el publica el constructor,
i contra el mateix servidor darrere d’un intermediari que en canvia una sola cosa, per veure que la prova diu quina
és. La credencial de cada prova és nova i no s’escriu enlloc.
"""

import contextlib
import hashlib
import io
import json
import os
import re
import secrets
import socket
import socketserver
import tempfile
import threading
import time
import unittest
from base64 import b64encode
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

from servidor_de_prova import demana, engega, espera, lloc_de_prova

from portal import auditoria, construeix, fum, obte_pyodide, serveix

SALUT, ACCES, PORTADA, SEGURETAT = 'Salut', 'Accés', 'Pàgina principal', 'Capçaleres de seguretat'
CARPETES, MOTOR, MODULS = 'Carpetes de l’expedient', 'Fitxers del motor', 'Mòduls avaluats'
CICLE, METRIQUES = 'Cicle desa–llegeix–treu', 'Mètriques'
# Les comprovacions, en l’ordre en què surten: una línia cada una.
COMPROVACIONS = [SALUT, ACCES, PORTADA, SEGURETAT, CARPETES, MOTOR, MODULS, CICLE, METRIQUES]
LINIA = re.compile(r'^(BÉ|AVÍS|OMESA|FALLA) +([^:]+): (.+)$')
# L’únic fitxer que la prova pot escriure, i la seva adreça.
FITXER = 'formulari/pendent-de-revisio.txt'
PROVA = serveix.API + FITXER
CAPCALERES = ['Content-Security-Policy', 'X-Content-Type-Options', 'X-Frame-Options', 'Referrer-Policy']


def lloc_amb_motor(carpeta):
    """El lloc de prova amb el motor tal com el publica el constructor.

    L’intèrpret és fals: té els noms del de veritat i quatre octets a cada fitxer, perquè la bateria no depèn
    d’haver-lo descarregat.
    """
    lloc_de_prova(carpeta / 'lloc')
    (carpeta / 'interpret').mkdir()
    lock = obte_pyodide.carrega_lock()
    for fitxer in lock['fitxers']:
        contingut = ('prova: ' + fitxer['ruta']).encode('utf-8')
        (carpeta / 'interpret' / fitxer['ruta']).write_bytes(contingut)
        fitxer.update(mida=len(contingut), sha256=hashlib.sha256(contingut).hexdigest())
    for rel, contingut in construeix.lloc_motor('prova', carpeta / 'interpret', lock).items():
        (carpeta / 'lloc' / rel).parent.mkdir(parents=True, exist_ok=True)
        (carpeta / 'lloc' / rel).write_bytes(contingut)
    return serveix.carrega(carpeta / 'lloc')


class Passa(BaseHTTPRequestHandler):
    """Passa cada petició al servei de veritat i n’envia la resposta, amb el que l’intermediari hi canvia."""

    server: 'Intermediari'

    def passa(self):
        mida = self.headers.get('Content-Length')
        cos = self.rfile.read(int(mida)) if mida else None
        capcaleres = {nom: valor for nom, valor in self.headers.items() if nom.lower() != 'host'}
        self.server.vistes.append((self.command, self.path, 'Authorization' in self.headers))
        estat, rebudes, resposta = demana(self.server.desti, self.command, self.path, cos, capcaleres)
        estat, enviades, resposta = self.server.canvia(self.command, self.path, estat, rebudes.items(), resposta)
        self.send_response_only(estat)
        for nom, valor in enviades:
            # La mida és la del que s’envia. D’un HEAD, que no porta cos, se’n conserva la que diu el servei.
            if nom.lower() != 'content-length' or self.command == 'HEAD':
                self.send_header(nom, valor)
        if self.command != 'HEAD':
            self.send_header('Content-Length', str(len(resposta)))
        self.end_headers()
        self.wfile.write(resposta)

    do_GET = do_HEAD = do_PUT = do_DELETE = passa

    def log_message(self, format, *args):
        """L’intermediari no escriu res."""


class Intermediari(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, desti, canvia):
        super().__init__(('127.0.0.1', 0), Passa)
        self.desti, self.canvia = desti, canvia
        # El que ha demanat qui hi ha davant: el mètode, la ruta i si hi anava la credencial.
        self.vistes = []


def intermediari(neteja, desti, canvia):
    """Un servidor davant del servei de veritat, com el que hi posa la plataforma, que en canvia una sola cosa."""
    servidor = Intermediari(desti, canvia)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    neteja(servidor.server_close)
    neteja(servidor.shutdown)
    return servidor


def canvi(ruta=None, metode=None, estat=None, cos=None, treu=(), posa=()):
    """El que l’intermediari canvia de les respostes d’una ruta, o de totes: l’estat, el cos o unes capçaleres."""

    def canvia(metode_rebut, ruta_rebuda, estat_rebut, capcaleres, cos_rebut):
        if (ruta and ruta != ruta_rebuda) or (metode and metode != metode_rebut):
            return estat_rebut, list(capcaleres), cos_rebut
        fora = {nom.lower() for nom in treu} | {nom.lower() for nom, _ in posa}
        capcaleres = [(nom, valor) for nom, valor in capcaleres if nom.lower() not in fora] + list(posa)
        cos_nou = cos(cos_rebut) if callable(cos) else cos_rebut if cos is None else cos
        return estat or estat_rebut, capcaleres, cos_nou

    return canvia


def adreca_sense_servei():
    """Una adreça d’aquest ordinador on no escolta ningú."""
    with socket.socket() as endoll:
        endoll.bind(('127.0.0.1', 0))
        return 'http://127.0.0.1:%d' % endoll.getsockname()[1]


def servei_mut(neteja):
    """Un servei que accepta la connexió i no respon mai."""
    endoll = socket.socket()
    neteja(endoll.close)
    endoll.bind(('127.0.0.1', 0))
    endoll.listen(8)
    return 'http://127.0.0.1:%d' % endoll.getsockname()[1]


class Degota(BaseHTTPRequestHandler):
    """Comença a respondre i no acaba: envia la resposta octet a octet."""

    def do_GET(self):
        self.send_response_only(200)
        self.end_headers()
        with contextlib.suppress(OSError):
            for _ in range(200):
                self.wfile.write(b'.')
                self.wfile.flush()
                threading.Event().wait(0.02)

    def log_message(self, format, *args):
        """No escriu res."""


class SenseXifrar(socketserver.BaseRequestHandler):
    """Respon en clar a qui li parla xifrat: és el que troba qui escriu https on només hi ha http."""

    def handle(self):
        self.request.settimeout(0.2)
        with contextlib.suppress(OSError):
            # Primer es llegeix tot el que envia qui es connecta: si no, la resposta es podria perdre en tancar.
            while self.request.recv(65536):
                pass
        self.request.sendall(b'HTTP/1.0 400 Bad Request\r\n\r\n')


def engega_un_altre(neteja, servidor, esquema='http'):
    """Engega un servidor de prova que no és el servei i en torna l’adreça."""
    servidor.daemon_threads = True
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    neteja(servidor.server_close)
    neteja(servidor.shutdown)
    return '%s://127.0.0.1:%d' % (esquema, servidor.server_address[1])


@contextlib.contextmanager
def variables(entorn):
    """Mentre dura, les variables de la credencial són aquestes i cap més."""
    with mock.patch.dict(os.environ, entorn):
        for nom in {serveix.USUARI, serveix.CONTRASENYA} - set(entorn):
            os.environ.pop(nom, None)
        yield


@contextlib.contextmanager
def nom_de_fora(nom, servidor):
    """Fa que un nom que no és d’aquest ordinador porti al servidor de prova, com faria el servei de noms."""
    de_veritat = socket.create_connection

    def connecta(adreca, *arguments, **opcions):
        if adreca[0] == nom:
            adreca = ('127.0.0.1', servidor.server_address[1])
        return de_veritat(adreca, *arguments, **opcions)

    with mock.patch.object(socket, 'create_connection', connecta):
        yield 'http://%s:%d' % (nom, servidor.server_address[1])


class FumTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        carpeta = tempfile.TemporaryDirectory()
        cls.addClassCleanup(carpeta.cleanup)
        cls.lloc = lloc_amb_motor(Path(carpeta.name))

    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.tmp = Path(carpeta.name)
        self.dades = self.tmp / 'expedient'
        self.registre = io.StringIO()
        # La credencial és nova a cada prova: així, si surt enlloc, es veu.
        self.usuari, self.contrasenya = 'validadora-' + secrets.token_hex(4), secrets.token_urlsafe(18)
        self.entorn = {serveix.USUARI: self.usuari, serveix.CONTRASENYA: self.contrasenya}
        self.clau = {
            'Authorization': 'Basic '
            + b64encode((self.usuari + ':' + self.contrasenya).encode('utf-8')).decode('ascii')
        }

    def servei(self, tancat=True, lloc=None, carpetes=True, dades=None, **opcions):
        """El servei de veritat en un port lliure: amb contrasenya, carpetes, auditoria i un registre que es llegeix."""
        if tancat:
            opcions['credencial'] = serveix.credencial(self.entorn)
        if carpetes:
            opcions['magatzem'] = serveix.Magatzem(dades or self.dades)
            opcions['auditoria'] = auditoria.Auditoria(dades or self.dades)
        registre = serveix.Registre(self.registre, 'proves', 'v-prova', 'DEBUG')
        return engega(self.addCleanup, lloc or self.lloc, registre=registre, **opcions)

    def ordre(self, arguments, entorn=None):
        """Executa l’ordre amb aquestes variables d’entorn: el codi, el que escriu i el que diu pels errors."""
        sortida, errors = io.StringIO(), io.StringIO()
        with variables(entorn or {}), contextlib.redirect_stdout(sortida), contextlib.redirect_stderr(errors):
            codi = fum.main(arguments)
        return codi, sortida.getvalue(), errors.getvalue()

    def prova(self, servidor, *arguments, entorn=None):
        """Executa la prova de fum contra un servidor, o contra una adreça."""
        adreca = servidor if isinstance(servidor, str) else 'http://127.0.0.1:%d' % servidor.server_address[1]
        return self.ordre([adreca, *arguments], entorn)

    def comprovacions(self, sortida):
        """El que diu cada línia de comprovació: nom → (BÉ, AVÍS, OMESA o FALLA; el motiu)."""
        trobades = [LINIA.match(linia) for linia in sortida.splitlines()]
        return {trobada.group(2): (trobada.group(1), trobada.group(3)) for trobada in trobades if trobada}

    def estats(self, sortida):
        return {nom: estat for nom, (estat, _) in self.comprovacions(sortida).items()}

    def assert_nomes_falla(self, sortida, *noms):
        """Fallen aquestes comprovacions i cap altra, i hi són totes."""
        estats = self.estats(sortida)
        self.assertEqual(list(estats), COMPROVACIONS, sortida)
        self.assertEqual([nom for nom, estat in estats.items() if estat == 'FALLA'], list(noms), sortida)
        # L’última línia diu quines fallen, per a qui no llegeix la resta.
        for nom in noms:
            self.assertIn(nom, sortida.splitlines()[-1])

    def expedient(self, dades=None):
        """Tot el que hi ha a les carpetes de l’expedient, amb qualsevol nom: «carpeta/fitxer» → contingut."""
        dades = dades or self.dades
        return {
            fitxer.relative_to(dades).as_posix(): fitxer.read_bytes()
            for carpeta in serveix.CARPETES
            for fitxer in (dades / carpeta).rglob('*')
            if fitxer.is_file()
        }

    def constancies(self, dades=None):
        """El que ha quedat a l’auditoria: cada escriptura i cada intent d’entrada fallit hi deixa un registre."""
        fitxer = auditoria.fitxer_de(dades or self.dades)
        if not fitxer.is_file():
            return []
        registres = [json.loads(linia) for linia in fitxer.read_text(encoding='utf-8').splitlines()]
        return [(registre['accio'], registre['recurs'], registre['resultat']) for registre in registres]

    def peticions(self, sortida):
        """Les peticions d’una prova que el servei ha anotat, quan ja hi són totes: van numerades des de l’1."""
        prova = re.search(r'fum-[0-9a-f]{12}', sortida.splitlines()[0]).group()

        def totes():
            linies = [json.loads(linia) for linia in self.registre.getvalue().splitlines()]
            seves = [linia for linia in linies if 'method' in linia and linia['correlation_id'].startswith(prova)]
            numeros = sorted(int(linia['correlation_id'].rsplit('-', 1)[1]) for linia in seves)
            acabada = any(linia['path'] == serveix.METRIQUES for linia in seves)
            return seves if acabada and numeros == list(range(1, len(seves) + 1)) else None

        peticions = espera(totes)
        self.assertIsNotNone(peticions, self.registre.getvalue())
        return prova, sorted(peticions, key=lambda linia: linia['correlation_id'])

    def omple(self, servidor, fitxers):
        for ruta, text in fitxers.items():
            resposta = demana(servidor, 'PUT', serveix.API + ruta, text.encode('utf-8'), self.clau)
            self.assertEqual(resposta[0], 200, ruta)

    def test_a_healthy_service_passes_every_check(self):
        servidor = self.servei()
        codi, sortida, errors = self.prova(servidor, '--escriu', entorn=self.entorn)
        self.assertEqual((codi, errors), (0, ''), sortida)
        self.assertEqual(self.estats(sortida), dict.fromkeys(COMPROVACIONS, 'BÉ'), sortida)
        # Una línia per comprovació. Al davant, de quina prova es tracta; al final, què n’ha sortit.
        linies = sortida.splitlines()
        self.assertEqual(len(linies), len(COMPROVACIONS) + 2, sortida)
        self.assertIn('http://127.0.0.1:%d' % servidor.server_address[1], linies[0])
        self.assertIn('ha passat', linies[-1])
        self.assertNotIn('NO', linies[-1])
        # Sense contrasenya i sense demanar el cicle d’escriptura tampoc no falla res: ho avisa i diu què no ha fet.
        obert = self.servei(tancat=False, dades=self.tmp / 'un-altre-expedient')
        codi, sortida, errors = self.prova(obert)
        self.assertEqual((codi, errors), (0, ''), sortida)
        self.assertEqual(self.estats(sortida), {**dict.fromkeys(COMPROVACIONS, 'BÉ'), ACCES: 'AVÍS', CICLE: 'OMESA'})

    def test_a_service_that_is_not_healthy_fails_and_says_so(self):
        servidor = self.servei(tancat=False)
        # El que diu l’API quan el servei no pot desar l’expedient: 503 i el codi SAL-503.
        no_desa = canvi(
            serveix.SALUT,
            estat=503,
            cos='El servidor no pot desar l’expedient.\n'.encode('utf-8'),
            posa=[('X-Error-Code', 'SAL-503')],
        )
        codi, sortida, _ = self.prova(intermediari(self.addCleanup, servidor, no_desa), '--escriu')
        self.assertEqual(codi, 1, sortida)
        self.assert_nomes_falla(sortida, SALUT)
        motiu = self.comprovacions(sortida)[SALUT][1]
        self.assertIn('503', motiu)
        self.assertIn('SAL-503', motiu)
        self.assertIn('NO', sortida.splitlines()[-1])
        # Amb la salut malament no s’escriu res al servei, encara que s’hagi demanat.
        self.assertEqual(self.estats(sortida)[CICLE], 'OMESA')
        self.assertEqual((self.constancies(), self.expedient()), ([], {}))
        # Un 200 que no diu «ok» no és el servei: és, per exemple, la pàgina d’un intermediari.
        manteniment = canvi(serveix.SALUT, cos=b'<html>En manteniment</html>')
        codi, sortida, _ = self.prova(intermediari(self.addCleanup, servidor, manteniment))
        self.assertEqual(codi, 1, sortida)
        self.assert_nomes_falla(sortida, SALUT)
        # Un servei que no hi és: falla la salut i la resta no s’ha pogut mirar.
        codi, sortida, errors = self.prova(adreca_sense_servei(), '--escriu')
        self.assertEqual((codi, errors), (1, ''), sortida)
        self.assert_nomes_falla(sortida, SALUT)
        self.assertEqual(self.estats(sortida), {**dict.fromkeys(COMPROVACIONS, 'OMESA'), SALUT: 'FALLA'})
        # Una adreça https on no es parla https: es diu, i no surt cap traça.
        en_clar = socketserver.ThreadingTCPServer(('127.0.0.1', 0), SenseXifrar)
        codi, sortida, errors = self.prova(engega_un_altre(self.addCleanup, en_clar, 'https'))
        self.assertEqual((codi, errors), (1, ''), sortida)
        self.assert_nomes_falla(sortida, SALUT)
        self.assertIn('https', self.comprovacions(sortida)[SALUT][1])
        self.assertNotIn('Traceback', sortida)

    def test_a_missing_security_header_is_named(self):
        servidor = self.servei(tancat=False)
        for capcalera in CAPCALERES:
            with self.subTest(falta=capcalera):
                sense = intermediari(self.addCleanup, servidor, canvi(treu=[capcalera]))
                codi, sortida, _ = self.prova(sense)
                self.assertEqual(codi, 1, sortida)
                self.assert_nomes_falla(sortida, SEGURETAT)
                motiu = self.comprovacions(sortida)[SEGURETAT][1]
                self.assertEqual([nom for nom in CAPCALERES if nom in motiu], [capcalera], motiu)
        # Si en falten dues, es diuen les dues.
        sense = intermediari(self.addCleanup, servidor, canvi(treu=CAPCALERES[1:3]))
        codi, sortida, _ = self.prova(sense)
        motiu = self.comprovacions(sortida)[SEGURETAT][1]
        self.assertEqual((codi, [nom for nom in CAPCALERES if nom in motiu]), (1, CAPCALERES[1:3]), sortida)
        # Una capçalera que hi és però ja no protegeix tampoc no passa.
        oberta = intermediari(self.addCleanup, servidor, canvi(posa=[('X-Frame-Options', 'ALLOWALL')]))
        codi, sortida, _ = self.prova(oberta)
        self.assertEqual(codi, 1, sortida)
        self.assert_nomes_falla(sortida, SEGURETAT)
        self.assertIn('X-Frame-Options', self.comprovacions(sortida)[SEGURETAT][1])

    def test_folders_or_engine_files_served_wrong_fail_the_check(self):
        servidor = self.servei(tancat=False)
        # Les carpetes en un altre format: les pàgines no les farien servir.
        antic = canvi(serveix.ESTAT, cos=lambda cos: cos.replace(b'cedial-carpetes-1.0', b'cedial-carpetes-0.9'))
        codi, sortida, _ = self.prova(intermediari(self.addCleanup, servidor, antic))
        self.assertEqual(codi, 1, sortida)
        self.assert_nomes_falla(sortida, CARPETES)
        self.assertIn('cedial-carpetes-1.0', self.comprovacions(sortida)[CARPETES][1])
        # Sense les carpetes no es pot saber quants mòduls tenen resultat: es diu, i no és una segona fallada.
        self.assertEqual(self.estats(sortida)[MODULS], 'OMESA')
        # Un servei que només serveix el lloc, sense carpetes on desar l’expedient.
        codi, sortida, _ = self.prova(self.servei(tancat=False, carpetes=False))
        self.assertEqual(codi, 1, sortida)
        self.assert_nomes_falla(sortida, CARPETES)
        # Un fitxer del motor amb un altre tipus: el navegador no el carregaria.
        for fitxer, tipus in [
            ('motor/treballador.mjs', 'text/plain; charset=utf-8'),
            ('motor/pyodide/pyodide.asm.wasm', 'application/octet-stream'),
            ('motor/expedient.js', 'text/html; charset=utf-8'),
        ]:
            with self.subTest(fitxer=fitxer):
                mal_servit = canvi('/' + fitxer, posa=[('Content-Type', tipus)])
                codi, sortida, _ = self.prova(intermediari(self.addCleanup, servidor, mal_servit))
                self.assertEqual(codi, 1, sortida)
                self.assert_nomes_falla(sortida, MOTOR)
                motiu = self.comprovacions(sortida)[MOTOR][1]
                self.assertIn(fitxer, motiu)
                self.assertIn(serveix.TIPUS[Path(fitxer).suffix], motiu)
        # El mateix tipus escrit d’una altra manera és el mateix tipus.
        igual = canvi('/motor/executor.mjs', posa=[('Content-Type', 'text/javascript;charset=UTF-8')])
        codi, sortida, _ = self.prova(intermediari(self.addCleanup, servidor, igual))
        self.assertEqual((codi, self.estats(sortida)[MOTOR]), (0, 'BÉ'), sortida)
        # Un lloc sense el motor: hi falten tots els seus fitxers, i se’n diu algun.
        sense_motor = self.servei(
            tancat=False, lloc=lloc_de_prova(self.tmp / 'lloc-sense-motor'), dades=self.tmp / 'sense-motor'
        )
        codi, sortida, _ = self.prova(sense_motor)
        self.assertEqual(codi, 1, sortida)
        self.assert_nomes_falla(sortida, MOTOR)
        self.assertIn('motor/index.html', self.comprovacions(sortida)[MOTOR][1])
        self.assertIn('404', self.comprovacions(sortida)[MOTOR][1])

    def test_it_says_how_many_modules_are_evaluated_and_can_require_them(self):
        servidor = self.servei(tancat=False)
        self.omple(servidor, {modul + '/resultat.json': '{}' for modul in ['M00', 'M05', 'M18']})
        # Una entrada sense resultat no és un mòdul avaluat.
        self.omple(servidor, {'M07/entrada.json': '{}'})
        codi, sortida, _ = self.prova(servidor)
        self.assertEqual((codi, self.estats(sortida)[MODULS]), (0, 'BÉ'), sortida)
        self.assertIn('3 de 20', self.comprovacions(sortida)[MODULS][1])
        codi, sortida, _ = self.prova(servidor, '--exigeix-moduls', '3')
        self.assertEqual((codi, self.estats(sortida)[MODULS]), (0, 'BÉ'), sortida)
        codi, sortida, _ = self.prova(servidor, '--exigeix-moduls', '20')
        self.assertEqual(codi, 1, sortida)
        self.assert_nomes_falla(sortida, MODULS)
        self.assertIn('3 de 20', self.comprovacions(sortida)[MODULS][1])
        # Amb tots els mòduls avaluats (KPI-01), l’exigència es compleix.
        self.omple(servidor, {modul + '/resultat.json': '{}' for modul in serveix.MODULS})
        codi, sortida, _ = self.prova(servidor, '--exigeix-moduls', '20')
        self.assertEqual((codi, self.estats(sortida)[MODULS]), (0, 'BÉ'), sortida)
        self.assertIn('20 de 20', self.comprovacions(sortida)[MODULS][1])
        # Si se n’exigeixen i no es poden comptar, falla: no es pot donar per bo el que no s’ha vist.
        sense = self.servei(tancat=False, carpetes=False)
        codi, sortida, _ = self.prova(sense, '--exigeix-moduls', '1')
        self.assertEqual(codi, 1, sortida)
        self.assert_nomes_falla(sortida, CARPETES, MODULS)

    def test_without_asking_it_writes_nothing(self):
        servidor = self.servei()
        self.omple(servidor, {'formulari/formulari.json': '{"respostes": {}}', 'M05/entrada.json': '{"a": 1}'})
        abans, constancies = self.expedient(), self.constancies()
        codi, sortida, _ = self.prova(servidor, entorn=self.entorn)
        self.assertEqual(codi, 0, sortida)
        # Ho diu: el cicle d’escriptura no s’ha fet perquè no s’ha demanat.
        estat, motiu = self.comprovacions(sortida)[CICLE]
        self.assertEqual(estat, 'OMESA')
        self.assertIn('--escriu', motiu)
        # Només ha llegit: cap petició que canviï res, cap registre nou a l’auditoria i les carpetes, iguals.
        _, peticions = self.peticions(sortida)
        self.assertEqual({peticio['method'] for peticio in peticions}, {'GET', 'HEAD'})
        self.assertEqual((self.expedient(), self.constancies()), (abans, constancies))

    def test_the_write_cycle_leaves_the_folders_as_they_were(self):
        servidor = self.servei()
        self.omple(
            servidor,
            {
                'formulari/formulari.json': '{"respostes": {}}',
                'revisio/revisio.json': '{"fets": []}',
                'M05/entrada.json': '{"a": 1}',
                'M05/resultat.json': '{"estat": "resolt"}',
            },
        )
        abans, constancies = self.expedient(), self.constancies()
        self.assertEqual(len(abans), 4)
        codi, sortida, _ = self.prova(servidor, '--escriu', entorn=self.entorn)
        self.assertEqual((codi, self.estats(sortida)[CICLE]), (0, 'BÉ'), sortida)
        self.assertIn(FITXER, self.comprovacions(sortida)[CICLE][1])
        # L’expedient és el d’abans, octet a octet, i no hi ha quedat res de la prova.
        self.assertEqual(self.expedient(), abans)
        # Ha desat i ha tret un sol fitxer, el seu, i ha quedat dit a l’auditoria amb l’identificador de la prova.
        self.assertEqual(self.constancies()[len(constancies) :], [('desa', FITXER, 'ok'), ('treu', FITXER, 'ok')])
        prova, peticions = self.peticions(sortida)
        canvis = [
            (peticio['method'], peticio['path']) for peticio in peticions if peticio['method'] in ('PUT', 'DELETE')
        ]
        self.assertEqual(canvis, [('PUT', PROVA), ('DELETE', PROVA)])
        # Entre desar-lo i treure’l l’ha llegit, i al final ha comprovat que ja no hi és.
        seves = [(peticio['method'], peticio['status']) for peticio in peticions if peticio['path'] == PROVA]
        self.assertEqual(seves[:3], [('GET', 404), ('PUT', 200), ('GET', 200)])
        self.assertEqual(seves[-2:], [('DELETE', 200), ('GET', 404)])
        registres = auditoria.fitxer_de(self.dades).read_text(encoding='utf-8').splitlines()[-2:]
        self.assertEqual({json.loads(registre)['correlation_id'][: len(prova)] for registre in registres}, {prova})

    def test_the_write_cycle_removes_its_file_whatever_happens(self):
        fitxer = self.dades / FITXER
        servidor = self.servei(tancat=False)
        with self.subTest('la resposta de desar es perd, però el fitxer s’ha desat'):
            perduda = canvi(PROVA, metode='PUT', estat=502, cos=b'')
            codi, sortida, _ = self.prova(intermediari(self.addCleanup, servidor, perduda), '--escriu')
            self.assertEqual(codi, 1, sortida)
            self.assert_nomes_falla(sortida, CICLE)
            self.assertIn('502', self.comprovacions(sortida)[CICLE][1])
            self.assertEqual(self.expedient(), {})
            self.assertEqual(self.constancies()[-2:], [('desa', FITXER, 'ok'), ('treu', FITXER, 'ok')])
        with self.subTest('el servei no deixa desar'):
            with mock.patch.object(serveix.Magatzem, 'desa', side_effect=OSError('disc ple')):
                codi, sortida, _ = self.prova(servidor, '--escriu')
            self.assertEqual(codi, 1, sortida)
            self.assert_nomes_falla(sortida, CICLE)
            self.assertIn('DAD-500', self.comprovacions(sortida)[CICLE][1])
            self.assertEqual(self.expedient(), {})
        with self.subTest('algú altre hi escriu alhora: el fitxer ja no és el de la prova i no es toca'):

            def d_algu_altre(cos):
                fitxer.write_bytes(b'pendent')
                return cos

            codi, sortida, _ = self.prova(
                intermediari(self.addCleanup, servidor, canvi(PROVA, metode='PUT', cos=d_algu_altre)), '--escriu'
            )
            self.assertEqual(codi, 1, sortida)
            self.assert_nomes_falla(sortida, CICLE)
            self.assertEqual(self.expedient(), {FITXER: b'pendent'})
            self.assertNotEqual(self.constancies()[-1][0], 'treu')
            fitxer.unlink()
        with self.subTest('algú el treu alhora, com fa el revisor en carregar un formulari: ho diu, i no hi queda res'):

            def tret_per_algu_altre(cos):
                fitxer.unlink()
                return cos

            codi, sortida, _ = self.prova(
                intermediari(self.addCleanup, servidor, canvi(PROVA, metode='PUT', cos=tret_per_algu_altre)), '--escriu'
            )
            self.assertEqual(codi, 1, sortida)
            self.assert_nomes_falla(sortida, CICLE)
            motiu = self.comprovacions(sortida)[CICLE][1]
            self.assertIn('algú', motiu)
            self.assertIn('torna', motiu.lower())
            self.assertNotIn('ATENCIÓ', motiu)
            self.assertEqual(self.expedient(), {})
        with self.subTest('el servei no deixa treure: la prova diu què hi ha quedat'):
            with mock.patch.object(serveix.Magatzem, 'treu', side_effect=OSError('només lectura')):
                codi, sortida, _ = self.prova(servidor, '--escriu')
            self.assertEqual(codi, 1, sortida)
            self.assert_nomes_falla(sortida, CICLE)
            self.assertIn(FITXER, self.comprovacions(sortida)[CICLE][1])
            self.assertIn('ATENCIÓ', self.comprovacions(sortida)[CICLE][1])
            self.assertEqual(list(self.expedient()), [FITXER])
            fitxer.unlink()
        with self.subTest('el fre d’escriptures refusa treure’l: espera el que diu el servei i ho torna a provar'):
            limits = (serveix.Limit(1, 1), serveix.Limit(*serveix.LIMIT_ENTRADES))
            frenat = self.servei(tancat=False, dades=self.tmp / 'frenat', limits=limits)
            codi, sortida, _ = self.prova(frenat, '--escriu')
            self.assertEqual((codi, self.estats(sortida)[CICLE]), (0, 'BÉ'), sortida)
            self.assertEqual(self.expedient(self.tmp / 'frenat'), {})
            self.assertEqual(self.constancies(self.tmp / 'frenat'), [('desa', FITXER, 'ok'), ('treu', FITXER, 'ok')])

    def test_the_write_cycle_is_skipped_when_its_file_already_exists(self):
        servidor = self.servei()
        self.omple(servidor, {'formulari/formulari.json': '{}', FITXER: 'pendent'})
        abans, constancies = self.expedient(), self.constancies()
        codi, sortida, _ = self.prova(servidor, '--escriu', entorn=self.entorn)
        # No és cap fallada: el fitxer és d’algú que fa servir l’aplicació.
        self.assertEqual(codi, 0, sortida)
        estat, motiu = self.comprovacions(sortida)[CICLE]
        self.assertEqual(estat, 'OMESA')
        self.assertIn(FITXER, motiu)
        # I diu que l’escriptura s’ha quedat sense provar: la prova acaba amb 0 sense haver-la fet.
        self.assertIn('no s’ha provat', motiu)
        self.assertEqual(self.estats(sortida), {**dict.fromkeys(COMPROVACIONS, 'BÉ'), CICLE: 'OMESA'})
        # No l’ha tocat: ni l’ha tornat a desar ni l’ha tret.
        self.assertEqual((self.expedient(), self.constancies()), (abans, constancies))
        self.assertEqual(abans[FITXER], b'pendent')
        _, peticions = self.peticions(sortida)
        self.assertEqual({peticio['method'] for peticio in peticions}, {'GET', 'HEAD'})

    def test_it_warns_about_an_open_or_plain_http_service(self):
        # Obert: hi entra qualsevol que en tingui l’adreça, també a les mètriques (amenaces A-01 i A-24).
        obert = self.servei(tancat=False)
        codi, sortida, _ = self.prova(obert)
        estat, motiu = self.comprovacions(sortida)[ACCES]
        self.assertEqual((codi, estat), (0, 'AVÍS'), sortida)
        self.assertIn('sense', motiu)
        self.assertNotIn('https', motiu)
        # La credencial que hi hagi a les variables no s’envia a un servei que no la demana.
        davant = intermediari(self.addCleanup, obert, canvi())
        codi, sortida, _ = self.prova(davant, entorn=self.entorn)
        self.assertEqual((codi, self.estats(sortida)[ACCES]), (0, 'AVÍS'), sortida)
        self.assertEqual({amb_credencial for _, _, amb_credencial in davant.vistes}, {False})
        # Amb contrasenya i en aquest ordinador: res a dir.
        tancat = self.servei(dades=self.tmp / 'tancat')
        codi, sortida, _ = self.prova(tancat, entorn=self.entorn)
        self.assertEqual((codi, self.estats(sortida)[ACCES]), (0, 'BÉ'), sortida)
        # Amb contrasenya, però per http i a un altre ordinador: la contrasenya hi viatja sense xifrar (A-03).
        with nom_de_fora('cedial.example', tancat) as adreca:
            codi, sortida, _ = self.prova(adreca, entorn=self.entorn)
        estat, motiu = self.comprovacions(sortida)[ACCES]
        self.assertEqual((codi, estat), (0, 'AVÍS'), sortida)
        self.assertIn('https', motiu)
        self.assertEqual(self.estats(sortida), {**dict.fromkeys(COMPROVACIONS, 'BÉ'), ACCES: 'AVÍS', CICLE: 'OMESA'})
        # Obert i per http a un altre ordinador: les dues coses.
        with nom_de_fora('cedial.example', obert) as adreca:
            codi, sortida, _ = self.prova(adreca)
        estat, motiu = self.comprovacions(sortida)[ACCES]
        self.assertEqual((codi, estat), (0, 'AVÍS'), sortida)
        self.assertIn('sense', motiu)
        self.assertIn('https', motiu)
        # Què és «aquest ordinador».
        for nom, local in [
            ('localhost', True),
            ('127.0.0.1', True),
            ('127.8.9.10', True),
            ('::1', True),
            ('cedial.example', False),
            ('192.168.1.20', False),
            ('localhost.example', False),
        ]:
            with self.subTest(nom=nom):
                self.assertEqual(fum.es_local(nom), local)

    def test_the_password_comes_from_the_environment_and_is_never_shown(self):
        servidor = self.servei()
        adreca = 'http://127.0.0.1:%d' % servidor.server_address[1]
        secrets_de_la_prova = [self.usuari, self.contrasenya, self.clau['Authorization'].split()[1]]

        def no_surt(*textos):
            for text in textos:
                for secret in secrets_de_la_prova:
                    self.assertNotIn(secret, text)

        # Arguments o variables incorrectes: acaba amb 2, diu com es fa servir i no fa cap petició.
        casos = [
            ([], self.entorn),
            (['--escriu'], self.entorn),
            ([adreca, 'una-altra-cosa'], self.entorn),
            ([adreca, '--contrasenya', self.contrasenya], {}),
            ([adreca, '--exigeix-moduls', '21'], self.entorn),
            ([adreca, '--exigeix-moduls', '-1'], self.entorn),
            ([adreca, '--exigeix-moduls', 'tots'], self.entorn),
            (['ftp://127.0.0.1'], self.entorn),
            (['127.0.0.1:8080'], self.entorn),
            (['http://'], self.entorn),
            (['http://127.0.0.1:port'], self.entorn),
            ([adreca + '/motor/index.html'], self.entorn),
            ([adreca + '/?clau=' + self.contrasenya], self.entorn),
            # La credencial no pot anar dins de l’adreça: quedaria a l’historial i a la sortida (amenaça A-26).
            (['http://%s:%s@127.0.0.1:%d' % (self.usuari, self.contrasenya, servidor.server_address[1])], {}),
            (['http://%s@127.0.0.1:%d' % (self.usuari, servidor.server_address[1])], self.entorn),
            # Amb una sola de les dues variables no se sap què es volia.
            ([adreca], {serveix.USUARI: self.usuari}),
            ([adreca], {serveix.CONTRASENYA: self.contrasenya}),
            # Un usuari amb dos punts no es pot enviar: el servei tampoc no l’accepta.
            ([adreca], {serveix.USUARI: 'a:' + self.usuari, serveix.CONTRASENYA: self.contrasenya}),
        ]
        for arguments, entorn in casos:
            with self.subTest(arguments=len(arguments), entorn=sorted(entorn)):
                codi, sortida, errors = self.ordre(arguments, entorn)
                self.assertEqual((codi, sortida), (2, ''))
                self.assertIn('fum.py', errors)
                no_surt(errors)
        self.assertEqual(self.registre.getvalue(), '')
        # Amb les dues variables hi entra, i no en diu res.
        davant = intermediari(self.addCleanup, servidor, canvi())
        codi, sortida, errors = self.prova(davant, entorn=self.entorn)
        self.assertEqual((codi, self.estats(sortida)[ACCES]), (0, 'BÉ'), sortida)
        no_surt(sortida, errors)
        # La credencial només s’envia quan el servei l’ha demanada, i mai a la salut, que és oberta.
        self.assertEqual(davant.vistes[:3], [('GET', '/salut', False), ('GET', '/', False), ('GET', '/', True)])
        self.assertEqual({amb_credencial for _, _, amb_credencial in davant.vistes[3:]}, {True})
        # Si el servei envia a una altra adreça, la prova no hi va: la credencial no surt del servei que es prova.
        parany = intermediari(self.addCleanup, servidor, canvi())
        enlla = [('Location', 'http://127.0.0.1:%d%s' % (parany.server_address[1], serveix.METRIQUES))]
        desviat = intermediari(self.addCleanup, servidor, canvi(serveix.METRIQUES, estat=302, cos=b'', posa=enlla))
        codi, sortida, errors = self.prova(desviat, entorn=self.entorn)
        self.assertEqual(codi, 1, sortida)
        self.assert_nomes_falla(sortida, METRIQUES)
        self.assertIn('302', self.comprovacions(sortida)[METRIQUES][1])
        self.assertEqual(parany.vistes, [])
        no_surt(sortida, errors)
        # Sense variables no hi pot entrar: ho diu, diu quines variables calen i no mira res més.
        codi, sortida, errors = self.prova(servidor)
        self.assertEqual(codi, 1, sortida)
        self.assert_nomes_falla(sortida, ACCES)
        motiu = self.comprovacions(sortida)[ACCES][1]
        self.assertIn(serveix.USUARI, motiu)
        self.assertIn(serveix.CONTRASENYA, motiu)
        self.assertEqual(self.estats(sortida)[METRIQUES], 'OMESA')
        # La salut és oberta, i les capçaleres de seguretat també hi són en un 401: això sí que es pot mirar.
        self.assertEqual((self.estats(sortida)[SALUT], self.estats(sortida)[SEGURETAT]), ('BÉ', 'BÉ'))
        # Amb una contrasenya que no és: ho diu sense repetir-la, i no insisteix (un sol intent a l’auditoria).
        dolenta = {serveix.USUARI: self.usuari, serveix.CONTRASENYA: 'no-es-' + self.contrasenya}
        codi, sortida, errors = self.prova(servidor, '--escriu', entorn=dolenta)
        self.assertEqual(codi, 1, sortida)
        self.assert_nomes_falla(sortida, ACCES)
        no_surt(sortida, errors)
        self.assertNotIn(dolenta[serveix.CONTRASENYA], sortida + errors)
        self.assertEqual(self.constancies(), [('autenticacio_fallida', '/', 'error')])
        self.assertEqual(self.expedient(), {})

    def test_it_reads_the_version_from_the_metrics(self):
        servidor = self.servei()
        codi, sortida, _ = self.prova(servidor, entorn=self.entorn)
        estat, motiu = self.comprovacions(sortida)[METRIQUES]
        self.assertEqual((codi, estat), (0, 'BÉ'), sortida)
        # La versió i l’entorn que responen: els del registre del servei.
        self.assertIn('v-prova', motiu)
        self.assertIn('proves', motiu)
        # Unes mètriques que no diuen quina versió respon no serveixen per saber què s’ha desplegat.
        sense_info = canvi(serveix.METRIQUES, cos=b'# HELP cedial_engegat_segons Segons.\ncedial_engegat_segons 1.0\n')
        codi, sortida, _ = self.prova(intermediari(self.addCleanup, servidor, sense_info), entorn=self.entorn)
        self.assertEqual(codi, 1, sortida)
        self.assert_nomes_falla(sortida, METRIQUES)
        self.assertIn('cedial_info', self.comprovacions(sortida)[METRIQUES][1])
        # Un servei que no té mètriques.
        sense_ruta = canvi(serveix.METRIQUES, estat=404, cos=b'', posa=[('X-Error-Code', 'LLOC-404')])
        codi, sortida, _ = self.prova(intermediari(self.addCleanup, servidor, sense_ruta), entorn=self.entorn)
        self.assertEqual(codi, 1, sortida)
        self.assert_nomes_falla(sortida, METRIQUES)
        self.assertIn('404', self.comprovacions(sortida)[METRIQUES][1])

    def test_every_request_carries_its_own_correlation_id(self):
        servidor = self.servei()
        codi, sortida, _ = self.prova(servidor, '--escriu', entorn=self.entorn)
        self.assertEqual(codi, 0, sortida)
        # La primera línia diu l’identificador de la prova: és el que es busca al registre del servei.
        prova, peticions = self.peticions(sortida)
        identificadors = [peticio['correlation_id'] for peticio in peticions]
        self.assertGreater(len(identificadors), 20)
        self.assertEqual(identificadors, ['%s-%02d' % (prova, numero) for numero in range(1, len(peticions) + 1)])
        for identificador in identificadors:
            self.assertIsNotNone(serveix.IDENTIFICADOR.fullmatch(identificador), identificador)
        # Totes: les que llegeixen i les que escriuen, amb credencial i sense.
        self.assertEqual({peticio['method'] for peticio in peticions}, {'GET', 'HEAD', 'PUT', 'DELETE'})
        self.assertEqual({peticio['status'] for peticio in peticions}, {200, 401, 404})
        # Una altra prova té un altre identificador.
        _, altra, _ = self.prova(servidor, entorn=self.entorn)
        self.assertNotEqual(self.peticions(altra)[0], prova)
        # Cap petició no pot durar més de 30 segons: ni si el servei calla ni si no acaba mai de respondre.
        self.assertEqual(fum.TEMPS_PETICIO, 30)
        for nom, adreca in [
            ('calla', servei_mut(self.addCleanup)),
            ('no acaba', engega_un_altre(self.addCleanup, ThreadingHTTPServer(('127.0.0.1', 0), Degota))),
        ]:
            with self.subTest(nom), mock.patch.object(fum, 'TEMPS_PETICIO', 0.4):
                inici = time.monotonic()
                codi, sortida, errors = self.prova(adreca)
                self.assertLess(time.monotonic() - inici, 3)
                self.assertEqual((codi, errors), (1, ''), sortida)
                self.assert_nomes_falla(sortida, SALUT)
                self.assertIn('no ha respost', self.comprovacions(sortida)[SALUT][1])

    def test_the_lines_can_be_written_to_a_console_without_accents(self):
        # Una consola que no sap escriure «BÉ» o «’» no pot fer que la prova acabi amb una traça.
        servidor = self.servei(tancat=False)
        consola = io.TextIOWrapper(io.BytesIO(), encoding='ascii')
        with variables({}), contextlib.redirect_stdout(consola):
            codi = fum.main(['http://127.0.0.1:%d' % servidor.server_address[1]])
        consola.flush()
        linies = consola.buffer.getvalue().decode('ascii').splitlines()
        self.assertEqual((codi, len(linies)), (0, len(COMPROVACIONS) + 2), linies)
        self.assertIn('Salut', linies[1])


if __name__ == '__main__':
    unittest.main()
