"""La sèrie de canvis de la correcció de les regles al servidor (T-024, P-005, ADR-011).

Cada canvi que fa una persona revisora a la pàgina de regles és un md, `regles/canvi-NNNN.md`. La sèrie només
creix: s’hi afegeix el número següent, no se sobreescriu ni es treu res, i buidar l’expedient no la toca.
"""

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from servidor_de_prova import demana, engega, envia_tal_qual, lloc_de_prova

from portal import auditoria, construeix, serveix

CANVI = '# Canvi 0001 de la correcció de les regles\n\nAprovada la regla M05-R03 · «l’expedient»\n'


class SerieTests(unittest.TestCase):
    """El que el servidor fa amb `regles/canvi-NNNN.md` i amb `dades/regles.js`."""

    @classmethod
    def setUpClass(cls):
        patch = mock.patch.object(serveix.Peticio, 'log_message', lambda *args: None)
        patch.start()
        cls.addClassCleanup(patch.stop)
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.tmp = Path(tmp.name)

    def setUp(self):
        self.dades = Path(tempfile.mkdtemp(dir=self.tmp))
        self.magatzem = serveix.Magatzem(self.dades)
        self.servidor = engega(
            self.addCleanup,
            lloc_de_prova(Path(tempfile.mkdtemp(dir=self.tmp))),
            magatzem=self.magatzem,
            auditoria=auditoria.Auditoria(self.dades),
        )

    def demana(self, metode, ruta, cos=None):
        return demana(self.servidor, metode, ruta, cos)

    def desa(self, numero, text=CANVI):
        estat, capcaleres, _ = self.demana('PUT', '/dades/regles/canvi-%04d.md' % numero, text.encode('utf-8'))
        return estat, capcaleres.get(serveix.CODI_ERROR)

    def serie(self):
        estat, capcaleres, cos = self.demana('GET', '/dades/regles.js')
        self.assertEqual((estat, capcaleres['Content-Type']), (200, 'text/javascript; charset=utf-8'))
        text = cos.decode('ascii')
        inici = 'window.CEDIAL_CANVIS_REGLES = '
        self.assertTrue(text.startswith(inici) and text.endswith(';\n'), text[:80])
        return json.loads(text[len(inici) : -2])

    def auditats(self):
        fitxer = auditoria.fitxer_de(self.dades)
        linies = fitxer.read_text(encoding='utf-8').splitlines() if fitxer.exists() else []
        return [(registre['accio'], registre['recurs'], registre['estat']) for registre in map(json.loads, linies)]

    def test_the_next_change_is_stored_and_read_back_as_it_was_sent(self):
        self.assertEqual(self.desa(1), (200, None))
        estat, capcaleres, cos = self.demana('GET', '/dades/regles/canvi-0001.md')
        self.assertEqual(
            (estat, capcaleres['Content-Type'], cos.decode('utf-8')), (200, 'text/plain; charset=utf-8', CANVI)
        )
        self.assertEqual(self.desa(2, CANVI.replace('0001', '0002')), (200, None))
        self.assertEqual(sorted(p.name for p in (self.dades / 'regles').iterdir()), ['canvi-0001.md', 'canvi-0002.md'])

    def test_a_change_never_overwrites_another_nor_leaves_a_gap(self):
        self.assertEqual(self.desa(1), (200, None))
        self.assertEqual(self.desa(1, 'un altre text'), (409, 'DAD-409'))
        self.assertEqual(self.desa(3), (409, 'DAD-409'))
        self.assertEqual(self.desa(0), (404, 'DAD-404'))
        self.assertEqual((self.dades / 'regles' / 'canvi-0001.md').read_text(encoding='utf-8'), CANVI)
        self.assertEqual(sorted(p.name for p in (self.dades / 'regles').iterdir()), ['canvi-0001.md'])

    def test_a_change_cannot_be_removed_and_emptying_the_case_keeps_the_series(self):
        self.assertEqual(self.desa(1), (200, None))
        estat, capcaleres, _ = self.demana('DELETE', '/dades/regles/canvi-0001.md')
        self.assertEqual((estat, capcaleres[serveix.CODI_ERROR]), (405, 'DAD-405'))
        # Un 405 diu què s’hi pot fer: llegir-lo i desar el següent (RFC 9110 §15.5.6).
        self.assertEqual(capcaleres['Allow'], 'GET, HEAD, PUT')
        self.assertEqual(self.demana('PUT', '/dades/revisio/revisio.json', b'{}')[0], 200)
        self.assertEqual(self.demana('DELETE', '/dades/')[0], 200)
        self.assertFalse((self.dades / 'revisio' / 'revisio.json').exists())
        self.assertEqual(self.serie()['canvis'], {'canvi-0001.md': CANVI})

    def test_the_rules_page_receives_the_whole_series_in_order(self):
        self.assertEqual(
            self.serie(), {'canvis': {}, 'format': 'cedial-canvis-regles-1.0', 'limit': serveix.LIMIT, 'maxim': 9999}
        )
        for numero in range(1, 12):
            self.assertEqual(self.desa(numero, CANVI.replace('0001', '%04d' % numero)), (200, None))
        canvis = self.serie()['canvis']
        self.assertEqual(list(canvis), ['canvi-%04d.md' % numero for numero in range(1, 12)])
        self.assertEqual(canvis['canvi-0011.md'], CANVI.replace('0001', '0011'))
        # Les altres pàgines no la carreguen: l’estat de l’expedient no canvia.
        estat, _, cos = self.demana('GET', serveix.ESTAT)
        self.assertEqual(estat, 200)
        self.assertNotIn('regles', json.loads(cos.decode('ascii')[len('window.CEDIAL_DADES = ') : -2])['carpetes'])

    def test_names_outside_the_pattern_are_not_files_of_the_series(self):
        for ruta in [
            '/dades/regles/canvi-1.md',
            '/dades/regles/canvi-00001.md',
            '/dades/regles/canvi-0001.json',
            '/dades/regles/Canvi-0001.md',
            '/dades/regles/correccio.md',
            '/dades/regles/../revisio/revisio.json',
            '/dades/M05/canvi-0001.md',
            '/dades/regles',
        ]:
            with self.subTest(ruta=ruta):
                estat, capcaleres, _ = self.demana('PUT', ruta, b'text')
                self.assertEqual((estat, capcaleres[serveix.CODI_ERROR]), (404, 'DAD-404'))
        self.assertEqual(list((self.dades / 'regles').iterdir()), [])

    def test_a_change_has_the_limits_of_every_other_file(self):
        self.assertEqual(
            self.demana('PUT', '/dades/regles/canvi-0001.md', b'\xff\xfe')[1][serveix.CODI_ERROR], 'DAD-400-UTF8'
        )
        # La mida es declara i el cos no s’envia: el servidor el refusa abans de llegir-lo i tanca la connexió, i un
        # client que encara l’estigués enviant en perdria la resposta.
        gran = 'PUT /dades/regles/canvi-0001.md HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Length: %d\r\n\r\n'
        resposta = envia_tal_qual(self.servidor, (gran % (serveix.LIMIT + 1)).encode('ascii'))
        self.assertIn(('\r\n%s: DAD-413\r\n' % serveix.CODI_ERROR).encode('ascii'), resposta)
        self.assertEqual(list((self.dades / 'regles').iterdir()), [])
        self.assertEqual(self.desa(1), (200, None))

    def test_every_change_stored_or_refused_is_audited(self):
        self.assertEqual(self.desa(1), (200, None))
        self.assertEqual(self.desa(1), (409, 'DAD-409'))
        self.assertEqual(self.demana('DELETE', '/dades/regles/canvi-0001.md')[0], 405)
        self.assertEqual(
            self.auditats(),
            [
                ('desa', 'regles/canvi-0001.md', 200),
                ('desa', 'regles/canvi-0001.md', 409),
                ('treu', 'regles/canvi-0001.md', 405),
            ],
        )

    def test_without_folders_the_series_is_not_served(self):
        sense = engega(self.addCleanup, lloc_de_prova(Path(tempfile.mkdtemp(dir=self.tmp))))
        self.assertEqual(demana(sense, 'PUT', '/dades/regles/canvi-0001.md', b'text')[0], 404)
        estat, _, cos = demana(sense, 'GET', '/dades/regles.js')
        self.assertEqual(estat, 404, cos[:80])


class LlocTests(unittest.TestCase):
    """El lloc construït porta un `dades/regles.js` que no defineix res: el reben les pàgines si no hi ha carpetes."""

    def test_the_site_with_the_engine_has_an_empty_series_script(self):
        # L’intèrpret no fa falta per saber quins fitxers hi afegeix el lloc amb motor.
        with mock.patch.object(construeix.obte_pyodide, 'verifica', return_value={}):
            fitxers = construeix.lloc_motor(lock={'versio': 'prova', 'python': 'prova'})
        self.assertEqual(serveix.SERIE_REGLES, '/' + construeix.SERIE_REGLES)
        script = fitxers[construeix.SERIE_REGLES].decode('utf-8')
        self.assertTrue(all(linia.startswith('//') for linia in script.splitlines()), script)
        self.assertNotIn('CEDIAL_CANVIS_REGLES =', script)


if __name__ == '__main__':
    unittest.main()
