"""L’aplicació desplegada és la que ha passat la bateria; el servidor serveix el lloc construït i en desa l’expedient.

Sliplane construeix l’aplicació a partir del repositori amb Railpack, seguint `railpack.json`, i l’engega amb
`portal/serveix.py`. Qui la valida des de fora només en rep l’adreça: la garantia que el motor que fa servir és
el provat és a la construcció. El servidor es prova de veritat, amb peticions HTTP a un lloc de prova: del lloc
només serveix el que s’ha construït, i a les carpetes de l’expedient només hi desa els fitxers de cada part del
circuit.
"""

import contextlib
import gzip
import http.client
import io
import json
import os
import re
import tarfile
import tempfile
import threading
import unittest
from base64 import b64encode
from pathlib import Path
from unittest import mock

from motor_cedial.__main__ import evaluate_module
from portal import construeix, expedient_demo, obte_pyodide, serveix

ROOT = Path(__file__).resolve().parents[1]
RAILPACK = json.loads((ROOT / 'railpack.json').read_text(encoding='utf-8'))
PORTAL = (ROOT / '.github/workflows/portal.yml').read_text(encoding='utf-8')
BATERIA = 'python -m unittest discover -s tests'
# Carpetes que no són part del repositori: les escriuen Git i les eines de construcció.
GENERADES = {'.git', '_site', '.pyodide', '__pycache__', 'node_modules'}


def obre_per_a_la_classe(cls, context):
    """Entra en un context fins que acabin les proves de la classe. És `enterClassContext`, que Python 3.9 no té."""
    valor = context.__enter__()
    cls.addClassCleanup(context.__exit__, None, None, None)
    return valor


class ConstruccioTests(unittest.TestCase):
    def test_the_site_is_built_only_after_the_whole_suite_passes(self):
        # Railpack executa les ordres en ordre i s’atura a la primera que falla: amb una prova en vermell no hi ha
        # lloc, i Sliplane deixa en marxa la versió anterior. «...» són els passos del mateix Railpack, que van
        # davant. Amb l’exigència activada, les proves del motor al navegador no es poden saltar.
        self.assertEqual(
            RAILPACK['steps']['build']['commands'],
            [
                '...',
                'python portal/obte_pyodide.py',
                'env CEDIAL_EXIGEIX_PYODIDE=1 ' + BATERIA,
                'python portal/construeix.py --sortida _site',
            ],
        )

    def test_what_is_served_is_what_was_built(self):
        self.assertEqual(RAILPACK['deploy']['startCommand'], 'python portal/serveix.py --adreca 0.0.0.0')
        self.assertEqual(serveix.LLOC, ROOT / '_site')
        self.assertEqual(serveix.LLOC, construeix.main.__globals__['ROOT'] / '_site')

    def test_it_is_built_with_the_versions_the_suite_is_run_with(self):
        self.assertEqual(RAILPACK['provider'], 'python')
        versions = RAILPACK['packages']
        self.assertEqual(set(versions), {'python', 'node'})
        self.assertIn("python-version: '%s'" % versions['python'], PORTAL)
        self.assertIn("node-version: '%s'" % versions['node'], PORTAL)

    def test_nothing_takes_the_place_of_railpack(self):
        # Sliplane construeix amb el Dockerfile si en troba un al repositori, i llavors no faria res del que diu
        # railpack.json: ni les proves ni el lloc amb el motor.
        trobats = []
        for carpeta, subcarpetes, fitxers in os.walk(ROOT):
            subcarpetes[:] = [nom for nom in subcarpetes if nom not in GENERADES]
            trobats += [
                str(Path(carpeta, nom).relative_to(ROOT))
                for nom in fitxers
                if re.match(r'(dockerfile|containerfile|(docker-)?compose\.ya?ml$)', nom, re.I)
            ]
        self.assertEqual(trobats, [])

    def test_every_published_file_is_served_with_its_exact_type(self):
        # El navegador no carrega el motor si un .mjs o el .wasm arriben amb un altre tipus.
        publicats = (
            construeix.PUBLICAT
            + construeix.MOTOR_PAGINA
            + construeix.fitxers_motor()
            + [fitxer['ruta'] for fitxer in obte_pyodide.carrega_lock()['fitxers']]
            + ['demo/dades.js', 'demo/M00/entrada.json', 'demo/M00/informe.md', 'motor/paquet.json']
        )
        self.assertEqual({Path(rel).suffix for rel in publicats} - set(serveix.TIPUS), set())
        self.assertEqual(serveix.TIPUS['.mjs'], 'text/javascript; charset=utf-8')
        self.assertEqual(serveix.TIPUS['.wasm'], 'application/wasm')


