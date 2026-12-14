"""El límit de peticions: ni escriptures sense fre ni intents d’entrada sense fi (RNF-004, RS-07).

Cada adreça pot fer un nombre d’escriptures per minut, i un nombre d’intents amb una credencial que no és
l’esperada cada cinc minuts. El que passa del límit rep un 429 amb `Retry-After` i no es fa. Llegir no es limita
mai, ni tampoc qui entra amb la credencial bona. Es prova amb peticions HTTP de veritat i amb un rellotge que la
prova mou, per no haver d’esperar.
"""

import contextlib
import io
import json
import os
import socket
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from servidor_de_prova import CLAU, credencial_de_prova, demana, engega, envia_tal_qual, espera, lloc_de_prova

from portal import auditoria, serveix

ENTRADA = serveix.API + 'M05/entrada.json'
# Una credencial que no és l’esperada: «no:no».
DOLENTA = {'Authorization': 'Basic bm86bm8='}


class LimitsTests(unittest.TestCase):
    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.tmp = Path(carpeta.name)
        self.dades = self.tmp / 'expedient'
        self.sortida = io.StringIO()
        # El rellotge de la prova: només avança quan la prova ho diu.
        self.ara = 1000.0
        self.servidor = engega(
            self.addCleanup,
            lloc_de_prova(self.tmp / 'lloc'),
            credencial=credencial_de_prova(),
            magatzem=serveix.Magatzem(self.dades),
            auditoria=auditoria.Auditoria(self.dades),
            registre=serveix.Registre(self.sortida, 'proves', 'v-prova', 'DEBUG'),
            # Tres escriptures per minut i dos intents fallits cada cinc minuts.
            limits=(serveix.Limit(3, 60, self.rellotge), serveix.Limit(2, 300, self.rellotge)),
        )

    def rellotge(self):
        return self.ara

    def demana(self, metode, ruta, cos=None, capcaleres=CLAU):
        estat, capcaleres, cos = demana(self.servidor, metode, ruta, cos, capcaleres)
        return estat, capcaleres.get('X-Error-Code'), capcaleres.get('Retry-After')

    def registres(self):
        fitxer = self.dades / '.auditoria' / 'registre.jsonl'
        return [json.loads(linia) for linia in fitxer.read_text(encoding='utf-8').splitlines()]

    def test_the_write_after_the_last_allowed_is_refused_and_not_done(self):
        for cos in (b'1', b'2', b'3'):
            self.assertEqual(self.demana('PUT', ENTRADA, cos), (200, None, None))
        self.assertEqual(self.demana('PUT', ENTRADA, b'4'), (429, 'LIM-429', '60'))
        self.assertEqual(self.demana('DELETE', ENTRADA), (429, 'LIM-429', '60'))
        self.assertEqual(self.demana('DELETE', serveix.API), (429, 'LIM-429', '60'))
        self.assertEqual((self.dades / 'M05' / 'entrada.json').read_bytes(), b'3')
        # El que es refusa no s’anota a l’auditoria: si no, omplir-la seria tan fàcil com insistir.
        self.assertEqual([registre['accio'] for registre in self.registres()], ['desa'] * 3)

    def test_the_window_slides_and_the_answer_says_how_long_to_wait(self):
        for moment in (1000.0, 1020.0, 1040.0):
            self.ara = moment
            self.assertEqual(self.demana('PUT', ENTRADA, b'{}')[0], 200)
        self.ara = 1050.0
        # La primera escriptura surt de la finestra al segon 1060: falten deu segons.
        self.assertEqual(self.demana('PUT', ENTRADA, b'{}'), (429, 'LIM-429', '10'))
        self.ara = 1059.2
        self.assertEqual(self.demana('PUT', ENTRADA, b'{}'), (429, 'LIM-429', '1'))
        self.ara = 1060.0
        self.assertEqual(self.demana('PUT', ENTRADA, b'{}'), (200, None, None))
        # I ara la que s’ha de fer vella és la del segon 1020.
        self.assertEqual(self.demana('PUT', ENTRADA, b'{}'), (429, 'LIM-429', '20'))

    def test_a_rejected_write_counts_too(self):
        # Un fitxer que es rebutja també s’anota a l’auditoria: també ha de tenir fre.
        for _ in range(3):
            self.assertEqual(self.demana('PUT', ENTRADA, b'\xff\xfe')[0], 400)
        self.assertEqual(self.demana('PUT', ENTRADA, b'\xff\xfe')[0], 429)
        self.assertEqual(len(self.registres()), 3)

    def test_reading_is_never_limited(self):
        for _ in range(4):
            self.demana('PUT', ENTRADA, b'{}')
        for ruta in ('/', serveix.ESTAT, ENTRADA, serveix.METRIQUES):
            for _ in range(5):
                self.assertEqual(self.demana('GET', ruta)[0], 200, ruta)
        for _ in range(5):
            self.assertEqual(self.demana('GET', serveix.SALUT, capcaleres={})[0], 200)

    def test_after_too_many_failed_attempts_a_wrong_credential_is_refused(self):
        self.assertEqual(self.demana('GET', '/', capcaleres=DOLENTA), (401, 'AUT-401', None))
        self.ara = 1100.0
        self.assertEqual(self.demana('PUT', ENTRADA, b'{}', DOLENTA), (401, 'AUT-401', None))
        self.ara = 1200.0
        # El tercer intent en cinc minuts: fins que el primer no es fa vell (segon 1300), no se’n mira cap més.
        self.assertEqual(self.demana('GET', '/', capcaleres=DOLENTA), (429, 'LIM-429', '100'))
        self.assertEqual(self.demana('GET', serveix.METRIQUES, capcaleres=DOLENTA), (429, 'LIM-429', '100'))
        estat, capcaleres, _ = demana(self.servidor, 'GET', '/', None, DOLENTA)
        # Un 429 no demana la contrasenya: el navegador no la torna a preguntar.
        self.assertEqual((estat, capcaleres.get('WWW-Authenticate')), (429, None))
        # Qui té la credencial bona entra igualment, i qui encara no n’ha enviat cap rep la pregunta de sempre.
        self.assertEqual(self.demana('GET', '/'), (200, None, None))
        self.assertEqual(self.demana('GET', '/', capcaleres={}), (401, 'AUT-401', None))
        self.ara = 1300.0
        self.assertEqual(self.demana('GET', '/', capcaleres=DOLENTA), (401, 'AUT-401', None))
        # A l’auditoria hi ha els intents que s’han mirat, no els que s’han refusat sense mirar.
        self.assertEqual([registre['accio'] for registre in self.registres()], ['autenticacio_fallida'] * 3)

    def test_what_is_refused_is_counted_and_logged(self):
        for _ in range(5):
            self.demana('PUT', ENTRADA, b'{}')
        for _ in range(3):
            self.demana('GET', '/', capcaleres=DOLENTA)
        linies = espera(
            lambda: len(self.sortida.getvalue().splitlines()) >= 13 and self.sortida.getvalue().splitlines()
        )
        refusades = [linia for linia in map(json.loads, linies) if linia.get('error_code') == 'LIM-429']
        self.assertEqual([(linia['level'], linia['status']) for linia in refusades], [('WARN', 429)] * 3)
        self.assertEqual({linia['operation'] for linia in refusades}, {'carpetes.desa', 'lloc.llegeix'})
        _, _, metriques = demana(self.servidor, 'GET', serveix.METRIQUES, None, CLAU)
        text = metriques.decode('utf-8')
        self.assertIn('\ncedial_peticions_limitades_total 3\n', text)
        self.assertIn('\ncedial_errors_total{codi="LIM-429"} 3\n', text)
        # Un intent que es refusa sense mirar també és un intent amb una credencial que no és l’esperada.
        self.assertIn('\ncedial_autenticacions_fallides_total 3\n', text)


