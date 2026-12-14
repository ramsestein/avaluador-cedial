"""El portal no es publica sense la bateria de proves en verd, i cap comprovació del CI no es pot saltar.

Un lloc de GitHub Pages és públic encara que el repositori sigui privat. El workflow que el publica ha de passar
la bateria abans de construir-lo, en tots els casos en què pot publicar. Els altres workflows passen les
comprovacions de qualitat i de seguretat, amb les eines fixades, i en desen els informes. Els fitxers es
llegeixen com a text: el projecte no depèn de cap biblioteca per llegir YAML.
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PORTAL = (ROOT / '.github/workflows/portal.yml').read_text(encoding='utf-8')
PROVES = (ROOT / '.github/workflows/tests.yml').read_text(encoding='utf-8')
QUALITAT = (ROOT / '.github/workflows/qualitat.yml').read_text(encoding='utf-8')
CODEQL = (ROOT / '.github/workflows/codeql.yml').read_text(encoding='utf-8')
TOTS = {'portal': PORTAL, 'tests': PROVES, 'qualitat': QUALITAT, 'codeql': CODEQL}
BATERIA = 'python -m unittest discover -s tests'


def job(text, name):
    """Text d’un job: des de la seva clau fins al job següent."""
    found = re.search(r'^  %s:\n((?:(?:    .*)?\n)+)' % re.escape(name), text, re.M)
    return found.group(1) if found else ''


def steps(text):
    """Passos d’un job, en ordre: cada un comença amb «      - »."""
    return re.split(r'^      - ', text.split('    steps:\n', 1)[1], flags=re.M)[1:]


def condition(step):
    found = re.search(r'^        if: (.+)$', step, re.M)
    return found.group(1) if found else ''


class PortalWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.passos = steps(job(PORTAL, 'construeix'))

    def index(self, text):
        found = [index for index, step in enumerate(self.passos) if text in step]
        self.assertEqual(len(found), 1, text)
        return found[0]

    def test_the_suite_runs_before_the_site_is_built_and_uploaded(self):
        proves, node = self.index(BATERIA), self.index('actions/setup-node')
        self.assertLess(node, proves)
        self.assertLess(proves, self.index('run: python portal/construeix.py'))
        self.assertLess(proves, self.index('actions/upload-pages-artifact'))

    def test_the_suite_cannot_skip_the_engine_that_is_published(self):
        # Les proves del motor amb l’intèrpret del navegador se salten si Pyodide no hi és. Abans de publicar,
        # l’intèrpret s’ha d’haver obtingut i la bateria ha de fallar si no les pot executar.
        proves = self.index(BATERIA)
        self.assertLess(self.index('run: python portal/obte_pyodide.py'), proves)
        self.assertIn("        env:\n          CEDIAL_EXIGEIX_PYODIDE: '1'\n", self.passos[proves])
        # El workflow de proves també ho exigeix, a la combinació on obté l’intèrpret.
        passos = steps(job(PROVES, 'proves'))
        obte, bateria = [
            [i for i, pas in enumerate(passos) if text in pas] for text in ['portal/obte_pyodide.py', BATERIA]
        ]
        self.assertEqual((len(obte), len(bateria)), (1, 1))
        self.assertLess(obte[0], bateria[0])
        self.assertIn("if: matrix.python == '3.12'", passos[obte[0]])
        self.assertIn("CEDIAL_EXIGEIX_PYODIDE: ${{ matrix.python == '3.12' && '1' || '0' }}", passos[bateria[0]])

    def test_the_suite_runs_whenever_the_site_can_be_published(self):
        proves = condition(self.passos[self.index(BATERIA)])
        self.assertEqual(proves, "github.event_name != 'pull_request'")
        # El pas que decideix si es publica només s’executa en casos en què la bateria ja ha passat…
        decideix = self.passos[self.index('id: pages')]
        self.assertTrue(condition(decideix).startswith(proves + ' && '), condition(decideix))
        # …i l’artefacte i la publicació en depenen.
        self.assertEqual(
            condition(self.passos[self.index('actions/upload-pages-artifact')]), "steps.pages.outputs.publica == 'true'"
        )
        publica = job(PORTAL, 'publica')
        self.assertIn('    needs: construeix\n', publica)
        self.assertIn("    if: needs.construeix.outputs.publica == 'true'\n", publica)
        self.assertIn('actions/deploy-pages', publica)

    def test_a_failing_step_is_never_ignored(self):
        self.assertNotIn('continue-on-error', PORTAL)
        self.assertNotIn('|| true', self.passos[self.index(BATERIA)])
        # Només es publica des del job «publica».
        self.assertEqual(PORTAL.count('actions/deploy-pages'), 1)
        self.assertEqual(PORTAL.count('pages: write'), 1)

    def test_it_is_the_same_suite_and_tooling_as_the_tests_workflow(self):
        self.assertIn(BATERIA, PROVES)
        node = re.search(r"actions/setup-node@\S+\n(?:.*\n)*?\s+node-version: '(\d+)'", PORTAL)
        self.assertIsNotNone(node)
        self.assertIn("node-version: '%s'" % node.group(1), PROVES)
        self.assertIn(re.search(r'actions/setup-node@\S+', PORTAL).group(0), PROVES)

    def test_the_provenance_is_of_the_site_that_was_built(self):
        # El lloc de cada versió es desa amb el nom del commit, i és aquest mateix el que se certifica.
        desa = self.passos[self.index('actions/upload-artifact')]
        self.assertIn('name: lloc-${{ github.sha }}', desa)
        self.assertIn('path: _site', desa)
        self.assertLess(self.index('run: python portal/construeix.py'), self.index('actions/upload-artifact'))
        procedencia = job(PORTAL, 'procedencia')
        self.assertIn('    needs: construeix\n', procedencia)
        self.assertIn('name: lloc-${{ github.sha }}', procedencia)
        self.assertIn('actions/attest-build-provenance@', procedencia)
        # Una pull request d’un altre repositori no pot signar: no s’hi intenta.
        self.assertIn('github.event.pull_request.head.repo.full_name == github.repository', procedencia)


class QualitatWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.passos = steps(job(QUALITAT, 'qualitat'))

    def un(self, text, passos=None):
        trobats = [pas for pas in (passos or self.passos) if text in pas]
        self.assertEqual(len(trobats), 1, text)
        return trobats[0]

    def test_the_tools_are_installed_exactly_as_pinned(self):
        self.assertIn('--require-hashes -r requirements-dev.txt', self.un('pip install'))
        # Cap altre workflow no instal·la res: l’aplicació i la bateria no tenen dependències.
        for nom, text in TOTS.items():
            if nom != 'qualitat':
                self.assertNotIn('pip install', text, nom)

    def test_every_check_runs_and_none_can_be_skipped(self):
        comprova = self.un('scripts/qualitat.py')
        # Sense arguments: totes les comprovacions.
        self.assertIn('        run: python scripts/qualitat.py\n', comprova)
        # La cobertura es mesura amb la bateria sencera, també les proves del motor al navegador.
        self.assertIn("CEDIAL_EXIGEIX_PYODIDE: '1'", comprova)
        self.assertLess(self.passos.index(self.un('portal/obte_pyodide.py')), self.passos.index(comprova))
        for nom, text in TOTS.items():
            self.assertNotIn('continue-on-error', text, nom)

    def test_the_reports_are_kept_even_when_a_check_fails(self):
        desa = self.un('actions/upload-artifact')
        self.assertEqual(condition(desa), 'always()')
        for text in ['name: qualitat-${{ github.sha }}', '_qualitat/', 'docs/generada/sbom.json']:
            self.assertIn(text, desa)

    def test_secrets_are_searched_in_the_whole_history(self):
        secrets = job(QUALITAT, 'secrets')
        self.assertIn('fetch-depth: 0', secrets)
        self.assertIn('gitleaks/gitleaks-action@', secrets)

    def test_the_built_service_is_started_and_scanned(self):
        passos = steps(job(QUALITAT, 'servei'))
        ordre = [
            passos.index(self.un(text, passos))
            for text in ['run: python portal/construeix.py', 'python portal/serveix.py', 'zaproxy/action-baseline@']
        ]
        self.assertEqual(ordre, sorted(ordre))
        # L’anàlisi no pot obrir incidències al repositori pel seu compte.
        self.assertIn('allow_issue_writing: false', self.un('zaproxy/action-baseline@', passos))

    def test_static_analysis_covers_python_and_javascript(self):
        self.assertIn('language: [python, javascript-typescript]', CODEQL)
        self.assertIn('queries: security-extended', CODEQL)

    def test_every_workflow_starts_read_only_and_names_the_version_of_each_action(self):
        for nom, text in TOTS.items():
            with self.subTest(workflow=nom):
                self.assertIn('\npermissions:\n  contents: read\n', text)
                accions = re.findall(r'uses: (\S+)', text)
                self.assertTrue(accions)
                for accio in accions:
                    self.assertRegex(accio, r'^[\w.-]+/[\w./-]+@v\d+(\.\d+)*$')
        # Només escriuen els jobs que ho necessiten, i només el que necessiten.
        escriptures = sorted(set(re.findall(r'^ +([\w-]+): write$', '\n'.join(TOTS.values()), re.M)))
        self.assertEqual(escriptures, ['attestations', 'id-token', 'pages', 'security-events'])


if __name__ == '__main__':
    unittest.main()
