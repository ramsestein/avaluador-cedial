"""La pàgina de regles (P-005, T-025): cada regla de les taules de decisió explicada a un jurista.

Comprova que cada regla té una explicació sense termes tècnics, que el catàleg que carrega la pàgina surt de les
taules sense canviar-les i està al dia, i que la pàgina mostra, per a cada regla, d’on surten les dades, què s’ha
de revisar, què en fa el motor i la redacció de la taula. La pàgina s’executa amb el DOM mínim
(`tests/dom_minim.js`).
"""

import importlib.util
import json
import re
import subprocess
import sys
import unittest
from html import escape
from pathlib import Path
from unittest import mock

from portal import construeix

ROOT = Path(__file__).resolve().parents[1]
DOM = ROOT / 'tests' / 'dom_minim.js'
PAGINA = 'regles/index.html'
CATALEG = 'regles/cataleg-regles.js'
MODULS = ['M%02d' % numero for numero in range(19)]
# Paraules del codi i de les taules que un jurista no ha de llegir a l’explicació: estats en majúscules,
# camps amb valor i valors de programació.
TECNIC = re.compile(r'\b[A-Z]{3,}_[A-Z_]+\b|\b[a-z]+_[a-z_]+\b|=\s*(?:true|false)|\b(?:null|true|false)\b')


def taules():
    """Mòdul → les regles de la seva taula de decisió, en ordre."""
    regles = {}
    for taula in sorted((ROOT / 'disseny').glob('M*/taules-decisio.json')):
        regles[taula.parent.name[:3]] = json.loads(taula.read_text(encoding='utf-8')).get('regles', [])
    return regles


def explicacions():
    return json.loads((ROOT / 'regles/explicacions.json').read_text(encoding='utf-8'))


def generador():
    especificacio = importlib.util.spec_from_file_location('genera_cataleg', ROOT / 'regles/genera-cataleg.py')
    modul = importlib.util.module_from_spec(especificacio)
    especificacio.loader.exec_module(modul)
    return modul


def cataleg_de(text):
    return json.loads(text.split(' = ', 1)[1].rstrip().rstrip(';'))


def escrita(fitxers=None, accions=()):
    """La pàgina de regles tal com queda quan Node n’executa els scripts amb el DOM mínim."""
    entrada = {
        'html': (ROOT / PAGINA).read_text(encoding='utf-8'),
        'pagina': PAGINA,
        'arrel': str(ROOT),
        'publicats': construeix.PUBLICAT + construeix.MOTOR_PAGINA,
        'fitxers': fitxers or {},
        'accions': list(accions),
    }
    acabat = subprocess.run(
        ['node', str(DOM)],
        cwd=ROOT,
        input=json.dumps(entrada),
        capture_output=True,
        text=True,
        encoding='utf-8',
        timeout=120,
        check=True,
    )
    return json.loads(acabat.stdout)


def bloc(html, id_):
    """El desplegable d’una regla: des del seu `<details>` fins al següent."""
    inici = html.index('<details class="regla" id="regla-%s"' % id_)
    seguent = html.find('<details class="regla" ', inici + 1)
    final = html.find('</section>', inici)
    return html[inici : min(posicio for posicio in (seguent, final) if posicio != -1)]


def text_de(html):
    """El text que es llegeix, sense etiquetes, amb les entitats tal com les escriu la pàgina."""
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', html))


class ExplicacionsTests(unittest.TestCase):
    def test_every_rule_has_a_title_and_a_plain_explanation_and_no_other_rule_is_explained(self):
        regles = {regla['id'] for llista in taules().values() for regla in llista}
        self.assertEqual(len(regles), 93)
        escrites = explicacions()['regles']
        self.assertEqual(set(escrites), regles)
        for id_, text in escrites.items():
            with self.subTest(regla=id_):
                self.assertGreaterEqual(len(text['titol']), 10)
                self.assertGreaterEqual(len(text['explicacio']), 60)
                self.assertIsNone(TECNIC.search(text['titol'] + ' ' + text['explicacio']))

    def test_every_module_says_what_it_decides_where_its_data_comes_from_and_what_is_reviewed(self):
        textos = explicacions()
        self.assertEqual(list(textos['moduls']), MODULS)
        self.assertEqual([modul for grup in textos['grups'] for modul in grup['moduls']], MODULS)
        for modul, text in textos['moduls'].items():
            for camp in ('funcio', 'control', 'decideix', 'dades', 'revisio', 'despres'):
                with self.subTest(modul=modul, camp=camp):
                    self.assertGreaterEqual(len(text[camp]), 10)
                    self.assertIsNone(TECNIC.search(text[camp]))


