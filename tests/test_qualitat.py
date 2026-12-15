"""La porta de qualitat (scripts/qualitat.py) no dona per bona una comprovació que no s’ha pogut fer.

Cada comprovació llança una eina (ruff, mypy, pylint, coverage, node…) i en llegeix el resultat. Aquí les eines
són simulades: se substitueix la funció que llança els processos i es decideix què respon cada una. Així es prova
el que decideix la porta —quan passa, quan falla i amb quin codi acaba— sense que calgui tenir cap eina
instal·lada: el desplegament executa aquesta bateria amb la biblioteca estàndard i prou.

Les eines simulades responen com les de veritat (RNF-008): ruff, una llista JSON de troballes i el codi 1 si
n’hi ha; pylint, el seu informe JSON i el codi 8 si hi ha blocs repetits; coverage escriu l’informe on se li diu.
"""

import contextlib
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
from email.message import Message
from importlib import metadata
from pathlib import Path
from unittest import mock

from scripts import qualitat

ROOT = Path(__file__).resolve().parents[1]
PYPROJECT = (ROOT / 'pyproject.toml').read_text(encoding='utf-8')
REGLES = (ROOT / 'docs/generada/reglas_desarrollo.md').read_text(encoding='utf-8')
BASE = qualitat.LINIA_BASE


def eina_de(ordre):
    """Nom de l’eina que es llança: el mòdul de «python -m …», el programa de «python fitxer.py» o l’executable."""
    if list(ordre[:2]) == [sys.executable, '-m']:
        return ordre[2]
    return Path(ordre[1] if ordre[0] == sys.executable else ordre[0]).stem


class Eines:
    """La funció que llança els processos, simulada. De cada eina es diu què fa: (codi de sortida, sortida),
    una excepció que es llança en lloc d’executar-la, o una funció que ho decideix segons l’ordre."""

    def __init__(self, **respostes):
        self.respostes = respostes
        self.ordres = []

    def __call__(self, ordre, **opcions):
        ordre = [str(part) for part in ordre]
        self.ordres.append(ordre)
        nom = eina_de(ordre)
        if nom not in self.respostes:
            raise AssertionError('La comprovació ha llançat una eina que la prova no esperava: ' + ' '.join(ordre))
        resposta = self.respostes[nom]
        if isinstance(resposta, Exception):
            raise resposta
        codi, sortida = resposta(ordre) if callable(resposta) else resposta
        return subprocess.CompletedProcess(ordre, codi, stdout=sortida, stderr='')

    def llancades(self, nom):
        return [ordre for ordre in self.ordres if eina_de(ordre) == nom]


def funcions(maxim, per_sobre, llindar):
    """Mesures de les funcions d’un motor: la més gran, quantes passen del llindar, i dues que no en passen."""
    return [maxim] + [llindar + 1] * (per_sobre - 1) + [llindar, 2]


def ruff(complexitats=None, sentencies=None, lint=0, format=0):
    """ruff simulat. Amb «--select» respon la mesura de cada funció del motor; si no, el linter i el formatter."""
    if complexitats is None:
        complexitats = funcions(BASE['complexitat_maxima'], BASE['funcions_complexes'], qualitat.LLINDAR_COMPLEXITAT)
    if sentencies is None:
        sentencies = funcions(BASE['sentencies_maximes'], BASE['funcions_llargues'], qualitat.LLINDAR_SENTENCIES)

    def respon(ordre):
        if '--select' not in ordre:
            return (format if 'format' in ordre else lint), ''
        regla = ordre[ordre.index('--select') + 1]
        valors, text = {
            'C901': (complexitats, '`regla_{}` is too complex ({} > 1)'),
            'PLR0915': (sentencies, 'Too many statements in `regla_{}` ({} > 1)'),
        }[regla]
        troballes = [
            {'code': regla, 'filename': 'motor_cedial/m05.py', 'message': text.format(numero, valor)}
            for numero, valor in enumerate(valors)
        ]
        return (1 if troballes else 0), json.dumps(troballes)

    return respon