class LimitTests(unittest.TestCase):
    def setUp(self):
        self.ara = 0.0

    def rellotge(self):
        return self.ara

    def test_each_address_has_its_own_count(self):
        limit = serveix.Limit(2, 60, self.rellotge)
        self.assertEqual([limit.passa('a'), limit.passa('a'), limit.passa('a')], [0, 0, 60])
        self.assertEqual(limit.passa('b'), 0)

    def test_the_wait_is_whole_seconds_and_never_zero_while_refused(self):
        limit = serveix.Limit(1, 60, self.rellotge)
        self.assertEqual(limit.passa('a'), 0)
        self.ara = 59.99
        self.assertEqual(limit.passa('a'), 1)
        self.ara = 60.0
        self.assertEqual(limit.passa('a'), 0)

    def test_what_is_refused_does_not_lengthen_the_wait(self):
        limit = serveix.Limit(1, 60, self.rellotge)
        limit.passa('a')
        for moment in (10.0, 20.0, 30.0):
            self.ara = moment
            self.assertEqual(limit.passa('a'), 60 - int(moment))
        self.ara = 60.0
        self.assertEqual(limit.passa('a'), 0)

    def test_the_table_of_addresses_cannot_grow_without_bound(self):
        limit = serveix.Limit(1, 60, self.rellotge, adreces=3)
        for adreca in 'abcde':
            self.assertEqual(limit.passa(adreca), 0)
        self.assertEqual(len(limit.fets), 3)
        # Les que es recorden són les darreres que s’han vist: la «e» segueix limitada i la «a» s’ha oblidat.
        self.assertEqual((limit.passa('e'), limit.passa('a')), (60, 0))

    def test_an_address_still_inside_its_window_is_not_forgotten_before_one_that_is_out(self):
        limit = serveix.Limit(1, 60, self.rellotge, adreces=2)
        self.assertEqual(limit.passa('vella'), 0)
        self.ara = 40.0
        self.assertEqual(limit.passa('recent'), 0)
        self.ara = 50.0
        # La «vella» insisteix: és la que s’ha vist més tard, però el seu fet és el més antic.
        self.assertEqual(limit.passa('vella'), 10)
        self.ara = 61.0
        # Cal fer lloc: s’oblida la «vella», que ja ha sortit de la finestra, i no la «recent», que encara hi és.
        self.assertEqual(limit.passa('nova'), 0)
        self.assertEqual(limit.passa('recent'), 39)

    def test_the_service_has_the_limits_of_the_design_unless_told_otherwise(self):
        self.assertEqual((serveix.LIMIT_ESCRIPTURES, serveix.LIMIT_ENTRADES), ((300, 60), (10, 300)))
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        servidor = serveix.Servidor(('127.0.0.1', 0), lloc_de_prova(Path(carpeta.name) / 'lloc'))
        self.addCleanup(servidor.server_close)
        self.assertEqual((servidor.escriptures.maxim, servidor.escriptures.finestra), (300, 60))
        self.assertEqual((servidor.entrades.maxim, servidor.entrades.finestra), (10, 300))
        self.assertEqual(servidor.temps_connexio, 30)


