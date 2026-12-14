"""El límit de peticions: ni escriptures sense fre ni intents d’entrada sense fi (RNF-004, RS-07).

Cada adreça pot fer un nombre d’escriptures per minut, i un nombre d’intents amb una credencial que no és
l’esperada cada cinc minuts. El que passa del límit rep un 429 amb `Retry-After` i no es fa. Llegir no es limita
mai, ni tampoc qui entra amb la credencial bona. Es prova amb peticions HTTP de veritat i amb un rellotge que la
prova mou, per no haver d’esperar.
"""

import io
import json
import tempfile
import unittest
from pathlib import Path

from servidor_de_prova import CLAU, credencial_de_prova, demana, engega, espera, lloc_de_prova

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

    def test_the_service_has_the_limits_of_the_design_unless_told_otherwise(self):
        self.assertEqual((serveix.LIMIT_ESCRIPTURES, serveix.LIMIT_ENTRADES), ((300, 60), (10, 300)))
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        servidor = serveix.Servidor(('127.0.0.1', 0), lloc_de_prova(Path(carpeta.name) / 'lloc'))
        self.addCleanup(servidor.server_close)
        self.assertEqual((servidor.escriptures.maxim, servidor.escriptures.finestra), (300, 60))
        self.assertEqual((servidor.entrades.maxim, servidor.entrades.finestra), (10, 300))


if __name__ == '__main__':
    unittest.main()