def informe_pylint(blocs=0, moduls=23, **canvis):
    """L’informe JSON de pylint amb aquests blocs repetits."""
    missatge = {
        'type': 'refactor',
        'symbol': 'duplicate-code',
        'messageId': 'R0801',
        'message': 'Similar lines in 2 files\n==portal.a:[10:19]\n==portal.b:[30:39]\n    repetit()',
    }
    return json.dumps({'messages': [missatge] * blocs, 'statistics': {'modulesLinted': moduls}, **canvis})


def pylint(blocs=0):
    """pylint simulat: respon en el format que se li demana i acaba amb 8 si ha trobat blocs repetits."""

    def respon(ordre):
        if '--output-format=json2' in ordre:
            return (8 if blocs else 0), informe_pylint(blocs)
        text = 'Similar lines in 2 files\n==portal.a:[10:19]\n==portal.b:[30:39]\n    repetit() (duplicate-code)\n'
        return (8 if blocs else 0), text * blocs + '\nYour code has been rated at 10.00/10\n'

    return respon


def informe_de_cobertura(total=95.0, critics=None):
    """L’informe JSON de coverage: aquest total i, de cada fitxer crític, 95 % si no es diu una altra cosa."""
    valors = {nom: 95.0 for nom in qualitat.CRITICS}
    valors.update(critics or {})
    fitxers = {
        # A Windows coverage escriu els noms amb barres inverses.
        nom.replace('/', '\\'): {'summary': {'percent_covered': valor}}
        for nom, valor in valors.items()
        if valor is not None
    }
    return {'totals': {'percent_covered': total}, 'files': fitxers}


def coverage(informe=None, codis=None, escriu=None):
    """coverage simulat: el pas «json» escriu l’informe on se li diu. `codis` fa acabar malament un pas."""

    def respon(ordre):
        pas = ordre[3]
        codi = (codis or {}).get(pas, 0)
        if pas == 'json' and codi == 0:
            desti = Path(ordre[ordre.index('-o') + 1])
            desti.write_text(escriu if escriu is not None else json.dumps(informe), encoding='utf-8')
        return codi, ''

    return respon


def metadades(paquets):
    """Les metadades dels paquets instal·lats, simulades: de cada un, el camp on declara la llicència."""

    def de(nom):
        if nom not in paquets:
            raise metadata.PackageNotFoundError(nom)
        dades = Message()
        camp, valor = paquets[nom]
        dades[camp] = valor
        return dades

    return de


class PortaSimulada(unittest.TestCase):
    """Executa la porta amb eines simulades, en una carpeta buida que fa d’arrel del projecte."""

    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.arrel = Path(carpeta.name)
        self.text = ''

    def escriu(self, ruta, text):
        fitxer = self.arrel / ruta
        fitxer.parent.mkdir(parents=True, exist_ok=True)
        fitxer.write_text(text, encoding='utf-8')
        return fitxer

    def desat(self, nom):
        return json.loads((self.arrel / '_qualitat' / nom).read_text(encoding='utf-8'))

    def porta(self, comprovacions, eines, paquets=None, node='node'):
        """Codi amb què acaba la porta i el que ha decidit de cada comprovació. El que escriu queda a `text`."""
        sortida = io.StringIO()
        with contextlib.ExitStack() as pila:
            for objecte, nom, valor in [
                (qualitat, 'executa', eines),
                (qualitat, 'ROOT', self.arrel),
                (qualitat, 'SORTIDA', self.arrel / '_qualitat'),
                (qualitat.shutil, 'which', lambda programa: node),
                (qualitat.metadata, 'metadata', metadades(paquets or {})),
            ]:
                pila.enter_context(mock.patch.object(objecte, nom, valor))
            pila.enter_context(contextlib.redirect_stdout(sortida))
            pila.enter_context(contextlib.redirect_stderr(sortida))
            try:
                codi = qualitat.main(comprovacions)
            finally:
                self.text = sortida.getvalue()
        return codi, self.desat('resultat.json')

    def assert_falla(self, comprovacio, eines, **opcions):
        """La comprovació acaba en «MALAMENT» i la porta amb 1, sense trencar-se."""
        codi, resultat = self.porta([comprovacio], eines, **opcions)
        self.assertEqual((codi, resultat), (1, {comprovacio: False}), self.text)
        self.assertIn(f'== {comprovacio}: MALAMENT', self.text)

    def assert_passa(self, comprovacio, eines, **opcions):
        codi, resultat = self.porta([comprovacio], eines, **opcions)
        self.assertEqual((codi, resultat), (0, {comprovacio: True}), self.text)
        self.assertIn(f'== {comprovacio}: bé', self.text)


