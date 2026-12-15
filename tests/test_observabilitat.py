"""Què deixa escrit el servidor de cada petició, i com respon quan una cosa no va bé.

Qui opera l’aplicació desplegada no en veu res més que el registre i les respostes. Cada petició hi deixa una
línia JSON amb els camps de sempre i un identificador que també torna a qui l’ha fet; cada error porta un codi
que és el mateix a la resposta i al registre; i al registre no hi arriba mai ni el que s’ha desat ni la
contrasenya. Es prova amb peticions HTTP de veritat a un lloc de prova.
"""

import contextlib
import http.client
import io
import json
import re
import socket
import tempfile
import threading
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

import servidor_de_prova as prova

from portal import auditoria, serveix

CAMPS = {
    'timestamp',
    'level',
    'service',
    'environment',
    'version',
    'message',
    'correlation_id',
    'trace_id',
    'operation',
}
CAMPS_DE_PETICIO = {'method', 'path', 'status', 'duration_ms', 'bytes'}


def obre_per_a_la_classe(cls, context):
    """Entra en un context fins que acabin les proves de la classe. És `enterClassContext`, que Python 3.9 no té."""
    valor = context.__enter__()
    cls.addClassCleanup(context.__exit__, None, None, None)
    return valor


class SortidaLenta(io.StringIO):
    """On escriu el registre de prova. Amb `retard`, cada escriptura tarda aquests segons, com en un servidor carregat."""

    retard = 0.0

    def write(self, text):
        if self.retard:
            threading.Event().wait(self.retard)
        return super().write(text)