class TempsMaximTests(unittest.TestCase):
    """Una petició que no acaba d’arribar no pot tenir un fil del servidor ocupat sense fi."""

    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.tmp = Path(carpeta.name)
        self.sortida = io.StringIO()
        self.servidor = engega(
            self.addCleanup,
            lloc_de_prova(self.tmp / 'lloc'),
            magatzem=serveix.Magatzem(self.tmp / 'expedient'),
            registre=serveix.Registre(self.sortida, 'proves', 'v-prova', 'DEBUG'),
        )
        # Tres dècimes en lloc de trenta segons, per no haver d’esperar.
        self.servidor.temps_connexio = 0.3

    def linies(self):
        return [json.loads(linia) for linia in espera(lambda: self.sortida.getvalue().splitlines())]

    def test_a_file_that_does_not_arrive_whole_in_time_is_answered_and_closed(self):
        resposta = envia_tal_qual(
            self.servidor, b'PUT /dades/M05/entrada.json HTTP/1.1\r\nHost: prova\r\nContent-Length: 10\r\n\r\n{"a'
        )
        capcalera, _, cos = resposta.partition(b'\r\n\r\n')
        self.assertRegex(capcalera.decode('iso-8859-1'), r'^HTTP/1\.[01] 408 ')
        self.assertIn(b'X-Error-Code: PET-408', capcalera)
        self.assertIn('ha trigat massa', cos.decode('utf-8'))
        self.assertFalse((self.tmp / 'expedient' / 'M05' / 'entrada.json').exists())
        (linia,) = self.linies()
        self.assertEqual(
            (linia['level'], linia['status'], linia['error_code'], linia['operation']),
            ('WARN', 408, 'PET-408', 'peticio'),
        )

    def test_headers_that_do_not_arrive_whole_in_time_are_answered_and_closed(self):
        resposta = envia_tal_qual(self.servidor, b'GET / HTTP/1.1\r\nHost: prova\r\nX-A-Mitges: ')
        self.assertRegex(resposta.decode('iso-8859-1'), r'^HTTP/1\.[01] 408 ')
        self.assertIn(b'X-Error-Code: PET-408', resposta)
        (linia,) = self.linies()
        self.assertEqual((linia['level'], linia['status'], linia['error_code']), ('WARN', 408, 'PET-408'))

    def test_a_connection_that_says_nothing_is_closed_without_an_answer(self):
        # Encara no se sap ni quin HTTP parla: no hi ha res a respondre. En queda una línia al registre.
        self.assertEqual(envia_tal_qual(self.servidor, b''), b'')
        (linia,) = self.linies()
        self.assertEqual((linia['level'], linia['operation']), ('WARN', 'peticio'))
        self.assertNotIn('status', linia)

    def test_a_request_that_arrives_in_time_is_not_affected(self):
        self.assertEqual(demana(self.servidor, 'PUT', '/dades/M05/entrada.json', b'{}')[0], 200)
        self.assertEqual(demana(self.servidor, 'GET', '/')[0], 200)

    def gota_a_gota(self, principi, segons=3.0):
        """Envia el principi d’una petició i després un octet cada cinc centèsimes, sense parar. Torna el que el
        servidor ha respost i quant ha trigat a tallar."""
        inici, rebut = time.monotonic(), b''
        with socket.create_connection(('127.0.0.1', self.servidor.server_address[1]), timeout=5) as connexio:
            connexio.sendall(principi)
            connexio.settimeout(0.05)
            while time.monotonic() - inici < segons:
                try:
                    connexio.sendall(b'a')
                    tros = connexio.recv(65536)
                except (socket.timeout, TimeoutError):
                    continue
                except OSError:
                    break
                if not tros:
                    break
                rebut += tros
        return rebut, time.monotonic() - inici

    def test_headers_that_arrive_drop_by_drop_do_not_hold_the_thread_past_the_limit(self):
        # Cada octet arriba molt abans que s’esgoti el temps: el que compta és que la petició no acaba d’arribar.
        resposta, durada = self.gota_a_gota(b'GET / HTTP/1.1\r\nHost: prova\r\nX-Gota: ')
        self.assertRegex(resposta.decode('iso-8859-1'), r'^HTTP/1\.[01] 408 ')
        self.assertIn(b'X-Error-Code: PET-408', resposta)
        self.assertLess(durada, 2)
        (linia,) = self.linies()
        self.assertEqual((linia['level'], linia['status'], linia['error_code']), ('WARN', 408, 'PET-408'))

    def test_a_file_that_arrives_drop_by_drop_does_not_hold_the_thread_past_the_limit(self):
        resposta, durada = self.gota_a_gota(
            b'PUT /dades/M05/entrada.json HTTP/1.1\r\nHost: prova\r\nContent-Length: 1000\r\n\r\n'
        )
        self.assertRegex(resposta.decode('iso-8859-1'), r'^HTTP/1\.[01] 408 ')
        self.assertLess(durada, 2)
        self.assertFalse((self.tmp / 'expedient' / 'M05' / 'entrada.json').exists())

    def fitxer_gran(self, megues):
        gran = os.urandom(megues * 1024 * 1024)
        (self.tmp / 'lloc' / 'gran.bin').write_bytes(gran)
        self.servidor.lloc = serveix.carrega(self.tmp / 'lloc')
        return gran

    def test_the_limit_is_for_what_arrives_not_for_what_is_sent(self):
        # Un fitxer gran que algú es baixa a poc a poc, sense parar: triga més que el temps màxim i arriba sencer.
        gran = self.fitxer_gran(24)
        self.servidor.temps_connexio = 0.5
        inici, rebut = time.monotonic(), bytearray()
        with socket.create_connection(('127.0.0.1', self.servidor.server_address[1]), timeout=5) as connexio:
            connexio.sendall(b'GET /gran.bin HTTP/1.1\r\nHost: prova\r\nConnection: close\r\n\r\n')
            while True:
                tros = connexio.recv(128 * 1024)
                if not tros:
                    break
                rebut += tros
                time.sleep(0.008)
        self.assertGreater(time.monotonic() - inici, self.servidor.temps_connexio * 2)
        capcalera, _, cos = bytes(rebut).partition(b'\r\n\r\n')
        self.assertRegex(capcalera.decode('iso-8859-1'), r'^HTTP/1\.[01] 200 ')
        self.assertEqual(len(cos), len(gran))
        self.assertEqual(cos, gran)

    def test_a_large_file_is_sent_in_pieces_so_each_piece_has_its_own_time(self):
        # `sendall` compta el temps màxim per a tot el que se li dona: un fitxer gran donat d’un sol cop s’hauria
        # d’acabar de baixar en trenta segons. Donat a trossos, cada tros té el seu temps.
        gran = self.fitxer_gran(4)
        trossos = []

        class Espia(serveix.Peticio):
            def setup(self):
                super().setup()
                escriu = self.wfile.write

                def anota(dades):
                    trossos.append(len(dades))
                    return escriu(dades)

                self.wfile.write = anota

        self.servidor.RequestHandlerClass = Espia
        estat, _, cos = demana(self.servidor, 'GET', '/gran.bin')
        self.assertEqual((estat, cos), (200, gran))
        self.assertLessEqual(max(trossos), 1024 * 1024)
        self.assertGreaterEqual(sum(trossos), len(gran))