class PortaTests(PortaSimulada):
    def test_it_ends_with_0_only_if_every_check_passes(self):
        eines = Eines(mypy=(0, ''), sbom=(0, ''))
        self.assertEqual(self.porta(['tipus', 'sbom'], eines), (0, {'tipus': True, 'sbom': True}))
        self.assertIn('== tipus: bé', self.text)
        # Una sola comprovació que falla fa acabar la porta amb 1, i les altres s’executen igualment.
        eines = Eines(mypy=(1, ''), sbom=(0, ''))
        self.assertEqual(self.porta(['tipus', 'sbom'], eines), (1, {'tipus': False, 'sbom': True}))
        self.assertIn('== tipus: MALAMENT', self.text)
        self.assertEqual(len(eines.llancades('sbom')), 1)

    def test_without_arguments_every_check_runs(self):
        self.escriu('portal/pyodide.lock.json', json.dumps({'versio': '1.0.0', 'llicencia': 'MPL-2.0'}))
        self.escriu('requirements-dev.txt', 'eina==1.0 \\\n    --hash=sha256:' + 'a' * 64 + '\n')
        self.escriu('motor/motor.js', 'export const u = 1;\n')
        eines = Eines(
            ruff=ruff(),
            mypy=(0, ''),
            pylint=pylint(),
            git=(0, 'motor/motor.js\n'),
            node=(0, ''),
            coverage=coverage(informe_de_cobertura()),
            pip_audit=(0, ''),
            sbom=(0, ''),
        )
        codi, resultat = self.porta([], eines, paquets={'eina': ('License-Expression', 'MIT')})
        self.assertEqual(list(resultat), list(qualitat.COMPROVACIONS))
        self.assertEqual((codi, set(resultat.values())), (0, {True}), self.text)
        self.assertEqual(
            list(resultat),
            ['lint', 'tipus', 'motor', 'duplicacio', 'js', 'cobertura', 'dependencies', 'llicencies', 'sbom'],
        )

    def test_an_unknown_check_is_refused_and_nothing_runs(self):
        eines = Eines()
        with self.assertRaises(SystemExit) as sortida:
            self.porta(['tipus', 'inexistent'], eines)
        # 2 és el codi dels errors d’ús; 1 queda per a «una comprovació ha fallat».
        self.assertEqual(sortida.exception.code, 2)
        self.assertEqual(eines.ordres, [])
        self.assertFalse((self.arrel / '_qualitat').exists())

    def test_a_check_whose_tool_does_not_run_fails(self):
        # H-06: una eina que no s’ha instal·lat («python -m eina» acaba amb 1 i no escriu res a la sortida), que
        # acaba amb un codi d’error propi o que no es pot ni llançar no ha comprovat res.
        casos = {
            'motor, ruff sense instal·lar': ('motor', {'ruff': (1, ''), 'pylint': pylint(BASE['blocs_repetits'])}),
            'motor, ruff amb un error propi': ('motor', {'ruff': (2, ''), 'pylint': pylint(BASE['blocs_repetits'])}),
            'motor, ruff no hi troba cap funció': ('motor', {'ruff': (0, '[]'), 'pylint': pylint()}),
            'motor, pylint sense instal·lar': ('motor', {'ruff': ruff(), 'pylint': (1, '')}),
            'duplicacio, pylint sense instal·lar': ('duplicacio', {'pylint': (1, '')}),
            'duplicacio, pylint amb un error d’ús': ('duplicacio', {'pylint': (32, '')}),
            'duplicacio, pylint amb un error fatal': ('duplicacio', {'pylint': (1, informe_pylint())}),
            'duplicacio, pylint no es pot llançar': ('duplicacio', {'pylint': FileNotFoundError('python')}),
            'tipus, mypy no es pot llançar': ('tipus', {'mypy': PermissionError('python')}),
            'js, git no es pot llançar': ('js', {'git': FileNotFoundError('git')}),
        }
        for cas, (comprovacio, respostes) in casos.items():
            with self.subTest(cas=cas):
                self.assert_falla(comprovacio, Eines(**respostes))

    def test_a_check_that_could_not_be_made_does_not_stop_the_others(self):
        eines = Eines(mypy=FileNotFoundError('python'), sbom=(0, ''))
        self.assertEqual(self.porta(['tipus', 'sbom'], eines), (1, {'tipus': False, 'sbom': True}))
        self.assertIn('== tipus: MALAMENT', self.text)

    def test_a_check_whose_tool_answers_nonsense_fails(self):
        # H-06: si l’eina canvia el format del que respon, o respon una altra cosa, no s’ha mesurat res.
        altra_regla = json.dumps([{'code': None, 'message': 'SyntaxError: Expected an expression'}])
        sense_mesura = json.dumps([{'code': 'C901', 'message': '`regla` is too complex (57)'}])
        blocs = pylint(BASE['blocs_repetits'])
        casos = {
            'motor, ruff no respon JSON': ('motor', {'ruff': (1, 'error: unexpected argument'), 'pylint': blocs}),
            'motor, ruff respon un objecte': ('motor', {'ruff': (1, '{}'), 'pylint': blocs}),
            'motor, ruff respon troballes sense missatge': ('motor', {'ruff': (1, '[{}]'), 'pylint': blocs}),
            'motor, ruff respon missatges sense la mesura': ('motor', {'ruff': (1, sense_mesura), 'pylint': blocs}),
            'motor, ruff respon una troballa d’una altra regla': ('motor', {'ruff': (1, altra_regla), 'pylint': blocs}),
            'motor, pylint no respon JSON': ('motor', {'ruff': ruff(), 'pylint': (0, 'Your code has been rated')}),
            'duplicacio, pylint no respon JSON': ('duplicacio', {'pylint': (0, 'Your code has been rated')}),
            'duplicacio, pylint respon una llista': ('duplicacio', {'pylint': (0, '[]')}),
            'duplicacio, a l’informe hi falten els missatges': ('duplicacio', {'pylint': (0, '{"statistics": {}}')}),
            'duplicacio, pylint no ha analitzat cap mòdul': ('duplicacio', {'pylint': (0, informe_pylint(moduls=0))}),
            'duplicacio, el codi de pylint diu que hi ha blocs i no en respon cap': (
                'duplicacio',
                {'pylint': (8, informe_pylint())},
            ),
            'duplicacio, pylint respon blocs i el seu codi diu que no n’hi ha': (
                'duplicacio',
                {'pylint': (0, informe_pylint(blocs=1))},
            ),
        }
        for cas, (comprovacio, respostes) in casos.items():
            with self.subTest(cas=cas):
                self.assert_falla(comprovacio, Eines(**respostes))