class ServidorTests(unittest.TestCase):
    USUARI, CONTRASENYA = 'validadora', 'frase de prova amb accents: àé'

    @classmethod
    def setUpClass(cls):
        obre_per_a_la_classe(cls, mock.patch.object(serveix.Peticio, 'log_message', lambda *args: None))
        tmp = Path(obre_per_a_la_classe(cls, tempfile.TemporaryDirectory()))
        cls.carpeta = tmp / 'lloc'
        cls.fitxers = {
            'index.html': '<!doctype html><title>Portada</title>' + '<p>Avaluació</p>' * 200,
            'demo/index.html': '<!doctype html><title>Demostració</title>',
            'demo/M05/informe.md': '# Qualificació\n\nÉs una proposta, no un dictamen.\n' * 20,
            'motor/treballador.mjs': 'export const motor = "a punt";\n' * 50,
            'motor/pyodide/pyodide.asm.wasm': '\0asm' + 'x' * 5000,
            'marca/clinic-barcelona.png': 'no es comprimeix',
            '.portal-cedial': 'marca del constructor',
        }
        for rel, text in cls.fitxers.items():
            (cls.carpeta / rel).parent.mkdir(parents=True, exist_ok=True)
            (cls.carpeta / rel).write_bytes(text.encode('utf-8'))
        (tmp / 'fora.md').write_text('fora del lloc', encoding='utf-8')
        cls.obert = cls.engega(None)
        cls.tancat = cls.engega(serveix.credencial({serveix.USUARI: cls.USUARI, serveix.CONTRASENYA: cls.CONTRASENYA}))

    @classmethod
    def engega(cls, credencial):
        # Aquí es prova la credencial amb molts intents seguits: el fre dels intents es prova a test_limits.py.
        limits = (serveix.Limit(*serveix.LIMIT_ESCRIPTURES), serveix.Limit(1000, 300))
        servidor = serveix.Servidor(('127.0.0.1', 0), serveix.carrega(cls.carpeta), credencial, limits=limits)
        threading.Thread(target=servidor.serve_forever, daemon=True).start()
        cls.addClassCleanup(servidor.server_close)
        cls.addClassCleanup(servidor.shutdown)
        return servidor.server_address[1]

    def demana(self, ruta, capcaleres=None, metode='GET', port=None):
        connexio = http.client.HTTPConnection('127.0.0.1', port or self.obert, timeout=10)
        try:
            connexio.request(metode, ruta, headers=capcaleres or {})
            resposta = connexio.getresponse()
            return resposta.status, resposta.headers, resposta.read()
        finally:
            connexio.close()

    def test_pages_and_engine_files_arrive_whole_and_typed(self):
        for rel, tipus in [
            ('index.html', 'text/html; charset=utf-8'),
            ('demo/M05/informe.md', 'text/plain; charset=utf-8'),
            ('motor/treballador.mjs', 'text/javascript; charset=utf-8'),
            ('motor/pyodide/pyodide.asm.wasm', 'application/wasm'),
            ('marca/clinic-barcelona.png', 'image/png'),
        ]:
            with self.subTest(fitxer=rel):
                estat, capcaleres, cos = self.demana('/' + rel)
                self.assertEqual((estat, capcaleres['Content-Type']), (200, tipus))
                self.assertEqual(cos, self.fitxers[rel].encode('utf-8'))
                self.assertEqual(capcaleres['Content-Length'], str(len(cos)))
        # Una carpeta és la seva pàgina d’entrada.
        self.assertEqual(self.demana('/')[2], self.demana('/index.html')[2])
        self.assertEqual(self.demana('/demo/?modul=M05')[2], self.fitxers['demo/index.html'].encode('utf-8'))

    def test_only_the_built_site_is_served(self):
        for ruta in [
            '/fora.md',
            '/../fora.md',
            '/%2e%2e/fora.md',
            '/demo/../../fora.md',
            '/..%2ffora.md',
            '/.portal-cedial',
            '/tests/test_cli.py',
            '/demo/M05',
            '/index.html/',
        ]:
            with self.subTest(ruta=ruta):
                estat, capcaleres, cos = self.demana(ruta)
                self.assertEqual(estat, 404)
                self.assertNotIn(b'fora del lloc', cos)

    def test_every_answer_forbids_loading_or_sending_anything_elsewhere(self):
        directives = dict(part.split(' ', 1) for part in serveix.POLITICA.split('; '))
        self.assertEqual(directives['default-src'], "'self'")
        self.assertEqual(directives['connect-src'], "'self'")
        self.assertEqual(directives['form-action'], "'none'")
        # Cap origen de fora, ni permís per executar text com a codi.
        self.assertNotRegex(serveix.POLITICA, r"https?:|\*|'unsafe-eval'")
        casos = [
            ('/', 'GET', self.obert, 200),
            ('/no-hi-es', 'GET', self.obert, 404),
            ('/demo', 'GET', self.obert, 301),
            ('/', 'POST', self.obert, 501),
            ('/', 'GET', self.tancat, 401),
            (serveix.SALUT, 'GET', self.tancat, 200),
        ]
        for ruta, metode, port, esperat in casos:
            with self.subTest(ruta=ruta, metode=metode, estat=esperat):
                estat, capcaleres, _ = self.demana(ruta, metode=metode, port=port)
                self.assertEqual(estat, esperat)
                self.assertEqual(capcaleres['Content-Security-Policy'], serveix.POLITICA)
                self.assertEqual(capcaleres['X-Content-Type-Options'], 'nosniff')
                # Qui valida ha de veure la versió desplegada, no una còpia que el navegador hagi guardat.
                self.assertEqual(capcaleres['Cache-Control'], 'no-cache')
                self.assertEqual(capcaleres['Server'].strip(), 'CEDIAL')

    def test_a_browser_that_already_has_the_file_is_not_sent_it_again(self):
        _, capcaleres, _ = self.demana('/index.html')
        etiqueta = capcaleres['ETag']
        for enviada in [etiqueta, 'W/' + etiqueta, '"una-altra", ' + etiqueta]:
            estat, _, cos = self.demana('/index.html', {'If-None-Match': enviada})
            self.assertEqual((estat, cos), (304, b''))
        # Un fitxer diferent, o una versió anterior del mateix, es torna a enviar sencer.
        self.assertNotEqual(self.demana('/demo/index.html')[1]['ETag'], etiqueta)
        self.assertEqual(self.demana('/index.html', {'If-None-Match': '"una-altra"'})[0], 200)

    def test_compressed_and_plain_answers_carry_the_same_file(self):
        for rel in ['index.html', 'motor/treballador.mjs', 'motor/pyodide/pyodide.asm.wasm', 'demo/M05/informe.md']:
            with self.subTest(fitxer=rel):
                original = self.fitxers[rel].encode('utf-8')
                _, capcaleres, cos = self.demana('/' + rel, {'Accept-Encoding': 'br, gzip;q=0.8'})
                self.assertEqual(capcaleres['Content-Encoding'], 'gzip')
                self.assertEqual(capcaleres['Vary'], 'Accept-Encoding')
                self.assertLess(len(cos), len(original))
                self.assertEqual(gzip.decompress(cos), original)
                for sense in [{}, {'Accept-Encoding': 'identity'}, {'Accept-Encoding': 'gzip;q=0'}]:
                    _, capcaleres, cos = self.demana('/' + rel, sense)
                    self.assertIsNone(capcaleres['Content-Encoding'])
                    self.assertEqual(cos, original)
        # Les dues formes del mateix fitxer no es confonen entre elles.
        self.assertNotEqual(self.demana('/', {'Accept-Encoding': 'gzip'})[1]['ETag'], self.demana('/')[1]['ETag'])
        self.assertIsNone(
            self.demana('/marca/clinic-barcelona.png', {'Accept-Encoding': 'gzip'})[1]['Content-Encoding']
        )

    def test_a_folder_without_its_final_slash_is_sent_to_the_same_site(self):
        for ruta in ['/demo', '/demo?x=//example.com']:
            with self.subTest(ruta=ruta):
                estat, capcaleres, _ = self.demana(ruta)
                self.assertEqual((estat, capcaleres['Location']), (301, '/demo/'))
        # Cap adreça, per estranya que sigui, fa que el servidor enviï el navegador a un altre lloc.
        for ruta in [
            '//example.com/demo',
            '/%2F%2Fexample.com/demo',
            '/%5Cexample.com/demo',
            '//example.com/%2e%2e/demo',
        ]:
            with self.subTest(ruta=ruta):
                self.assertIn(self.demana(ruta)[1]['Location'], [None, '/demo/'])

    def test_head_answers_as_get_without_the_file(self):
        estat, capcaleres, cos = self.demana('/index.html', metode='HEAD')
        self.assertEqual((estat, cos), (200, b''))
        self.assertEqual(capcaleres['Content-Length'], str(len(self.fitxers['index.html'].encode('utf-8'))))

    def test_with_a_password_nothing_is_served_without_it(self):
        def credencial(usuari, contrasenya):
            return {'Authorization': 'Basic ' + b64encode((usuari + ':' + contrasenya).encode('utf-8')).decode('ascii')}

        for ruta in ['/', '/motor/treballador.mjs', '/no-hi-es', '/demo']:
            for capcaleres in [
                {},
                credencial(self.USUARI, 'una altra'),
                credencial('algú', self.CONTRASENYA),
                {'Authorization': 'Bearer ' + self.CONTRASENYA},
                {'Authorization': 'Basic'},
            ]:
                with self.subTest(ruta=ruta, capcaleres=sorted(capcaleres)):
                    estat, resposta, cos = self.demana(ruta, capcaleres, port=self.tancat)
                    self.assertEqual(estat, 401)
                    self.assertIn('Basic realm=', resposta['WWW-Authenticate'])
                    self.assertNotIn(b'Portada', cos)
        estat, _, cos = self.demana('/', credencial(self.USUARI, self.CONTRASENYA), port=self.tancat)
        self.assertEqual((estat, cos), (200, self.fitxers['index.html'].encode('utf-8')))
        # La plataforma comprova que el servidor funciona sense saber la contrasenya, i no hi veu res del lloc.
        self.assertEqual(self.demana(serveix.SALUT, port=self.tancat)[::2], (200, b'ok\n'))
        self.assertEqual(self.demana(serveix.SALUT)[::2], (200, b'ok\n'))