class CuaTests(unittest.TestCase):
    """Moltes connexions que arriben de cop han de poder esperar torn: el servidor no en pot rebutjar (RNF-003)."""

    def test_sixty_connections_at_once_are_not_refused(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        # No s’atén cap connexió: totes es queden a la cua del sistema, que és el que es vol veure.
        servidor = serveix.Servidor(('127.0.0.1', 0), lloc_de_prova(Path(carpeta.name) / 'lloc'))
        self.addCleanup(servidor.server_close)
        connexions = []
        self.addCleanup(lambda: [connexio.close() for connexio in connexions])
        for _ in range(60):
            connexions.append(socket.create_connection(('127.0.0.1', servidor.server_address[1]), timeout=3))
        self.assertEqual(len(connexions), 60)


class LimitDeLEntornTests(unittest.TestCase):
    """Quantes escriptures per minut pot fer cada adreça es pot fixar en desplegar, sense tocar el codi."""

    def test_without_the_variable_the_write_limit_is_the_one_of_the_design(self):
        self.assertIsNone(serveix.limits_de({}))
        self.assertIsNone(serveix.limits_de({'CEDIAL_ESCRIPTURES_PER_MINUT': '  '}))
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        servidor = serveix.Servidor(('127.0.0.1', 0), lloc_de_prova(Path(carpeta.name) / 'lloc'))
        self.addCleanup(servidor.server_close)
        self.assertEqual((servidor.escriptures.maxim, servidor.escriptures.finestra), (300, 60))

    def test_the_write_limit_can_be_set_from_the_environment(self):
        escriptures, entrades = serveix.limits_de({'CEDIAL_ESCRIPTURES_PER_MINUT': ' 1200 '})
        self.assertEqual((escriptures.maxim, escriptures.finestra), (1200, 60))
        # Els intents d’entrada fallits no es toquen: segueixen sent els del disseny.
        self.assertEqual((entrades.maxim, entrades.finestra), serveix.LIMIT_ENTRADES)

    def test_a_service_started_with_the_variable_brakes_at_that_number(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        tmp = Path(carpeta.name)
        servidor = engega(
            self.addCleanup,
            lloc_de_prova(tmp / 'lloc'),
            magatzem=serveix.Magatzem(tmp / 'expedient'),
            limits=serveix.limits_de({'CEDIAL_ESCRIPTURES_PER_MINUT': '2'}),
        )
        estats = [demana(servidor, 'PUT', '/dades/M05/entrada.json', b'{}')[0] for _ in range(3)]
        self.assertEqual(estats, [200, 200, 429])

    def test_a_write_limit_that_is_not_a_number_stops_the_service_from_starting(self):
        for valor in ('molts', '0', '-5', '1.5', '100001', '\u00b2', '1e3'):
            with self.subTest(valor=valor):
                with self.assertRaises(serveix.ErrorServidor) as error:
                    serveix.limits_de({'CEDIAL_ESCRIPTURES_PER_MINUT': valor})
                self.assertIn('CEDIAL_ESCRIPTURES_PER_MINUT', str(error.exception))
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        lloc_de_prova(Path(carpeta.name) / 'lloc')
        sortida = io.StringIO()
        entorn = {'CEDIAL_ESCRIPTURES_PER_MINUT': 'molts'}
        with (
            mock.patch.dict('os.environ', entorn),
            mock.patch('sys.stderr', sortida),
            # Si el servei arribés a engegar-se, que no es quedi atenent peticions: la prova ha de fallar, no penjar-se.
            mock.patch.object(serveix.Servidor, 'serve_forever', side_effect=KeyboardInterrupt),
            mock.patch.object(serveix.signal, 'signal'),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            lloc, dades = Path(carpeta.name) / 'lloc', Path(carpeta.name) / 'expedient'
            codi = serveix.main(['--lloc', str(lloc), '--dades', str(dades), '--port', '0'])
        self.assertEqual(codi, 2)
        linia = json.loads(sortida.getvalue().splitlines()[-1])
        self.assertEqual((linia['error_code'], linia['operation']), ('ENG-001', 'servei.engega'))
        self.assertIn('CEDIAL_ESCRIPTURES_PER_MINUT', linia['message'])

    def test_a_port_written_with_digits_that_are_not_a_number_is_refused_cleanly(self):
        # «²» és un dígit per a `str.isdigit` i no és un número per a `int`: abans acabava en una traça.
        with self.assertRaises(serveix.ErrorServidor):
            serveix.port_de({'PORT': '\u00b2'})


class OrigenTests(unittest.TestCase):
    def test_no_answer_opens_the_service_to_pages_of_another_origin(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        tmp = Path(carpeta.name)
        servidor = engega(self.addCleanup, lloc_de_prova(tmp / 'lloc'), magatzem=serveix.Magatzem(tmp / 'expedient'))
        origen = {'Origin': 'https://un-altre-lloc.example', 'Access-Control-Request-Method': 'PUT'}
        estats = []
        for metode, ruta, cos in (
            ('GET', '/', None),
            ('GET', serveix.ESTAT, None),
            ('PUT', ENTRADA, b'{}'),
            ('DELETE', ENTRADA, None),
            ('OPTIONS', ENTRADA, None),
            ('GET', '/no-hi-es', None),
        ):
            estat, capcaleres, _ = demana(servidor, metode, ruta, cos, origen)
            estats.append(estat)
            self.assertEqual([nom for nom in capcaleres if nom.lower().startswith('access-control-')], [], ruta)
        # La pregunta prèvia que fa un navegador des d’un altre lloc (OPTIONS) no té resposta que l’autoritzi.
        self.assertEqual(estats, [200, 200, 200, 200, 501, 404])


if __name__ == '__main__':
    unittest.main()