class MotorTests(PortaSimulada):
    """La línia base del motor (ADR-004): les seves mesures no poden empitjorar."""

    def mesura(self, complexitats=None, sentencies=None, blocs=None):
        blocs = BASE['blocs_repetits'] if blocs is None else blocs
        eines = Eines(ruff=ruff(complexitats, sentencies), pylint=pylint(blocs))
        codi, resultat = self.porta(['motor'], eines)
        return codi, self.desat('motor.json')

    def test_the_engine_passes_at_its_baseline_and_below_it(self):
        codi, mesures = self.mesura()
        self.assertEqual((codi, mesures), (0, BASE), self.text)
        millor = self.mesura(
            complexitats=funcions(BASE['complexitat_maxima'] - 1, BASE['funcions_complexes'] - 1, 15),
            sentencies=funcions(BASE['sentencies_maximes'] - 1, BASE['funcions_llargues'] - 1, 50),
            blocs=BASE['blocs_repetits'] - 1,
        )
        self.assertEqual(millor[0], 0, self.text)
        self.assertEqual(millor[1], {nom: valor - 1 for nom, valor in BASE.items()})
        self.assertNotIn('ha empitjorat', self.text)

    def test_the_engine_fails_when_any_measure_gets_worse(self):
        complexes, llargues = BASE['funcions_complexes'], BASE['funcions_llargues']
        pitjors = {
            'complexitat_maxima': {'complexitats': funcions(BASE['complexitat_maxima'] + 1, complexes, 15)},
            'funcions_complexes': {'complexitats': funcions(BASE['complexitat_maxima'], complexes + 1, 15)},
            'sentencies_maximes': {'sentencies': funcions(BASE['sentencies_maximes'] + 1, llargues, 50)},
            'funcions_llargues': {'sentencies': funcions(BASE['sentencies_maximes'], llargues + 1, 50)},
            'blocs_repetits': {'blocs': BASE['blocs_repetits'] + 1},
        }
        self.assertEqual(set(pitjors), set(BASE))
        for nom, canvi in pitjors.items():
            with self.subTest(mesura=nom):
                codi, mesures = self.mesura(**canvi)
                self.assertEqual(codi, 1, self.text)
                self.assertEqual(mesures, {**BASE, nom: BASE[nom] + 1})
                # Diu quina mesura ha empitjorat, i només aquesta.
                marcades = re.findall(r'^  (\w+): .* — ha empitjorat$', self.text, re.M)
                self.assertEqual(marcades, [nom], self.text)

    def test_what_is_measured_is_the_engine_and_nothing_else(self):
        eines = Eines(ruff=ruff(), pylint=pylint(BASE['blocs_repetits']))
        self.porta(['motor'], eines)
        mesurat = eines.llancades('ruff')
        self.assertEqual([ordre[ordre.index('--select') + 1] for ordre in mesurat], ['C901', 'PLR0915'])
        for ordre in mesurat + eines.llancades('pylint'):
            self.assertEqual(ordre[-1], 'motor_cedial')
        self.assertIn(f'--min-similarity-lines={qualitat.LINIES_REPETIDES}', eines.llancades('pylint')[0])