class CarpetesTests(unittest.TestCase):
    """Les carpetes de l’expedient: cada part del circuit hi desa el que produeix i hi recull el que li cal."""

    USUARI, CONTRASENYA = 'validadora', 'frase de prova'
    ENTRADA = json.dumps(
        {'schema_version': 'cedial-m05-entrada-1.0', 'nota': 'Qualificació · l’expedient\u2028</script>'},
        ensure_ascii=False,
        indent=2,
    )

    @classmethod
    def setUpClass(cls):
        obre_per_a_la_classe(cls, mock.patch.object(serveix.Peticio, 'log_message', lambda *args: None))
        cls.tmp = Path(obre_per_a_la_classe(cls, tempfile.TemporaryDirectory()))
        lloc = cls.tmp / 'lloc'
        (lloc / 'dades').mkdir(parents=True)
        (lloc / 'index.html').write_bytes(b'<!doctype html><title>Portada</title>')
        # El lloc construït porta, a la ruta de les carpetes, un fitxer que no defineix res.
        (lloc / construeix.CARPETES).write_bytes(construeix.SENSE_CARPETES.encode('utf-8'))
        (cls.tmp / 'fora.md').write_text('fora de les carpetes', encoding='utf-8')
        cls.dades = cls.tmp / 'expedient'
        cls.magatzem = serveix.Magatzem(cls.dades)
        clau = serveix.credencial({serveix.USUARI: cls.USUARI, serveix.CONTRASENYA: cls.CONTRASENYA})
        cls.port = cls.engega(serveix.carrega(lloc), None, cls.magatzem)
        cls.tancat = cls.engega(serveix.carrega(lloc), clau, cls.magatzem)
        cls.sense = cls.engega(serveix.carrega(lloc), None, None)

    @classmethod
    def engega(cls, lloc, credencial, magatzem):
        servidor = serveix.Servidor(('127.0.0.1', 0), lloc, credencial, magatzem)
        threading.Thread(target=servidor.serve_forever, daemon=True).start()
        cls.addClassCleanup(servidor.server_close)
        cls.addClassCleanup(servidor.shutdown)
        return servidor.server_address[1]

    def setUp(self):
        self.magatzem.buida()

    def demana(self, metode, ruta, cos=None, capcaleres=None, port=None):
        connexio = http.client.HTTPConnection('127.0.0.1', port or self.port, timeout=10)
        try:
            connexio.request(metode, ruta, body=cos, headers=capcaleres or {})
            resposta = connexio.getresponse()
            return resposta.status, resposta.headers, resposta.read()
        finally:
            connexio.close()

    def desa(self, ruta, text, **opcions):
        return self.demana('PUT', ruta, text.encode('utf-8'), **opcions)[::2]

    def desats(self):
        """Fitxers que hi ha a les carpetes, de qualsevol nom: «carpeta/fitxer»."""
        return sorted(fitxer.relative_to(self.dades).as_posix() for fitxer in self.dades.rglob('*') if fitxer.is_file())

    def carpetes(self, **opcions):
        estat, capcaleres, cos = self.demana('GET', serveix.ESTAT, **opcions)
        self.assertEqual((estat, capcaleres['Content-Type']), (200, 'text/javascript; charset=utf-8'))
        text = cos.decode('ascii')
        self.assertTrue(text.startswith('window.CEDIAL_DADES = {') and text.endswith('};\n'), text[:80])
        return json.loads(text[len('window.CEDIAL_DADES = ') : -2])

    def test_there_is_one_folder_for_each_part_of_the_circuit(self):
        moduls = ['M%02d' % numero for numero in range(20)]
        self.assertEqual(sorted(serveix.CARPETES), sorted(['formulari', 'revisio'] + moduls))
        self.assertEqual(
            {serveix.CARPETES[modul] for modul in moduls[:19]},
            {('entrada.json', 'resultat.json', 'informe.md', 'resum.txt')},
        )
        # M19 escriu un dictamen o una orientació en lloc de l’informe, i la firma interna hi afegeix el dictamen
        # signat i el registre de firma (ADR-012).
        self.assertEqual(
            serveix.CARPETES['M19'],
            (
                'entrada.json',
                'resultat.json',
                'informe.md',
                'resum.txt',
                'dictamen.md',
                'orientacio.md',
                'dictamen-signat.md',
                'signatura.json',
            ),
        )
        # Les carpetes hi són des que el servidor s’engega, encara que no s’hi hagi desat res.
        self.assertEqual(
            sorted(carpeta.name for carpeta in self.dades.iterdir()), sorted([*serveix.CARPETES, serveix.SERIE])
        )
        self.assertEqual(self.desats(), [])
        buit = self.carpetes()
        self.assertEqual(
            buit,
            {
                'format': serveix.FORMAT_CARPETES,
                'limit': serveix.LIMIT,
                'carpetes': {carpeta: {} for carpeta in serveix.CARPETES},
            },
        )

    def test_each_part_stores_its_files_and_any_page_recovers_them(self):
        informe = '# Qualificació\n\nÉs una proposta, no un dictamen.\n'
        for ruta, text, tipus in [
            ('M05/entrada.json', self.ENTRADA, 'application/json; charset=utf-8'),
            ('M05/informe.md', informe, 'text/plain; charset=utf-8'),
            ('M05/resum.txt', 'M05 · apte', 'text/plain; charset=utf-8'),
            ('formulari/formulari.json', '{"respostes": {}}', 'application/json; charset=utf-8'),
            ('revisio/revisio.json', '{"fets": []}', 'application/json; charset=utf-8'),
        ]:
            with self.subTest(fitxer=ruta):
                self.assertEqual(self.desa(serveix.API + ruta, text), (200, b'desat\n'))
                # És un fitxer de la seva carpeta, amb exactament el que s’ha enviat.
                self.assertEqual((self.dades / ruta).read_bytes(), text.encode('utf-8'))
                estat, capcaleres, cos = self.demana('GET', serveix.API + ruta)
                self.assertEqual((estat, capcaleres['Content-Type'], cos), (200, tipus, text.encode('utf-8')))
                self.assertEqual(capcaleres['Content-Security-Policy'], serveix.POLITICA)
                self.assertEqual(capcaleres['Cache-Control'], 'no-cache')
                estat, capcaleres, cos = self.demana('HEAD', serveix.API + ruta)
                self.assertEqual((estat, capcaleres['Content-Length'], cos), (200, str(len(text.encode('utf-8'))), b''))
        # No queda res a mig escriure, i cada pàgina ho rep tot alhora en carregar-se.
        self.assertEqual(
            self.desats(),
            ['M05/entrada.json', 'M05/informe.md', 'M05/resum.txt', 'formulari/formulari.json', 'revisio/revisio.json'],
        )
        carpetes = self.carpetes()['carpetes']
        self.assertEqual(
            carpetes['M05'], {'entrada.json': self.ENTRADA, 'informe.md': informe, 'resum.txt': 'M05 · apte'}
        )
        self.assertEqual(
            (carpetes['formulari'], carpetes['revisio'], carpetes['M06']),
            ({'formulari.json': '{"respostes": {}}'}, {'revisio.json': '{"fets": []}'}, {}),
        )
        # Desar-hi de nou substitueix el fitxer sencer.
        self.assertEqual(self.desa(serveix.API + 'M05/entrada.json', '{}'), (200, b'desat\n'))
        self.assertEqual(self.demana('GET', serveix.API + 'M05/entrada.json')[2], b'{}')

    def test_only_m19_keeps_the_dictamen_the_orientation_and_the_signature(self):
        for ruta, tipus in [
            ('M19/dictamen.md', 'text/plain; charset=utf-8'),
            ('M19/orientacio.md', 'text/plain; charset=utf-8'),
            ('M19/dictamen-signat.md', 'text/plain; charset=utf-8'),
            ('M19/signatura.json', 'application/json; charset=utf-8'),
        ]:
            with self.subTest(fitxer=ruta):
                self.assertEqual(self.desa(serveix.API + ruta, '{}'), (200, b'desat\n'))
                estat, capcaleres, cos = self.demana('GET', serveix.API + ruta)
                self.assertEqual((estat, capcaleres['Content-Type'], cos), (200, tipus, b'{}'))
        # A la resta de mòduls, aquests noms no són a la llista: no s’hi desa res.
        for ruta in ['M05/dictamen.md', 'M18/signatura.json', 'M19/firma.json', 'M19/dictamen-signat.txt']:
            with self.subTest(fitxer=ruta):
                self.assertEqual(self.desa(serveix.API + ruta, '{}')[0], 404)
        self.assertEqual(
            self.desats(), ['M19/dictamen-signat.md', 'M19/dictamen.md', 'M19/orientacio.md', 'M19/signatura.json']
        )
        self.assertEqual(
            sorted(self.carpetes()['carpetes']['M19']),
            ['dictamen-signat.md', 'dictamen.md', 'orientacio.md', 'signatura.json'],
        )

    def test_a_file_is_removed_alone_and_the_folders_are_emptied_at_once(self):
        for ruta in ['M05/entrada.json', 'M05/resultat.json', 'M07/entrada.json', 'revisio/revisio.json']:
            self.desa(serveix.API + ruta, '{}')
        estat, capcaleres, cos = self.demana('DELETE', serveix.API + 'M05/resultat.json')
        self.assertEqual((estat, cos, capcaleres['Content-Security-Policy']), (200, b'tret\n', serveix.POLITICA))
        self.assertEqual(self.desats(), ['M05/entrada.json', 'M07/entrada.json', 'revisio/revisio.json'])
        self.assertEqual(self.demana('GET', serveix.API + 'M05/resultat.json')[0], 404)
        # Treure el que ja no hi és no és cap error: dues pàgines poden haver-ho demanat alhora.
        self.assertEqual(self.demana('DELETE', serveix.API + 'M05/resultat.json')[0], 200)
        self.assertEqual(self.demana('DELETE', serveix.API)[::2], (200, b'tret\n'))
        self.assertEqual(self.desats(), [])
        self.assertEqual(
            sorted(carpeta.name for carpeta in self.dades.iterdir()), sorted([*serveix.CARPETES, serveix.SERIE])
        )
        self.assertEqual(set(map(len, self.carpetes()['carpetes'].values())), {0})

    def test_nothing_but_the_files_of_the_circuit_can_be_stored(self):
        self.desa(serveix.API + 'M05/entrada.json', self.ENTRADA)
        for ruta in [
            '/dades/M05/altres.json',
            '/dades/M20/entrada.json',
            '/dades/m05/entrada.json',
            '/dades/M05/entrada.json/',
            '/dades/M05',
            '/dades/',
            '/dades/expedient.js',
            '/dades//entrada.json',
            '/dades/M05//entrada.json',
            '/dades/formulari/../../fora.md',
            '/dades/%2e%2e/fora.md',
            '/dades/M05/..%2f..%2ffora.md',
            '/dades/M05/%2e%2e/M06/entrada.json',
            '/dades/M05/.entrada.json.nou',
            '/dades/revisio/formulari.json',
            '/index.html',
            '/fora.md',
            '/dades',
            '/M05/entrada.json',
        ]:
            with self.subTest(ruta=ruta):
                estat, capcaleres, cos = self.demana('PUT', ruta, b'{"intrusa": true}')
                self.assertEqual(estat, 404)
                self.assertEqual(capcaleres['Content-Security-Policy'], serveix.POLITICA)
                if ruta != '/dades/':
                    self.assertEqual(self.demana('DELETE', ruta)[0], 404)
        self.assertEqual(self.desats(), ['M05/entrada.json'])
        self.assertEqual((self.tmp / 'fora.md').read_text(encoding='utf-8'), 'fora de les carpetes')
        self.assertEqual(self.demana('GET', '/index.html')[2], b'<!doctype html><title>Portada</title>')
        # La comprovació de la plataforma només es llegeix, i el servidor no accepta cap altra manera d’enviar-hi res.
        estat, capcaleres, _ = self.demana('PUT', serveix.SALUT, b'x')
        self.assertEqual((estat, capcaleres['Allow']), (405, 'GET, HEAD'))
        self.assertEqual(self.demana('DELETE', serveix.SALUT)[0], 405)
        for metode in ['POST', 'PATCH', 'OPTIONS']:
            self.assertEqual(self.demana(metode, serveix.API + 'M05/entrada.json')[0], 501)
        # El que algú deixi a les carpetes per una altra via no arriba a les pàgines: ni altres fitxers ni el que
        # no és text.
        (self.dades / 'M05/altres.json').write_text('{}', encoding='utf-8')
        (self.dades / 'M06/entrada.json').write_bytes(b'\xff\xfe')
        self.addCleanup((self.dades / 'M05/altres.json').unlink)
        carpetes = self.carpetes()['carpetes']
        self.assertEqual((sorted(carpetes['M05']), carpetes['M06']), (['entrada.json'], {}))
        self.assertEqual(self.demana('GET', serveix.API + 'M05/altres.json')[0], 404)

    def test_a_file_is_text_of_limited_size(self):
        ruta = serveix.API + 'M05/entrada.json'
        self.desa(ruta, self.ENTRADA)
        self.assertEqual(
            self.demana('PUT', ruta, b'\xff\xfe no \xe9s UTF-8')[::2],
            (400, 'A les carpetes de l’expedient només s’hi desa text UTF-8.\n'.encode('utf-8')),
        )

        def sense_cos(capcaleres):
            connexio = http.client.HTTPConnection('127.0.0.1', self.port, timeout=10)
            try:
                connexio.putrequest('PUT', ruta)
                for nom, valor in capcaleres.items():
                    connexio.putheader(nom, valor)
                connexio.endheaders()
                resposta = connexio.getresponse()
                return resposta.status, resposta.read().decode('utf-8')
            finally:
                connexio.close()

        self.assertEqual(sense_cos({}), (411, 'Cal dir la mida del fitxer.\n'))
        # Massa gran: es rebutja per la mida que anuncia, sense llegir-lo.
        self.assertEqual(
            sense_cos({'Content-Length': str(serveix.LIMIT + 1)}),
            (413, 'El fitxer és massa gran: el límit és de 1024 kB.\n'),
        )
        self.assertEqual(self.demana('GET', ruta)[2], self.ENTRADA.encode('utf-8'))
        # Fins al límit, hi cap. L’entrada més grossa de la demostració en queda molt lluny.
        self.assertEqual(self.desa(ruta, 'x' * serveix.LIMIT), (200, b'desat\n'))
        self.assertEqual((self.dades / 'M05/entrada.json').stat().st_size, serveix.LIMIT)
        mides = [
            len(json.dumps(pas[camp], ensure_ascii=False, indent=2).encode('utf-8'))
            for pas in expedient_demo.executa()
            for camp in ['entrada', 'resultat', 'informe']
        ]
        # M19, amb l’exemple de software comercial publicat: l’entrada, el resultat i el dictamen.
        entrada = json.loads((ROOT / 'exemples/M19/baix-risc.json').read_text(encoding='utf-8'))
        resultat, dictamen = evaluate_module('M19', entrada)
        mides += [
            len(json.dumps(valor, ensure_ascii=False, indent=2).encode('utf-8'))
            for valor in (entrada, resultat, dictamen)
        ]
        self.assertEqual(len(mides), 3 * len(serveix.MODULS))
        self.assertLess(max(mides) * 4, serveix.LIMIT)

    def test_all_the_folders_travel_compressed_and_no_text_can_break_the_script(self):
        self.desa(serveix.API + 'M05/entrada.json', self.ENTRADA)
        self.desa(serveix.API + 'M05/informe.md', 'Qualificació · ' * 200)
        self.assertEqual(self.carpetes()['carpetes']['M05']['entrada.json'], self.ENTRADA)
        estat, capcaleres, cos = self.demana('GET', serveix.ESTAT, capcaleres={'Accept-Encoding': 'gzip'})
        self.assertEqual((estat, capcaleres['Content-Encoding'], capcaleres['Vary']), (200, 'gzip', 'Accept-Encoding'))
        text = gzip.decompress(cos)
        self.assertEqual(text, self.demana('GET', serveix.ESTAT)[2])
        # Tot és ASCII: cap caràcter del que s’ha desat no pot acabar una línia del script.
        self.assertEqual(text.decode('ascii').count('\n'), 1)
        self.assertLess(len(cos), len(text))
        # Un fitxer sol també, si és prou llarg.
        self.assertEqual(
            self.demana('GET', serveix.API + 'M05/informe.md', capcaleres={'Accept-Encoding': 'gzip'})[1][
                'Content-Encoding'
            ],
            'gzip',
        )
        self.assertIsNone(
            self.demana('GET', serveix.API + 'M05/entrada.json', capcaleres={'Accept-Encoding': 'gzip'})[1][
                'Content-Encoding'
            ]
        )

    def test_with_a_password_the_folders_are_closed_too(self):
        ruta = serveix.API + 'M05/entrada.json'
        clau = {
            'Authorization': 'Basic '
            + b64encode((self.USUARI + ':' + self.CONTRASENYA).encode('utf-8')).decode('ascii')
        }
        for metode, on, cos in [
            ('PUT', ruta, b'{}'),
            ('GET', serveix.ESTAT, None),
            ('GET', ruta, None),
            ('DELETE', ruta, None),
            ('DELETE', serveix.API, None),
        ]:
            with self.subTest(metode=metode, ruta=on):
                estat, capcaleres, _ = self.demana(metode, on, cos, port=self.tancat)
                self.assertEqual(estat, 401)
                self.assertIn('Basic realm=', capcaleres['WWW-Authenticate'])
        self.assertEqual(self.desats(), [])
        self.assertEqual(self.demana('PUT', ruta, b'{}', clau, port=self.tancat)[0], 200)
        self.assertEqual(self.carpetes(capcaleres=clau, port=self.tancat)['carpetes']['M05'], {'entrada.json': '{}'})
        # Són les mateixes carpetes per a tothom qui entra a l’aplicació.
        self.assertEqual(self.carpetes()['carpetes']['M05'], {'entrada.json': '{}'})

    def test_without_the_folders_only_the_site_is_served(self):
        # Sense magatzem, a la ruta de les carpetes hi ha el fitxer del lloc, que no defineix res: les pàgines
        # desen l’expedient a la pestanya.
        estat, _, cos = self.demana('GET', serveix.ESTAT, port=self.sense)
        self.assertEqual((estat, cos.decode('utf-8')), (200, construeix.SENSE_CARPETES))
        self.assertNotIn('CEDIAL_DADES =', construeix.SENSE_CARPETES)
        self.assertEqual(self.demana('PUT', serveix.API + 'M05/entrada.json', b'{}', port=self.sense)[0], 404)
        self.assertEqual(self.demana('DELETE', serveix.API, port=self.sense)[0], 404)
        self.assertEqual(self.demana('GET', serveix.API + 'M05/entrada.json', port=self.sense)[0], 404)
        self.assertEqual(self.desats(), [])
        # Amb magatzem, a la mateixa ruta respon el servidor amb el que hi ha a les carpetes.
        self.assertIn(b'window.CEDIAL_DADES = {', self.demana('GET', serveix.ESTAT)[2])

    def test_what_is_stored_is_still_there_when_the_server_starts_again(self):
        self.desa(serveix.API + 'M05/entrada.json', self.ENTRADA)
        self.desa(serveix.API + 'formulari/pendent-de-revisio.txt', 'pendent')
        despres = serveix.Magatzem(self.dades).tot()
        self.assertEqual(despres['M05'], {'entrada.json': self.ENTRADA})
        self.assertEqual(despres['formulari'], {'pendent-de-revisio.txt': 'pendent'})
        self.assertEqual(despres, self.carpetes()['carpetes'])