class RegistreTests(unittest.TestCase):
    USUARI, CONTRASENYA, CLAU = prova.USUARI, prova.CONTRASENYA, prova.CLAU

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(obre_per_a_la_classe(cls, tempfile.TemporaryDirectory()))
        cls.lloc = prova.lloc_de_prova(cls.tmp / 'lloc')
        cls.magatzem = serveix.Magatzem(cls.tmp / 'expedient')
        cls.sortida = SortidaLenta()
        cls.registre = serveix.Registre(cls.sortida, entorn='proves', versio='v-prova', nivell='DEBUG')
        cls.port = cls.engega(None, cls.registre)
        cls.tancat = cls.engega(prova.credencial_de_prova(), cls.registre)

    @classmethod
    def engega(cls, credencial, registre):
        servidor = prova.engega(
            cls.addClassCleanup, cls.lloc, credencial=credencial, magatzem=cls.magatzem, registre=registre
        )
        return servidor.server_address[1]

    def setUp(self):
        self.magatzem.buida()
        self.sortida.seek(0)
        self.sortida.truncate()

    def demana(self, metode, ruta, cos=None, capcaleres=None, port=None, mida=None):
        """Fa una petició. Amb `mida`, declara aquesta mida (o cap, amb '') i no envia cap cos.

        Als dos servidors de la classe, torna quan la línia de la petició ja és al registre: el servidor l’escriu
        en un altre fil, després de respondre, i la de la petició següent hi podria arribar abans.
        """
        port = port or self.port
        abans = len(self.sortida.getvalue().splitlines())
        connexio = http.client.HTTPConnection('127.0.0.1', port, timeout=10)
        try:
            if mida is None:
                connexio.request(metode, ruta, body=cos, headers=capcaleres or {})
            else:
                connexio.putrequest(metode, ruta)
                for nom, valor in {**(capcaleres or {}), **({'Content-Length': mida} if mida else {})}.items():
                    connexio.putheader(nom, valor)
                connexio.endheaders()
            resposta = connexio.getresponse()
            resultat = resposta.status, resposta.headers, resposta.read()
        finally:
            connexio.close()
        if port in (self.port, self.tancat):
            self.linies(abans + 1)
        return resultat

    def linies(self, esperades=1):
        """Les línies del registre des de l’inici de la prova. El servidor escriu la línia en acabar de respondre."""
        for _ in range(200):
            linies = self.sortida.getvalue().splitlines()
            if len(linies) >= esperades:
                break
            threading.Event().wait(0.01)
        return [json.loads(linia) for linia in linies]

    def test_a_request_comes_back_when_its_line_is_already_in_the_log(self):
        # El servidor escriu la línia en un altre fil, després de respondre. Si la prova no l’espera, la petició
        # següent hi pot escriure abans i les dues línies queden al revés: va passar construint a Sliplane (P-003).
        self.sortida.retard = 0.2
        try:
            self.demana('GET', '/')
            self.assertEqual(len(self.sortida.getvalue().splitlines()), 1)
        finally:
            self.sortida.retard = 0.0
            self.linies()

    def test_each_request_leaves_one_json_line_with_the_standard_fields(self):
        estat, _, cos = self.demana('GET', '/')
        self.assertEqual(estat, 200)
        (linia,) = self.linies()
        self.assertEqual(set(linia), CAMPS | CAMPS_DE_PETICIO)
        moment = datetime.strptime(linia['timestamp'], '%Y-%m-%dT%H:%M:%S.%fZ')
        ara = datetime.now(timezone.utc).replace(tzinfo=None)
        self.assertLess(abs((ara - moment).total_seconds()), 60)
        self.assertEqual(
            {nom: linia[nom] for nom in ['level', 'service', 'environment', 'version', 'operation']},
            {
                'level': 'INFO',
                'service': 'avaluador-cedial',
                'environment': 'proves',
                'version': 'v-prova',
                'operation': 'lloc.llegeix',
            },
        )
        self.assertEqual((linia['method'], linia['path'], linia['status'], linia['bytes']), ('GET', '/', 200, len(cos)))
        self.assertIsInstance(linia['duration_ms'], (int, float))
        self.assertGreaterEqual(linia['duration_ms'], 0)
        self.assertTrue(linia['message'])

    def test_each_part_of_the_service_has_its_own_operation(self):
        ruta = serveix.API + 'M05/entrada.json'
        casos = [
            ('GET', '/index.html', 'lloc.llegeix'),
            ('HEAD', '/', 'lloc.llegeix'),
            ('GET', serveix.SALUT, 'salut'),
            ('PUT', ruta, 'carpetes.desa'),
            ('GET', ruta, 'carpetes.llegeix'),
            ('GET', serveix.ESTAT, 'carpetes.estat'),
            ('DELETE', ruta, 'carpetes.treu'),
            ('DELETE', serveix.API, 'carpetes.buida'),
        ]
        for metode, on, _ in casos:
            self.demana(metode, on, b'{}' if metode == 'PUT' else None)
        linies = self.linies(len(casos))
        self.assertEqual([(linia['method'], linia['operation']) for linia in linies], [(m, o) for m, _, o in casos])

    def test_the_correlation_id_is_the_callers_or_a_new_one_and_always_comes_back(self):
        _, capcaleres, _ = self.demana('GET', '/', capcaleres={'X-Correlation-ID': 'expedient-42.prova_A'})
        self.assertEqual(capcaleres['X-Correlation-ID'], 'expedient-42.prova_A')
        self.assertEqual(self.linies()[0]['correlation_id'], 'expedient-42.prova_A')
        # Un identificador que no és segur d’escriure al registre no s’accepta: se’n fa un de nou.
        vistos = set()
        for dolent in ['curt', 'amb espais dins', 'x' * 65, 'salt\tde-linia', '<script>alert(1)</script>']:
            with self.subTest(dolent=dolent):
                _, capcaleres, _ = self.demana('GET', '/', capcaleres={'X-Correlation-ID': dolent})
                nou = capcaleres['X-Correlation-ID']
                self.assertRegex(nou, r'^[0-9a-f]{32}$')
                vistos.add(nou)
        _, capcaleres, _ = self.demana('GET', '/no-hi-es')
        vistos.add(capcaleres['X-Correlation-ID'])
        self.assertEqual(len(vistos), 6)
        self.assertEqual({linia['correlation_id'] for linia in self.linies(7)[1:]}, vistos)

    def test_the_trace_id_is_the_one_of_the_proxy_or_a_new_one(self):
        # Un servidor intermedi que traça les peticions envia `traceparent` (W3C): versió, traça, tram i marques.
        traca = '0af7651916cd43dd8448eb211c80319c'
        tram = {'traceparent': '00-' + traca + '-b7ad6b7169203331-01'}
        _, capcaleres, _ = self.demana('GET', '/', capcaleres=tram)
        self.assertEqual(capcaleres['X-Correlation-ID'], traca)
        _, capcaleres, _ = self.demana('GET', '/', capcaleres={**tram, 'X-Correlation-ID': 'expedient-42'})
        self.assertEqual(capcaleres['X-Correlation-ID'], 'expedient-42')
        linies = self.linies(2)
        self.assertEqual(
            [(linia['trace_id'], linia['correlation_id']) for linia in linies],
            [(traca, traca), (traca, 'expedient-42')],
        )
        # Sense la capçalera, o amb una que no és vàlida, la traça és nova i és també la correlació.
        noves = set()
        for dolenta in [
            None,
            '00-' + '0' * 32 + '-b7ad6b7169203331-01',
            '00-' + traca[:31] + '-b7ad6b7169203331-01',
            'ff-' + traca + '-b7ad6b7169203331-01',
            '00-' + traca.upper() + '-b7ad6b7169203331-01',
            traca,
        ]:
            with self.subTest(dolenta=dolenta):
                _, capcaleres, _ = self.demana('GET', '/', capcaleres={'traceparent': dolenta} if dolenta else None)
                linia = self.linies(3 + len(noves))[-1]
                self.assertRegex(linia['trace_id'], r'^[0-9a-f]{32}$')
                self.assertNotIn(linia['trace_id'], {traca, '0' * 32})
                self.assertEqual((linia['correlation_id'], capcaleres['X-Correlation-ID']), (linia['trace_id'],) * 2)
                noves.add(linia['trace_id'])
        self.assertEqual(len(noves), 6)

    def test_every_error_carries_the_same_code_in_the_answer_and_in_the_log(self):
        ruta = serveix.API + 'M05/entrada.json'
        casos = [
            ('LLOC-404', 404, 'WARN', dict(metode='GET', ruta='/no-hi-es')),
            ('DAD-404', 404, 'WARN', dict(metode='GET', ruta=serveix.API + 'fora.md')),
            ('DAD-404', 404, 'WARN', dict(metode='PUT', ruta=serveix.API + 'M99/entrada.json', cos=b'{}')),
            ('DAD-411', 411, 'WARN', dict(metode='PUT', ruta=ruta, mida='')),
            ('DAD-413', 413, 'WARN', dict(metode='PUT', ruta=ruta, mida=str(serveix.LIMIT + 1))),
            ('DAD-400-UTF8', 400, 'WARN', dict(metode='PUT', ruta=ruta, cos=b'\xff\xfe')),
            ('SAL-405', 405, 'WARN', dict(metode='PUT', ruta=serveix.SALUT, cos=b'x')),
            ('MET-501', 501, 'WARN', dict(metode='POST', ruta='/')),
            ('AUT-401', 401, 'WARN', dict(metode='GET', ruta='/', port=self.tancat)),
            ('AUT-401', 401, 'WARN', dict(metode='PUT', ruta=ruta, cos=b'{}', port=self.tancat)),
        ]
        for index, (codi, estat, nivell, peticio) in enumerate(casos):
            with self.subTest(codi=codi, peticio=peticio['metode'] + ' ' + peticio['ruta']):
                rebut, capcaleres, cos = self.demana(**peticio)
                self.assertEqual((rebut, capcaleres['X-Error-Code']), (estat, codi))
                linia = self.linies(index + 1)[index]
                self.assertEqual((linia['status'], linia['error_code'], linia['level']), (estat, codi, nivell))
                self.assertEqual(linia['correlation_id'], capcaleres['X-Correlation-ID'])
                self.assertNotIn(str(self.tmp), cos.decode('utf-8'))
        # Una resposta correcta no porta cap codi d’error.
        _, capcaleres, _ = self.demana('GET', '/')
        self.assertNotIn('X-Error-Code', capcaleres)
        self.assertNotIn('error_code', self.linies(len(casos) + 1)[-1])

    def test_a_failure_to_write_is_explained_in_the_log_and_not_to_the_caller(self):
        intern = OSError(28, 'No space left on device', str(self.tmp / 'expedient' / 'M05'))
        with mock.patch.object(self.magatzem, 'desa', side_effect=intern):
            estat, capcaleres, cos = self.demana('PUT', serveix.API + 'M05/entrada.json', b'{}')
        self.assertEqual((estat, capcaleres['X-Error-Code']), (500, 'DAD-500'))
        text = cos.decode('utf-8')
        self.assertIn('no ha pogut escriure', text)
        self.assertNotIn('No space left', text)
        self.assertNotIn(str(self.tmp), text)
        (linia,) = self.linies()
        self.assertEqual((linia['level'], linia['error_code'], linia['status']), ('ERROR', 'DAD-500', 500))
        self.assertIn('No space left on device', linia['detail'])

    def test_an_unexpected_failure_is_answered_without_saying_what_it_was(self):
        with mock.patch.object(self.magatzem, 'estat', side_effect=RuntimeError('detall intern de la fallada')):
            estat, capcaleres, cos = self.demana('GET', serveix.ESTAT)
        self.assertEqual((estat, capcaleres['X-Error-Code']), (500, 'INT-500'))
        self.assertEqual(capcaleres['Content-Security-Policy'], serveix.POLITICA)
        self.assertNotIn('detall intern', cos.decode('utf-8'))
        self.assertNotIn('Traceback', cos.decode('utf-8'))
        (linia,) = self.linies()
        self.assertEqual(
            (linia['level'], linia['error_code'], linia['status'], linia['operation']),
            ('ERROR', 'INT-500', 500, 'carpetes.estat'),
        )
        self.assertEqual(linia['correlation_id'], capcaleres['X-Correlation-ID'])
        self.assertIn('RuntimeError', linia['detail'])
        self.assertIn('detall intern de la fallada', linia['detail'])
        # El servidor continua atenent les peticions següents.
        self.assertEqual(self.demana('GET', '/')[0], 200)

    def envia_tal_qual(self, octets, metode):
        """Envia aquests octets i tanca l’enviament: el que no faria cap navegador, i el servidor ha de respondre igual."""
        connexio = socket.create_connection(('127.0.0.1', self.port), timeout=10)
        try:
            connexio.sendall(octets)
            connexio.shutdown(socket.SHUT_WR)
            resposta = http.client.HTTPResponse(connexio, method=metode)
            resposta.begin()
            return resposta.status, resposta.headers, resposta.read()
        finally:
            connexio.close()

    def test_a_file_that_does_not_arrive_whole_is_not_stored(self):
        ruta = serveix.API + 'M05/entrada.json'
        capcalera = 'PUT %s HTTP/1.1\r\nHost: prova\r\nContent-Length: 10\r\n\r\n' % ruta
        estat, capcaleres, _ = self.envia_tal_qual(capcalera.encode('ascii') + b'{"a"', 'PUT')
        self.assertEqual((estat, capcaleres['X-Error-Code']), (400, 'DAD-400-INCOMPLET'))
        self.assertIsNone(self.magatzem.llegeix(self.magatzem.fitxer(ruta)))
        (linia,) = self.linies()
        self.assertEqual(
            (linia['level'], linia['error_code'], linia['operation']), ('WARN', 'DAD-400-INCOMPLET', 'carpetes.desa')
        )

    def test_a_request_the_server_cannot_read_is_refused_with_its_code(self):
        estat, capcaleres, cos = self.envia_tal_qual(b'GET / HTTP/9.9\r\n\r\n', 'GET')
        self.assertEqual((estat, capcaleres['X-Error-Code']), (505, 'PET-505'))
        self.assertEqual(capcaleres['Content-Type'], 'text/plain; charset=utf-8')
        self.assertNotIn(b'<', cos)
        (linia,) = self.linies()
        self.assertEqual(
            (linia['level'], linia['error_code'], linia['status'], linia['operation']),
            ('WARN', 'PET-505', 505, 'peticio'),
        )
        self.assertEqual(linia['correlation_id'], capcaleres['X-Correlation-ID'])

    def test_what_is_stored_and_the_password_never_reach_the_log(self):
        desat = 'TEXT-DE-L-EXPEDIENT-QUE-NO-HA-DE-SORTIR'
        self.demana('PUT', serveix.API + 'M05/entrada.json?clau=VALOR-DE-LA-CONSULTA', desat.encode(), port=self.tancat)
        self.demana('PUT', serveix.API + 'M05/entrada.json', desat.encode(), self.CLAU, port=self.tancat)
        self.demana('GET', '/?clau=VALOR-DE-LA-CONSULTA', capcaleres=self.CLAU, port=self.tancat)
        linies = self.linies(3)
        text = self.sortida.getvalue()
        for prohibit in [
            desat,
            self.CONTRASENYA,
            self.CLAU['Authorization'].split()[1],
            'VALOR-DE-LA-CONSULTA',
            'clau=',
        ]:
            self.assertNotIn(prohibit, text)
        # Qui ha fet la petició només hi surt si ha entrat amb l’usuari i la contrasenya.
        self.assertEqual([linia.get('user_id') for linia in linies], [None, self.USUARI, self.USUARI])
        self.assertEqual([linia['path'] for linia in linies], [serveix.API + 'M05/entrada.json'] * 2 + ['/'])
        self.demana('GET', '/')
        self.assertNotIn('user_id', self.linies(4)[-1])

    def test_health_answers_for_the_process_and_the_folders_without_filling_the_log(self):
        # La plataforma la mira cada pocs segons: quan tot va bé només s’escriu amb el nivell DEBUG.
        self.assertEqual(self.demana('GET', serveix.SALUT, port=self.tancat)[::2], (200, b'ok\n'))
        (linia,) = self.linies()
        self.assertEqual((linia['level'], linia['operation'], linia['status']), ('DEBUG', 'salut', 200))
        callat = io.StringIO()
        port = self.engega(None, serveix.Registre(callat, entorn='proves', versio='v-prova', nivell='INFO'))
        self.assertEqual(self.demana('GET', serveix.SALUT, port=port)[0], 200)
        self.demana('GET', '/', port=port)
        for _ in range(200):
            if callat.getvalue():
                break
            threading.Event().wait(0.01)
        self.assertEqual([json.loads(linia)['operation'] for linia in callat.getvalue().splitlines()], ['lloc.llegeix'])
        # Si no es pot escriure a les carpetes de l’expedient, el servei no està bé: la plataforma ho ha de saber.
        with mock.patch.object(self.magatzem, 'disponible', return_value=False):
            estat, capcaleres, cos = self.demana('GET', serveix.SALUT, port=port)
        self.assertEqual((estat, capcaleres['X-Error-Code']), (503, 'SAL-503'))
        self.assertNotIn(str(self.tmp), cos.decode('utf-8'))
        for _ in range(200):
            if len(callat.getvalue().splitlines()) >= 2:
                break
            threading.Event().wait(0.01)
        darrera = json.loads(callat.getvalue().splitlines()[-1])
        self.assertEqual((darrera['level'], darrera['error_code'], darrera['operation']), ('ERROR', 'SAL-503', 'salut'))

    def test_the_folders_are_available_while_they_can_be_written(self):
        with tempfile.TemporaryDirectory() as tmp:
            magatzem = serveix.Magatzem(Path(tmp) / 'expedient')
            self.assertTrue(magatzem.disponible())
            for carpeta in sorted((Path(tmp) / 'expedient').iterdir()):
                carpeta.rmdir()
            (Path(tmp) / 'expedient').rmdir()
            self.assertFalse(magatzem.disponible())