class ComprovacionsTests(PortaSimulada):
    def test_no_repeated_block_is_accepted_outside_the_engine(self):
        eines = Eines(pylint=pylint())
        self.assert_passa('duplicacio', eines)
        self.assertEqual(eines.llancades('pylint')[0][-3:], ['portal', 'scripts', 'revisor/genera-guia.py'])
        self.assert_falla('duplicacio', Eines(pylint=pylint(1)))
        # Diu on és el bloc repetit.
        self.assertIn('==portal.a:[10:19]', self.text)

    def test_a_check_passes_only_if_its_tool_ends_with_0(self):
        casos = [
            ('lint', {'ruff': ruff()}, True),
            ('lint', {'ruff': ruff(lint=1)}, False),
            # El format també és part del linter.
            ('lint', {'ruff': ruff(format=1)}, False),
            ('tipus', {'mypy': (0, '')}, True),
            ('tipus', {'mypy': (1, '')}, False),
            ('tipus', {'mypy': (2, '')}, False),
            ('dependencies', {'pip_audit': (0, '')}, True),
            ('dependencies', {'pip_audit': (1, '')}, False),
            ('sbom', {'sbom': (0, '')}, True),
            ('sbom', {'sbom': (1, '')}, False),
        ]
        for comprovacio, respostes, be in casos:
            with self.subTest(comprovacio=comprovacio, respostes=str(respostes)):
                (self.assert_passa if be else self.assert_falla)(comprovacio, Eines(**respostes))

    def test_the_tools_are_those_pinned_and_are_run_with_the_same_interpreter(self):
        eines = Eines(pip_audit=(0, ''), sbom=(0, ''))
        self.porta(['dependencies', 'sbom'], eines)
        auditoria, inventari = eines.ordres
        self.assertEqual(auditoria[:3], [sys.executable, '-m', 'pip_audit'])
        self.assertEqual(auditoria[3:], ['--require-hashes', '--disable-pip', '-r', 'requirements-dev.txt'])
        self.assertEqual(inventari, [sys.executable, 'scripts/sbom.py', '--comprova'])

    def test_every_script_is_checked_also_those_inside_the_pages(self):
        self.escriu('motor/motor.js', 'const u = 1;\n')
        self.escriu('pipeline/pont.mjs', 'export const dos = 2;\n')
        self.escriu(
            'formulari/index.html',
            '<html><script src="../motor/motor.js"></script>\n'
            '<script>const tres = 3;</script>\n'
            '<script type="module">export const quatre = 4;</script>\n'
            '<script type="application/json">{"no": "és JavaScript"}</script>\n'
            '<script>   </script></html>\n',
        )
        seguits = 'motor/motor.js\npipeline/pont.mjs\nformulari/index.html\ndocs/informe.html\n'
        eines = Eines(git=(0, seguits), node=(0, ''))
        self.assert_passa('js', eines)
        comprovats = [Path(ordre[-1]).name for ordre in eines.llancades('node')]
        self.assertEqual(
            comprovats, ['motor.js', 'pont.mjs', 'formulari_index.html.0.js', 'formulari_index.html.1.mjs']
        )
        self.assertTrue(all(ordre[1] == '--check' for ordre in eines.llancades('node')))
        self.assertIn('scripts comprovats: 4', self.text)

        def node(ordre):
            return (1 if ordre[-1].endswith('.mjs') else 0), ''

        self.assert_falla('js', Eines(git=(0, seguits), node=node))
        self.assertIn('pipeline/pont.mjs', self.text)
        self.assertIn('formulari/index.html (script 2)', self.text)

    def test_javascript_is_not_passed_without_node_or_without_any_script(self):
        self.escriu('motor/motor.js', 'const u = 1;\n')
        self.assert_falla('js', Eines(git=(0, 'motor/motor.js\n'), node=(0, '')), node=None)
        self.assertIn('Cal node', self.text)
        self.assert_falla('js', Eines(git=(0, ''), node=(0, '')))
        self.assert_falla('js', Eines(git=(128, ''), node=(0, '')))