class ArrencadaTests(unittest.TestCase):
    def test_the_folders_are_beside_the_site_unless_told_otherwise(self):
        self.assertEqual(serveix.carpeta_dades({}), ROOT / '_dades')
        self.assertEqual(serveix.carpeta_dades({serveix.CARPETA_DADES: ''}), ROOT / '_dades')
        self.assertEqual(serveix.CARPETA_DADES, 'CEDIAL_DADES')
        self.assertEqual(serveix.carpeta_dades({'CEDIAL_DADES': ' /dades '}), Path('/dades'))
        self.assertEqual(serveix.carpeta_dades({'CEDIAL_DADES': '/dades'}, Path('aqui')), Path('aqui'))
        # El que s’hi desa no és part del repositori ni del lloc.
        self.assertIn('_dades/', (ROOT / '.gitignore').read_text(encoding='utf-8').splitlines())
        self.assertNotEqual(serveix.DADES, serveix.LLOC)
        self.assertNotIn(serveix.LLOC, serveix.DADES.parents)

    def test_it_does_not_start_if_the_folders_cannot_be_written(self):
        # Si la plataforma no deixa escriure on toca, s’ha de saber en desplegar i no quan algú desa el primer fitxer.
        with tempfile.TemporaryDirectory() as tmp:
            lloc, ocupat = Path(tmp) / 'lloc', Path(tmp) / 'ocupat'
            lloc.mkdir()
            (lloc / 'index.html').write_text('<!doctype html>', encoding='utf-8')
            ocupat.write_text('un fitxer, no una carpeta', encoding='utf-8')
            with self.assertRaises(serveix.ErrorServidor) as error:
                serveix.Magatzem(ocupat / 'expedient')
            self.assertIn('No es pot escriure a la carpeta de l’expedient', str(error.exception))
            self.assertIn('CEDIAL_DADES', str(error.exception))
            sortida = io.StringIO()
            with contextlib.redirect_stderr(sortida):
                self.assertEqual(
                    serveix.main(['--lloc', str(lloc), '--dades', str(ocupat / 'expedient'), '--port', '0']), 2
                )
            # Una sola línia al registre, amb el motiu.
            (linia,) = sortida.getvalue().splitlines()
            self.assertIn('No es pot escriure a la carpeta de l’expedient', json.loads(linia)['message'])
            self.assertEqual(ocupat.read_text(encoding='utf-8'), 'un fitxer, no una carpeta')

    def test_one_variable_alone_does_not_leave_the_site_open(self):
        self.assertIsNone(serveix.credencial({}))
        self.assertIsNone(serveix.credencial({serveix.USUARI: '', serveix.CONTRASENYA: ''}))
        for entorn in [
            {serveix.USUARI: 'validadora'},
            {serveix.CONTRASENYA: 'frase de prova'},
            {serveix.USUARI: 'dos:punts', serveix.CONTRASENYA: 'frase de prova'},
        ]:
            with self.subTest(entorn=sorted(entorn)), self.assertRaises(serveix.ErrorServidor):
                serveix.credencial(entorn)

    def test_the_port_is_the_one_the_platform_gives(self):
        self.assertEqual(serveix.port_de({}), 8080)
        self.assertEqual(serveix.port_de({'PORT': '3000'}), 3000)
        for valor in ['http', '0', '70000', '-1', '80 80']:
            with self.subTest(valor=valor), self.assertRaises(serveix.ErrorServidor):
                serveix.port_de({'PORT': valor})

    def test_it_does_not_start_without_a_built_site(self):
        # Si la construcció no ha deixat el lloc, el desplegament ha de fallar: no ha de servir cap altra cosa.
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / 'README.md').write_text('no és el lloc', encoding='utf-8')
            with self.assertRaises(serveix.ErrorServidor):
                serveix.carrega(tmp)
            sortida = io.StringIO()
            with contextlib.redirect_stderr(sortida):
                self.assertEqual(serveix.main(['--lloc', tmp, '--port', '0']), 2)
            self.assertIn('no conté el lloc construït', json.loads(sortida.getvalue())['message'])
            self.assertEqual(len(sortida.getvalue().splitlines()), 1)


