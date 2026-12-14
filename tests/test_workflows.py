"""El portal no es publica sense la bateria de proves en verd.

Un lloc de GitHub Pages és públic encara que el repositori sigui privat. El workflow que el publica ha de passar
la bateria abans de construir-lo, en tots els casos en què pot publicar. El fitxer es llegeix com a text: el
projecte no depèn de cap biblioteca per llegir YAML.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PORTAL = (ROOT / '.github/workflows/portal.yml').read_text(encoding='utf-8')
PROVES = (ROOT / '.github/workflows/tests.yml').read_text(encoding='utf-8')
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
        obte, bateria = [[i for i, pas in enumerate(passos) if text in pas] for text in ['portal/obte_pyodide.py', BATERIA]]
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
        self.assertEqual(condition(self.passos[self.index('actions/upload-pages-artifact')]), "steps.pages.outputs.publica == 'true'")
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


if __name__ == '__main__':
    unittest.main()