class ConfiguracioDelRegistreTests(unittest.TestCase):
    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.tmp = Path(carpeta.name)
        self.lloc = prova.lloc_de_prova(self.tmp / 'lloc')

    def linia(self, registre, sortida):
        registre.escriu('ERROR', 'prova', 'servei.engega')
        return json.loads(sortida.getvalue().splitlines()[-1])

    def test_environment_version_and_level_come_from_the_environment(self):
        sortida = io.StringIO()
        entorn = {'CEDIAL_ENTORN': ' validacio ', 'CEDIAL_VERSIO': '1.2.3', 'CEDIAL_NIVELL': 'warn'}
        registre = serveix.registre_de(entorn, self.lloc, sortida)
        registre.escriu('INFO', 'no s’escriu', 'lloc.llegeix')
        self.assertEqual(sortida.getvalue(), '')
        linia = self.linia(registre, sortida)
        self.assertEqual((linia['environment'], linia['version'], linia['level']), ('validacio', '1.2.3', 'ERROR'))
        with self.assertRaises(serveix.ErrorServidor) as error:
            serveix.registre_de({'CEDIAL_NIVELL': 'tot'}, self.lloc, sortida)
        self.assertIn('CEDIAL_NIVELL', str(error.exception))

    def test_without_a_version_the_site_itself_names_it(self):
        sortida = io.StringIO()
        linia = self.linia(serveix.registre_de({}, self.lloc, sortida), sortida)
        self.assertEqual(linia['environment'], 'local')
        self.assertRegex(linia['version'], r'^lloc-[0-9a-f]{12}$')
        # El mateix lloc, la mateixa versió; un fitxer diferent, una altra.
        self.assertEqual(serveix.versio_del_lloc(serveix.carrega(self.tmp / 'lloc')), linia['version'])
        (self.tmp / 'lloc' / 'index.html').write_bytes(b'<!doctype html><title>Una altra</title>')
        self.assertNotEqual(serveix.versio_del_lloc(serveix.carrega(self.tmp / 'lloc')), linia['version'])

    def test_a_line_is_one_line_whatever_it_carries(self):
        sortida = io.StringIO()
        registre = serveix.Registre(sortida, entorn='proves', versio='v', nivell='INFO')
        registre.escriu('WARN', 'dues\nlínies i «cometes»', 'lloc.llegeix', path='/a\r\nb', detail=None)
        (text,) = sortida.getvalue().splitlines()
        linia = json.loads(text)
        self.assertEqual((linia['message'], linia['path']), ('dues\nlínies i «cometes»', '/a\r\nb'))
        self.assertNotIn('detail', linia)

    def test_starting_and_stopping_are_written_as_json_and_nothing_else(self):
        dades = self.tmp / 'expedient'
        arguments = ['--lloc', str(self.tmp / 'lloc'), '--dades', str(dades), '--port', '0']
        sortida = io.StringIO()
        with (
            mock.patch.object(serveix.Servidor, 'serve_forever', side_effect=KeyboardInterrupt),
            mock.patch.dict('os.environ', {'CEDIAL_ENTORN': 'proves', 'CEDIAL_USUARI': '', 'CEDIAL_CONTRASENYA': ''}),
            mock.patch.object(serveix.signal, 'signal'),
            contextlib.redirect_stdout(sortida),
        ):
            self.assertEqual(serveix.main(arguments), 0)
        linies = [json.loads(linia) for linia in sortida.getvalue().splitlines()]
        self.assertEqual([linia['operation'] for linia in linies], ['servei.engega', 'servei.atura'])
        engega = linies[0]
        self.assertEqual(
            (engega['level'], engega['environment'], engega['files'], engega['access']), ('INFO', 'proves', 2, 'obert')
        )
        self.assertTrue(re.fullmatch(r'http://127\.0\.0\.1:\d+/', engega['address']), engega['address'])
        self.assertEqual(Path(engega['data_folder']), dades.resolve())
        # Les dues línies són del mateix procés: comparteixen identificadors.
        self.assertRegex(engega['trace_id'], r'^[0-9a-f]{32}$')
        self.assertEqual(
            (linies[1]['correlation_id'], linies[1]['trace_id']), (engega['correlation_id'], engega['trace_id'])
        )

    def test_a_start_that_fails_is_one_json_line_with_its_code(self):
        sortida, errors = io.StringIO(), io.StringIO()
        with (
            # Si el servidor arribés a engegar-se, la prova ha de fallar i no quedar-se servint.
            mock.patch.object(serveix.Servidor, 'serve_forever', side_effect=KeyboardInterrupt),
            mock.patch.object(serveix.signal, 'signal'),
            mock.patch.dict('os.environ', {'CEDIAL_ENTORN': 'proves', 'CEDIAL_NIVELL': 'tot'}),
            contextlib.redirect_stdout(sortida),
            contextlib.redirect_stderr(errors),
        ):
            self.assertEqual(serveix.main(['--lloc', str(self.tmp / 'lloc'), '--port', '0']), 2)
        self.assertEqual(sortida.getvalue(), '')
        (linia,) = (json.loads(text) for text in errors.getvalue().splitlines())
        self.assertEqual(
            (linia['level'], linia['operation'], linia['error_code'], linia['environment']),
            ('ERROR', 'servei.engega', 'ENG-001', 'proves'),
        )
        self.assertIn('CEDIAL_NIVELL', linia['message'])

    def test_a_connection_that_breaks_is_a_line_of_the_log_too(self):
        sortida, errors = io.StringIO(), io.StringIO()
        registre = serveix.Registre(sortida, entorn='proves', versio='v', nivell='INFO')
        servidor = serveix.Servidor(('127.0.0.1', 0), self.lloc, registre=registre)
        self.addCleanup(servidor.server_close)
        with contextlib.redirect_stderr(errors):
            try:
                raise ConnectionResetError('connexió tallada')
            except ConnectionResetError:
                servidor.handle_error(None, ('127.0.0.1', 1))
        self.assertEqual(errors.getvalue(), '')
        (linia,) = (json.loads(text) for text in sortida.getvalue().splitlines())
        self.assertEqual((linia['level'], linia['operation']), ('WARN', 'peticio'))
        self.assertIn('ConnectionResetError', linia['detail'])
        # Qui s’ha connectat no surt al registre.
        self.assertNotIn('127.0.0.1', sortida.getvalue())