class CoberturaTests(PortaSimulada):
    """RNF-008: cobertura global ≥ 80 % i ≥ 90 % a cada fitxer de la lògica crítica."""

    def test_coverage_needs_80_overall_and_90_in_every_critical_file(self):
        critic = qualitat.CRITICS[0]
        casos = [
            (informe_de_cobertura(80.0, {nom: 90.0 for nom in qualitat.CRITICS}), True),
            (informe_de_cobertura(79.9), False),
            (informe_de_cobertura(95.0, {critic: 89.9}), False),
            # Un fitxer crític que no surt a l’informe no està cobert.
            (informe_de_cobertura(95.0, {critic: None}), False),
        ]
        for informe, be in casos:
            with self.subTest(total=informe['totals'], fitxers=len(informe['files'])):
                (self.assert_passa if be else self.assert_falla)('cobertura', Eines(coverage=coverage(informe)))
        self.assertEqual(self.desat('cobertura-resum.json')['critics'][critic], None)
        self.assertIn(f'crític {critic}: sense mesura', self.text)

    def test_the_critical_logic_is_the_one_the_requirements_mark(self):
        self.assertEqual((qualitat.COBERTURA_GLOBAL, qualitat.COBERTURA_CRITICA), (80.0, 90.0))
        self.assertEqual(
            qualitat.CRITICS,
            [f'motor_cedial/m{numero:02d}.py' for numero in range(5, 13)]
            + ['motor_cedial/__main__.py', 'portal/serveix.py'],
        )

    def test_coverage_is_measured_over_the_whole_suite_and_fails_with_it(self):
        eines = Eines(coverage=coverage(informe_de_cobertura()))
        antigues = self.escriu('.coverage.antiga', 'dades d’una execució anterior')
        self.assert_passa('cobertura', eines)
        bateria = eines.llancades('coverage')[0]
        self.assertEqual(bateria[3:], ['run', '-m', 'unittest', 'discover', '-s', 'tests'])
        # Les dades d’una execució anterior no es barregen amb les d’aquesta.
        self.assertFalse(antigues.exists())
        # Si la bateria falla, la cobertura no es dona per bona encara que hi hagi informe.
        self.assert_falla('cobertura', Eines(coverage=coverage(informe_de_cobertura(), codis={'run': 1})))

    def test_coverage_is_not_read_from_a_report_that_was_not_just_written(self):
        # H-06: si coverage no arriba a escriure l’informe, no val el d’una execució anterior.
        for pas in ['combine', 'json']:
            with self.subTest(pas=pas):
                self.escriu('_qualitat/cobertura.json', json.dumps(informe_de_cobertura()))
                self.assert_falla('cobertura', Eines(coverage=coverage(informe_de_cobertura(), codis={pas: 1})))

    def test_a_coverage_report_that_is_not_the_expected_one_fails(self):
        casos = {
            'no és JSON': 'No data to report.',
            'sense totals': json.dumps({'files': {}}),
            'sense fitxers': json.dumps({'totals': {'percent_covered': 95.0}}),
            'total sense xifra': json.dumps({'totals': {'percent_covered': None}, 'files': {}}),
            'fitxer sense resum': json.dumps({'totals': {'percent_covered': 95.0}, 'files': {'portal/serveix.py': {}}}),
        }
        for cas, text in casos.items():
            with self.subTest(cas=cas):
                self.assert_falla('cobertura', Eines(coverage=coverage(escriu=text)))