class CatalegTests(unittest.TestCase):
    def test_the_catalogue_is_generated_from_the_tables_and_is_up_to_date(self):
        generat = subprocess.run(
            [sys.executable, 'regles/genera-cataleg.py'],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding='utf-8',
            check=True,
        ).stdout
        self.assertEqual(generat, (ROOT / CATALEG).read_text(encoding='utf-8'))
        cataleg = cataleg_de(generat)
        self.assertEqual([modul['id'] for modul in cataleg['moduls']], MODULS)
        per_modul = taules()
        for modul in cataleg['moduls']:
            with self.subTest(modul=modul['id']):
                regles = per_modul.get(modul['id'], [])
                self.assertEqual([regla['id'] for regla in modul['regles']], [regla['id'] for regla in regles])
                # La redacció de la taula hi és tal com és: el que s’aprova és la regla.
                for escrita, regla in zip(modul['regles'], regles):
                    self.assertEqual(escrita['literal']['condicio'], regla['condicio'])
                    self.assertEqual(escrita['literal']['resultat'], regla.get('resultat') or regla['efecte'])

    def test_each_rule_lists_the_questions_that_feed_it(self):
        cataleg = cataleg_de((ROOT / CATALEG).read_text(encoding='utf-8'))
        regles = {regla['id']: (modul, regla) for modul in cataleg['moduls'] for regla in modul['regles']}
        # M05: les de la taula. M06: les preguntes que citen la regla. La resta: les de l’explicació.
        self.assertEqual(regles['M05-R03'][1]['preguntes'], taules()['M05'][2]['preguntes'])
        self.assertIn('M06-Q12', regles['M06-D08'][1]['preguntes'])
        self.assertIn('Q-M07-esteril', regles['M07-O02'][1]['preguntes'])
        self.assertEqual(regles['M11-A01'][1]['preguntes'], ['M11-Q02', 'M11-Q03', 'M11-Q04'])
        for modul, regla in regles.values():
            for pregunta in regla['preguntes']:
                with self.subTest(regla=regla['id'], pregunta=pregunta):
                    self.assertIn(pregunta, modul['preguntes'])
            for antecedent in regla['antecedents']:
                with self.subTest(regla=regla['id'], antecedent=antecedent):
                    self.assertIn(antecedent, modul['antecedents'])

    def test_the_generator_refuses_explanations_that_do_not_match_the_tables(self):
        genera = generador()
        bones = explicacions()
        llegeix = genera.llegeix

        def amb(canvi):
            textos = json.loads(json.dumps(bones))
            canvi(textos)
            return lambda ruta: textos if ruta == 'regles/explicacions.json' else llegeix(ruta)

        casos = {
            'M05-R01': lambda textos: textos['regles'].pop('M05-R01'),
            'M05-R99': lambda textos: textos['regles'].update({'M05-R99': {'titol': 'x', 'explicacio': 'y'}}),
            'Q-M07-inventada': lambda textos: textos['regles']['M07-O01'].update({'dades': ['Q-M07-inventada']}),
            'M18': lambda textos: textos['regles']['M11-G01'].update({'antecedents': ['M18']}),
            'M14': lambda textos: textos['moduls']['M14'].update({'revisio': ''}),
        }
        for esperat, canvi in casos.items():
            with self.subTest(cas=esperat), mock.patch.object(genera, 'llegeix', amb(canvi)):
                with self.assertRaisesRegex(genera.ErrorCataleg, re.escape(esperat)):
                    genera.construeix()
                with mock.patch.object(genera, 'DESTI') as desti, mock.patch('sys.stderr'):
                    self.assertEqual(genera.main(['--escriu']), 1)
                desti.write_text.assert_not_called()


class PaginaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.informe = escrita()
        cls.html = cls.informe['html']
        cls.cataleg = cataleg_de((ROOT / CATALEG).read_text(encoding='utf-8'))

    def test_the_page_runs_without_errors_and_is_published(self):
        self.assertEqual((self.informe['errors'], self.informe['mancances']), ([], []))
        for fitxer in ('regles/index.html', 'regles/pagina.js', CATALEG):
            with self.subTest(fitxer=fitxer):
                self.assertIn(fitxer, construeix.PUBLICAT)

    def test_there_is_a_section_per_module_and_a_dropdown_per_rule_in_the_order_of_the_tables(self):
        seccions = re.findall(r'<section class="modul" id="(M\d\d)"', self.html)
        self.assertEqual(seccions, MODULS)
        ordre = re.findall(r'<details class="regla" id="regla-([^"]+)"', self.html)
        self.assertEqual(ordre, [regla['id'] for llista in taules().values() for regla in llista])
        for modul in self.cataleg['moduls']:
            with self.subTest(modul=modul['id']):
                inici = self.html.index('<section class="modul" id="%s"' % modul['id'])
                seccio = self.html[inici : self.html.index('</section>', inici)]
                for camp in ('funcio', 'control', 'decideix', 'dades', 'revisio', 'despres'):
                    self.assertIn(escape(modul[camp], quote=False), seccio)
                if not modul['regles']:
                    self.assertIn('no té' if modul['taula'] is None else 'encara no té regles', seccio)

    def test_each_rule_shows_its_explanation_its_data_flow_its_sources_and_the_text_of_the_table(self):
        for modul in self.cataleg['moduls']:
            for regla in modul['regles']:
                with self.subTest(regla=regla['id']):
                    desplegable = bloc(self.html, regla['id'])
                    resum = desplegable[: desplegable.index('</summary>')]
                    self.assertIn(regla['id'], resum)
                    self.assertIn(escape(regla['titol'], quote=False), resum)
                    self.assertIn('Pendent d’aprovació', resum)
                    for text in (regla['explicacio'], regla['origen'], regla['literal']['condicio']):
                        self.assertIn(escape(text, quote=False), desplegable)
                    self.assertIn(escape(regla['literal']['resultat'], quote=False), desplegable)
                    # El recorregut: on s’introdueixen les dades, què es revisa, què en fa el motor i què ve després.
                    for pas in ('On s’introdueixen les dades', 'Què ha de revisar', 'Què en fa el motor', 'Després'):
                        self.assertIn(pas, desplegable)
                    for pregunta in regla['preguntes']:
                        self.assertIn(escape(modul['preguntes'][pregunta]['text'], quote=False), desplegable)
                    if regla['preguntes'] and modul['apartat']:
                        self.assertIn(escape(modul['apartat'], quote=False), desplegable)
                    for antecedent in regla['antecedents']:
                        self.assertIn(antecedent + ' · ', desplegable)
                    for font in regla['fonts']:
                        self.assertIn(escape(font['lloc'], quote=False), desplegable)
                        if font['titol']:
                            self.assertIn(escape(font['titol'], quote=False), desplegable)

    def test_the_explanation_comes_first_and_the_table_text_stays_folded(self):
        desplegable = bloc(self.html, 'M06-D01')
        self.assertLess(desplegable.index('Si la informació'), desplegable.index('decisio_diagnostic_terapia'))
        self.assertRegex(desplegable, r'<details class="literal"><summary>[^<]*taula de decisió')

    def test_every_text_is_escaped(self):
        cataleg = json.loads(json.dumps(self.cataleg))
        regla = cataleg['moduls'][5]['regles'][0]
        regla['titol'] = '<img src=x onerror=alert(1)> títol'
        regla['explicacio'] = '<b>negreta</b> & més'
        cataleg['moduls'][5]['decideix'] = '<script>alert(2)</script>'
        text = 'window.CEDIAL_CATALEG_REGLES = ' + json.dumps(cataleg) + ';\n'
        informe = escrita({CATALEG: text})
        self.assertEqual(informe['errors'], [])
        html = informe['html']
        self.assertIn('&lt;img src=x onerror=alert(1)&gt; títol', html)
        self.assertIn('&lt;b&gt;negreta&lt;/b&gt; &amp; més', html)
        self.assertIn('&lt;script&gt;alert(2)&lt;/script&gt;', html)
        self.assertNotIn('<img src=x', html)

    def test_without_the_catalogue_the_page_says_so(self):
        informe = escrita({CATALEG: '// buit\n'})
        self.assertEqual(informe['errors'], [])
        self.assertIn('No s’ha pogut carregar el catàleg de les regles', text_de(informe['html']))


if __name__ == '__main__':
    unittest.main()


class GuiesTests(unittest.TestCase):
    """T-027: les guies del producte expliquen la pàgina de regles."""

    def test_the_product_guides_explain_the_rules_page(self):
        for guia in ['README.md', 'GUIA-VALIDACIO.md', 'MANUAL-CEDIAL.md', 'regles/README.md']:
            text = (ROOT / guia).read_text(encoding='utf-8')
            with self.subTest(guia=guia):
                for paraula in ['Revisió de les regles', 'comentari', 'regles noves', 'marc lògic', 'md o pdf']:
                    self.assertIn(paraula, text)
                self.assertRegex(text, r'\btic\b')
                self.assertIn('es perd a cada desplegament', text)
        # El servidor anomena el pas com la portada.
        self.assertNotIn('Revisa les regles', (ROOT / 'portal/README.md').read_text(encoding='utf-8'))
        self.assertIn('«Revisió de les regles»', (ROOT / 'portal/README.md').read_text(encoding='utf-8'))