if __name__ == '__main__':
    unittest.main()


class ServidorSolTests(unittest.TestCase):
    """Un servidor per a cada prova, amb les carpetes, l’auditoria i el registre a la vista."""

    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.tmp = Path(carpeta.name)
        self.arrel = self.tmp / 'expedient'
        self.sortida = io.StringIO()
        self.magatzem = serveix.Magatzem(self.arrel)
        self.servidor = prova.engega(
            self.addCleanup,
            prova.lloc_de_prova(self.tmp / 'lloc'),
            magatzem=self.magatzem,
            registre=serveix.Registre(self.sortida, 'proves', 'v-prova', 'DEBUG'),
            auditoria=auditoria.Auditoria(self.arrel),
        )

    def resposta(self, octets):
        """L’estat, el codi d’error i el cos del que el servidor respon a aquests octets."""
        capcalera, _, cos = prova.envia_tal_qual(self.servidor, octets).partition(b'\r\n\r\n')
        linies = capcalera.decode('iso-8859-1').split('\r\n')
        codis = [linia.split(': ', 1)[1] for linia in linies[1:] if linia.startswith('X-Error-Code: ')]
        return int(linies[0].split()[1]), (codis or [None])[0], cos

    def linies(self, quantes=1):
        def prou():
            escrites = self.sortida.getvalue().splitlines()
            return escrites if len(escrites) >= quantes else None

        return [json.loads(linia) for linia in prova.espera(prou) or []]