class LlicenciesTests(PortaSimulada):
    """Cada component declara una llicència admesa: el que es distribueix (Pyodide) i les eines fixades."""

    def comprova(self, declarada, pyodide='MPL-2.0'):
        self.escriu('portal/pyodide.lock.json', json.dumps({'versio': '1.0.0', 'llicencia': pyodide}))
        self.escriu('requirements-dev.txt', 'Eina_A==1.0 \\\n    --hash=sha256:' + 'a' * 64 + '\n')
        paquets = {'Eina_A': declarada} if declarada else {}
        codi, resultat = self.porta(['llicencies'], Eines(), paquets=paquets)
        return resultat['llicencies'], self.desat('llicencies.json')

    def test_every_component_declares_an_admitted_licence(self):
        casos = [
            (('License-Expression', 'MIT'), True),
            (('License-Expression', 'Apache-2.0 OR BSD-3-Clause'), True),
            # Les eines no es distribueixen: s’hi admet també una llicència que obliga a compartir.
            (('License-Expression', 'GPL-2.0-or-later'), True),
            # Paquets que no declaren l’identificador SPDX: el camp antic o els classificadors.
            (('License', 'MIT License'), True),
            (('License', 'Apache Software License\nVersion 2.0, January 2004'), True),
            (('Classifier', 'License :: OSI Approved :: BSD License'), True),
            (('License-Expression', 'AGPL-3.0-only'), False),
            (('License-Expression', 'LicenseRef-Proprietary OR AGPL-3.0-only'), False),
            (('Classifier', 'Programming Language :: Python :: 3'), False),
            # Sense instal·lar no se’n pot llegir la llicència: no es dona per bona.
            (None, False),
        ]
        for declarada, be in casos:
            with self.subTest(declarada=declarada):
                admesa, taula = self.comprova(declarada)
                self.assertEqual(admesa, be, self.text)
                self.assertEqual([fila['component'] for fila in taula], ['pyodide', 'Eina_A'])
                self.assertEqual([fila['admesa'] for fila in taula], [True, be])
                self.assertEqual([fila['es_distribueix'] for fila in taula], [True, False])

    def test_what_is_distributed_cannot_carry_a_licence_only_admitted_in_tools(self):
        for llicencia, be in [('MPL-2.0', True), ('GPL-2.0-or-later', False), ('', False)]:
            with self.subTest(pyodide=llicencia):
                admesa, taula = self.comprova(('License-Expression', 'MIT'), pyodide=llicencia)
                self.assertEqual(admesa, be, self.text)
                self.assertEqual([fila['admesa'] for fila in taula], [be, True])


