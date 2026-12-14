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
from base64 import b64encode
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

from portal import construeix, serveix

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


def lloc_de_prova(carpeta):
    (carpeta / 'dades').mkdir(parents=True)
    (carpeta / 'index.html').write_bytes(b'<!doctype html><title>Portada</title>')
    (carpeta / construeix.CARPETES).write_bytes(construeix.SENSE_CARPETES.encode('utf-8'))
    return serveix.carrega(carpeta)


class RegistreTests(unittest.TestCase):
    USUARI, CONTRASENYA = 'validadora', 'frase de prova'
    CLAU = {'Authorization': 'Basic ' + b64encode(b'validadora:frase de prova').decode('ascii')}

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(obre_per_a_la_classe(cls, tempfile.TemporaryDirectory()))
        cls.lloc = lloc_de_prova(cls.tmp / 'lloc')
        cls.magatzem = serveix.Magatzem(cls.tmp / 'expedient')
        cls.sortida = io.StringIO()
        cls.registre = serveix.Registre(cls.sortida, entorn='proves', versio='v-prova', nivell='DEBUG')
        clau = serveix.credencial({serveix.USUARI: cls.USUARI, serveix.CONTRASENYA: cls.CONTRASENYA})
        cls.port = cls.engega(None, cls.registre)
        cls.tancat = cls.engega(clau, cls.registre)

    @classmethod
    def engega(cls, credencial, registre):
        servidor = serveix.Servidor(('127.0.0.1', 0), cls.lloc, credencial, cls.magatzem, registre=registre)
        threading.Thread(target=servidor.serve_forever, daemon=True).start()
        cls.addClassCleanup(servidor.server_close)
        cls.addClassCleanup(servidor.shutdown)
        return servidor.server_address[1]

    def setUp(self):
        self.magatzem.buida()
        self.sortida.seek(0)
        self.sortida.truncate()

    def demana(self, metode, ruta, cos=None, capcaleres=None, port=None, mida=None):
        """Fa una petició. Amb `mida`, declara aquesta mida (o cap, amb '') i no envia cap cos."""
        connexio = http.client.HTTPConnection('127.0.0.1', port or self.port, timeout=10)
        try:
            if mida is None:
                connexio.request(metode, ruta, body=cos, headers=capcaleres or {})
            else:
                connexio.putrequest(metode, ruta)
                for nom, valor in {**(capcaleres or {}), **({'Content-Length': mida} if mida else {})}.items():
                    connexio.putheader(nom, valor)
                connexio.endheaders()
            resposta = connexio.getresponse()
            return resposta.status, resposta.headers, resposta.read()
        finally:
            connexio.close()

    def linies(self, esperades=1):
        """Les línies del registre des de l’inici de la prova. El servidor escriu la línia en acabar de respondre."""
        for _ in range(200):
            linies = self.sortida.getvalue().splitlines()
            if len(linies) >= esperades:
                break
            threading.Event().wait(0.01)
        return [json.loads(linia) for linia in linies]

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
        self.lloc = lloc_de_prova(self.tmp / 'lloc')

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