class PeticionsMalFormadesTests(ServidorSolTests):
    """Una petició mal formada es rebutja amb el seu codi: no acaba mai en un error intern."""

    ENTRADA = b' /dades/M05/entrada.json HTTP/1.1\r\nHost: prova\r\n'

    def test_a_length_that_is_not_plain_digits_is_refused_and_is_not_an_internal_error(self):
        # Un «2» volat, cinc mil xifres, un signe, un espai al mig, un negatiu, un hexadecimal i onze xifres.
        mides = (b'\xb2', b'1' * 5000, b'+2', b'2 2', b'-1', b'0x2', b'12345678901')
        for mida in mides:
            for metode in (b'PUT', b'DELETE', b'GET'):
                with self.subTest(mida=mida[:12], metode=metode):
                    estat, codi, _ = self.resposta(metode + self.ENTRADA + b'Content-Length: ' + mida + b'\r\n\r\n{}')
                    self.assertEqual((estat, codi), (400, 'PET-400'))
        self.assertFalse((self.arrel / 'M05' / 'entrada.json').exists())
        linies = self.linies(3 * len(mides))
        self.assertEqual({(linia['level'], linia.get('error_code')) for linia in linies}, {('WARN', 'PET-400')})
        # La mida que sí que es pot llegir continua desant.
        self.assertEqual(self.resposta(b'PUT' + self.ENTRADA + b'Content-Length: 2\r\n\r\n{}')[0], 200)
        self.assertEqual((self.arrel / 'M05' / 'entrada.json').read_bytes(), b'{}')

    def test_an_address_that_cannot_be_read_is_refused_and_is_not_an_internal_error(self):
        for metode, cos in ((b'GET', b''), (b'PUT', b'{}'), (b'DELETE', b'')):
            with self.subTest(metode=metode):
                estat, codi, _ = self.resposta(
                    metode
                    + b' http://[/dades/M05/entrada.json HTTP/1.1\r\nHost: prova\r\nContent-Length: %d\r\n\r\n'
                    % len(cos)
                    + cos
                )
                self.assertEqual((estat, codi), (400, 'PET-400'))
        self.assertEqual({linia['level'] for linia in self.linies(3)}, {'WARN'})

    def test_an_unreadable_request_has_its_own_code(self):
        estat, codi, cos = self.resposta(b'AIXO NO ES HTTP\r\n\r\n')
        self.assertEqual((estat, codi), (400, 'PET-400'))
        self.assertIn('no ha pogut llegir', cos.decode('utf-8'))
        (linia,) = self.linies()
        self.assertEqual(
            (linia['level'], linia['status'], linia['error_code'], linia['operation']),
            ('WARN', 400, 'PET-400', 'peticio'),
        )

    def test_an_address_too_long_has_its_own_code(self):
        # Just un octet més del que el servidor llegeix d’una línia: no en queda res per llegir quan respon.
        estat, codi, _ = self.resposta(b'GET /' + b'a' * 65532)
        self.assertEqual((estat, codi), (414, 'PET-414'))
        (linia,) = self.linies()
        self.assertEqual((linia['level'], linia['status'], linia['error_code']), ('WARN', 414, 'PET-414'))
        self.assertLess(len(json.dumps(linia)), 1500)

    def test_headers_too_big_have_their_own_code(self):
        massa_llarga = b'GET / HTTP/1.1\r\nX-A: ' + b'a' * 65532
        massa = b'GET / HTTP/1.1\r\n' + b''.join(b'X-%d: a\r\n' % numero for numero in range(101))
        for octets in (massa_llarga, massa):
            estat, codi, _ = self.resposta(octets)
            self.assertEqual((estat, codi), (431, 'PET-431'))
        self.assertEqual(
            [(linia['level'], linia['status'], linia['error_code']) for linia in self.linies(2)],
            [('WARN', 431, 'PET-431')] * 2,
        )