class ReglesTests(unittest.TestCase):
    """H-18: docs/generada/reglas_desarrollo.md diu exactament el que la configuració comprova."""

    def opcio(self, nom):
        """Valor d’una opció de pyproject.toml, llegit com a text: Python 3.9 no porta cap lector de TOML."""
        trobades = re.findall(r'^%s = (.+)$' % re.escape(nom), PYPROJECT, re.M)
        self.assertEqual(len(trobades), 1, nom)
        return trobades[0]

    def test_the_rules_state_the_thresholds_that_are_configured(self):
        complexitat, sentencies = qualitat.LLINDAR_COMPLEXITAT, qualitat.LLINDAR_SENTENCIES
        # El mateix llindar al linter (fora del motor) i a la línia base del motor.
        self.assertEqual(self.opcio('max-complexity'), str(complexitat))
        self.assertEqual(self.opcio('max-statements'), str(sentencies))
        for fila in [
            f'| Complejidad ciclomática por función | ≤ {complexitat} |',
            f'| Sentencias por función | ≤ {sentencies} |',
            f'| Bloques repetidos de {qualitat.LINIES_REPETIDES} líneas o más | 0 |',
            f'complejidad máxima {BASE["complexitat_maxima"]}, {BASE["funcions_complexes"]} funciones por encima de '
            f'{complexitat}, {BASE["sentencies_maximes"]} sentencias como máximo, {BASE["funcions_llargues"]} '
            f'funciones por encima de {sentencies} y {BASE["blocs_repetits"]} bloques repetidos',
            f'{qualitat.COBERTURA_GLOBAL:.0f} % global y {qualitat.COBERTURA_CRITICA:.0f} % en la lógica crítica',
        ]:
            self.assertIn(fila, REGLES)

    def test_line_length_is_a_threshold_only_if_the_linter_checks_it(self):
        seleccionades = re.findall(r'"(\w+)"', self.opcio('select'))
        llindar = re.search(r'^\| Longitud de línea \|.*$', REGLES, re.M)
        if 'E501' in seleccionades:
            self.assertIsNotNone(llindar)
        else:
            # El formatter ajusta el codi a l’amplada; res no falla per una cadena o un comentari més llargs.
            self.assertIsNone(llindar, 'Las reglas dan la longitud de línea como umbral y nada la comprueba.')
            self.assertIn('`E501`', REGLES)
        self.assertIn(f'{self.opcio("line-length")} columnas', REGLES)

    def test_the_rules_say_where_types_are_checked_and_where_they_are_required(self):
        tipus = re.search(r'^\| Tipos \|.*$', REGLES, re.M).group(0)
        # mypy no mira dins de les funcions sense anotar del motor (ADR-004): la regla ho ha de dir.
        self.assertRegex(PYPROJECT, r'\nmodule = "motor_cedial\.\*"\ncheck_untyped_defs = false\n')
        self.assertIn('`check_untyped_defs = false`', tipus)
        # Les anotacions només les exigeix una eina allà on la configuració ho diu.
        exigides = re.findall(r'\nmodule = "([\w.*]+)"\ndisallow_untyped_defs = true\n', PYPROJECT)
        self.assertEqual(exigides, ['scripts.*'])
        anotacions = re.search(r'^- \*\*Anotaciones de tipos\.\*\*.*$', REGLES, re.M)
        self.assertIsNotNone(anotacions, 'Falta la regla de las anotaciones de tipos.')
        for text in ['`disallow_untyped_defs`', '`scripts/`', '`portal/`', 'ninguna herramienta']:
            self.assertIn(text, anotacions.group(0))


if __name__ == '__main__':
    unittest.main()