class InterpretTests(unittest.TestCase):
    def test_an_archive_whose_file_cannot_be_read_is_refused_and_nothing_is_written(self):
        # L’intèrpret del navegador que es desplega és el que s’ha pogut llegir i verificar sencer. Si l’arxiu
        # no dona el contingut d’un dels fitxers, no se n’escriu cap.
        contingut = b'export const versio = 1;\n'
        dades = io.BytesIO()
        with tarfile.open(fileobj=dades, mode='w:bz2') as tar:
            info = tarfile.TarInfo('pyodide/pyodide.mjs')
            info.size = len(contingut)
            tar.addfile(info, io.BytesIO(contingut))
        arxiu = dades.getvalue()
        lock = {
            'versio': '0.0.0',
            'origen': obte_pyodide.ORIGEN + '0.0.0/fals.tar.bz2',
            'prefix': 'pyodide/',
            'mida': len(arxiu),
            'sha256': obte_pyodide.sha256(arxiu),
            'fitxers': [{'ruta': 'pyodide.mjs', 'mida': len(contingut), 'sha256': obte_pyodide.sha256(contingut)}],
        }

        def obre(adreca):
            return contextlib.closing(io.BytesIO(arxiu))

        with tempfile.TemporaryDirectory() as tmp:
            desti = Path(tmp) / 'interpret'
            # tarfile torna None quan no pot donar el contingut d’un membre. Amb un arxiu de veritat no es pot
            # provocar, perquè abans ja s’ha comprovat que el membre és un fitxer normal: per això se simula.
            with mock.patch.object(tarfile.TarFile, 'extractfile', return_value=None):
                with self.assertRaises(obte_pyodide.ErrorPyodide) as error:
                    obte_pyodide.obte(desti, lock, obre=obre)
            self.assertIn('pyodide.mjs no es pot llegir', str(error.exception))
            self.assertFalse(desti.exists())
            # El mateix arxiu, quan es pot llegir, s’accepta: el rebuig era només per la lectura.
            self.assertTrue(obte_pyodide.obte(desti, lock, obre=obre))
            self.assertEqual((desti / 'pyodide.mjs').read_bytes(), contingut)


if __name__ == '__main__':
    unittest.main()