class SalutQueEscriuTests(ServidorSolTests):
    """`SALUT` no en té prou que les carpetes hi siguin: hi escriu, perquè és el que fallarà quan no es pugui desar."""

    def salut(self):
        estat, capcaleres, cos = prova.demana(self.servidor, 'GET', serveix.SALUT)
        return estat, capcaleres.get('X-Error-Code'), cos

    def barra(self):
        """Fa que no s’hi pugui escriure encara que la carpeta hi sigui, com amb el disc ple o només de lectura:
        aquí, amb una carpeta al lloc on hauria d’anar el fitxer de comprovació."""
        (self.arrel / '.prova').mkdir()

    def test_health_notices_a_folder_that_exists_but_cannot_be_written(self):
        self.magatzem.memoria_salut = 0
        self.assertEqual(self.salut()[:2], (200, None))
        self.barra()
        estat, codi, cos = self.salut()
        self.assertEqual((estat, codi), (503, 'SAL-503'))
        self.assertNotIn(str(self.tmp), cos.decode('utf-8'))
        darrera = self.linies(2)[-1]
        self.assertEqual((darrera['level'], darrera['error_code'], darrera['operation']), ('ERROR', 'SAL-503', 'salut'))
        # Quan s’hi pot tornar a escriure, el servei torna a estar bé.
        (self.arrel / '.prova').rmdir()
        self.assertEqual(self.salut()[:2], (200, None))

    def test_health_does_not_write_on_every_request(self):
        # La plataforma la mira cada pocs segons: el que ha vist val durant uns segons, i després ho torna a provar.
        self.ara = 100.0
        self.magatzem.rellotge = lambda: self.ara
        self.assertEqual(self.salut()[0], 200)
        self.barra()
        self.ara += serveix.MEMORIA_SALUT - 1
        self.assertEqual(self.salut()[0], 200)
        self.ara += 2
        self.assertEqual(self.salut()[0], 503)

    def test_the_health_probe_leaves_nothing_in_the_expedient(self):
        self.magatzem.memoria_salut = 0

        def tot():
            return sorted(cami.relative_to(self.arrel).as_posix() for cami in self.arrel.rglob('*'))

        abans, estat_abans = tot(), prova.demana(self.servidor, 'GET', serveix.ESTAT)[2]
        for _ in range(3):
            self.assertEqual(self.salut()[0], 200)
        self.assertEqual(tot(), abans)
        self.assertEqual(prova.demana(self.servidor, 'GET', serveix.ESTAT)[2], estat_abans)
        metriques = prova.demana(self.servidor, 'GET', serveix.METRIQUES)[2].decode('utf-8')
        self.assertIn('\ncedial_fitxers_expedient 0\n', metriques)
        self.assertIn('\ncedial_auditoria_registres 0\n', metriques)


class LiniesAcotadesTests(ServidorSolTests):
    def test_what_the_client_sends_cannot_make_a_log_line_grow_without_bound(self):
        # Un mètode de tres mil lletres, una primera línia il·legible igual de llarga i una fallada que en diu cinc mil.
        self.assertEqual(self.resposta(b'M' * 3000 + b' / HTTP/1.1\r\nHost: prova\r\n\r\n')[0], 501)
        self.assertEqual(self.resposta(b'X' * 3000 + b'\r\n\r\n')[0], 400)
        with mock.patch.object(self.magatzem, 'fitxer', side_effect=RuntimeError('x' * 5000)):
            self.assertEqual(prova.demana(self.servidor, 'PUT', '/dades/M05/entrada.json', b'{}')[0], 500)
        metode, illegible, fallada = self.linies(3)
        for linia in (metode, illegible, fallada):
            self.assertLess(len(json.dumps(linia)), 1500)
        # El que s’ha retallat es veu que s’ha retallat, i de la fallada se’n conserva on ha passat.
        self.assertEqual(metode['method'], 'M' * 16 + '…')
        self.assertEqual(fallada['error_code'], 'INT-500')
        self.assertRegex(fallada['detail'], r'^RuntimeError: x{100,}… \(\w+\.py:\d+\)$')
