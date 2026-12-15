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
DESPLEGAMENT = (ROOT / '.github/workflows/desplegament.yml').read_text(encoding='utf-8')
TOTS = {'portal': PORTAL, 'tests': PROVES, 'qualitat': QUALITAT, 'codeql': CODEQL, 'desplegament': DESPLEGAMENT}
BATERIA = 'python -m unittest discover -s tests'


def job(text, name):
    """Text d’un job: des de la seva clau fins al job següent."""
    found = re.search(r'^  %s:\n((?:(?:    .*)?\n)+)' % re.escape(name), text, re.M)
    return found.group(1) if found else ''


def jobs(text):
    """Noms dels jobs d’un workflow: les claus del primer nivell de «jobs:»."""
    return re.findall(r'^  ([\w-]+):\n', text.split('\njobs:\n', 1)[1], re.M)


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
        node = re.search(r"actions/setup-node@\S+.*\n(?:.*\n)*?\s+node-version: '(\d+)'", PORTAL)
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

    def test_provenance_is_signed_only_on_the_main_branch(self):
        # H-12: en una pull request, github.sha és un commit de fusió que no queda a cap branca; i una execució
        # manual es pot llançar des de qualsevol branca. Només se signa el que s’ha integrat a main.
        procedencia = job(PORTAL, 'procedencia')
        self.assertIn("    if: github.event_name == 'push' && github.ref == 'refs/heads/main'\n", procedencia)
        self.assertEqual(len(re.findall(r'^    if: ', procedencia, re.M)), 1)
        self.assertNotIn('pull_request', procedencia)
        # Cap altre job no pot signar.
        self.assertEqual(PORTAL.count('attestations: write'), 1)
        self.assertEqual(PORTAL.count('actions/attest-build-provenance@'), 1)
        # El que se signa és el lloc que construeix GitHub Actions, no el que Sliplane construeix i serveix:
        # els comentaris no poden dir que és el mateix.
        self.assertNotIn('és el mateix que es desplega', PORTAL)
        comentari = re.search(r'((?:^  #.*\n)+)  procedencia:\n', PORTAL, re.M)
        self.assertIsNotNone(comentari)
        for text in ['GitHub Actions', 'Sliplane', 'main']:
            self.assertIn(text, comentari.group(1))


class DesplegamentWorkflowTests(unittest.TestCase):
    """Després de cada desplegament, una persona passa la prova de fum contra el servei desplegat (RF-031).

    El desplegament el fa la plataforma des de la branca principal (ADR-003): aquí no es desplega res.
    """

    def test_it_is_started_by_a_person_and_by_nothing_else(self):
        disparadors = re.search(r'^on:\n((?:  .*\n|\n)+)', DESPLEGAMENT, re.M).group(1)
        self.assertEqual(re.findall(r'^  (\w+):', disparadors, re.M), ['workflow_dispatch'])

    def test_it_runs_the_smoke_test_against_the_address_it_is_given(self):
        (pas,) = [pas for pas in steps(job(DESPLEGAMENT, 'fum')) if 'portal/fum.py' in pas]
        self.assertIn('python portal/fum.py "$ADRECA"', pas)
        self.assertIn('ADRECA: ${{ inputs.adreca }}', pas)
        self.assertEqual(condition(pas), '')
        self.assertNotIn('continue-on-error', DESPLEGAMENT)

    def test_what_the_person_writes_is_never_part_of_a_command(self):
        # El que escriu qui llança el flux arriba per l’entorn. Dins d’una ordre s’interpretaria com a ordre.
        ordres = re.findall(r'^        run: (?:\|\n((?:          .*\n)+)|(.*)\n)', DESPLEGAMENT, re.M)
        self.assertTrue(ordres)
        for bloc, linia in ordres:
            self.assertNotIn('${{', bloc + linia)

    def test_the_password_comes_from_the_secrets_of_the_repository(self):
        (pas,) = [pas for pas in steps(job(DESPLEGAMENT, 'fum')) if 'portal/fum.py' in pas]
        self.assertIn('CEDIAL_USUARI: ${{ secrets.CEDIAL_USUARI }}', pas)
        self.assertIn('CEDIAL_CONTRASENYA: ${{ secrets.CEDIAL_CONTRASENYA }}', pas)
        # Enlloc més: ni com a entrada del flux ni escrita al fitxer.
        self.assertEqual(DESPLEGAMENT.count('CEDIAL_CONTRASENYA'), 2)
        self.assertNotIn('contrasenya:', DESPLEGAMENT.split('\njobs:\n')[0].lower())

    def test_it_deploys_nothing(self):
        self.assertEqual(jobs(DESPLEGAMENT), ['fum'])
        self.assertNotRegex(DESPLEGAMENT, r': write\b')
        for paraula in ['sliplane.io/api', 'docker', 'deploy-pages']:
            self.assertNotIn(paraula, DESPLEGAMENT)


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

    def test_the_running_service_is_checked_with_the_smoke_test(self):
        # El servei engegat es comprova amb la mateixa prova de fum que es fa servir contra el desplegament
        # (RF-031), amb el cicle d’escriptura, i abans de l’anàlisi dinàmica. No amb dues peticions soltes.
        passos = steps(job(QUALITAT, 'servei'))
        fum = self.un('python portal/fum.py http://127.0.0.1:8080 --escriu', passos)
        self.assertEqual(condition(fum), '')
        self.assertNotIn('continue-on-error', fum)
        ordre = [
            next(i for i, pas in enumerate(passos) if text in pas)
            for text in ['python portal/serveix.py', 'python portal/fum.py', 'zaproxy/action-baseline@']
        ]
        self.assertEqual(ordre, sorted(ordre))
        self.assertNotIn('curl --silent --show-error --fail --output /dev/null', job(QUALITAT, 'servei'))

    def test_static_analysis_covers_python_and_javascript(self):
        self.assertIn('language: [python, javascript-typescript]', CODEQL)
        self.assertIn('queries: security-extended', CODEQL)

    def test_every_workflow_starts_read_only_and_only_the_jobs_that_need_it_can_write(self):
        for nom, text in TOTS.items():
            with self.subTest(workflow=nom):
                self.assertIn('\npermissions:\n  contents: read\n', text)
        # Només escriuen els jobs que ho necessiten, i només el que necessiten.
        escriptures = sorted(set(re.findall(r'^ +([\w-]+): write$', '\n'.join(TOTS.values()), re.M)))
        self.assertEqual(escriptures, ['attestations', 'id-token', 'pages', 'security-events'])

    def test_every_action_is_pinned_to_a_commit(self):
        # H-11: una etiqueta (@v7) es pot moure a un altre commit sense que canviï res aquí; una empremta de
        # commit, no. La versió que correspon a l’empremta va al costat, en un comentari, per poder-la revisar.
        empremtes = {}
        for nom, text in TOTS.items():
            usos = re.findall(r'^ +(?:- )?uses: (.*)$', text, re.M)
            self.assertTrue(usos, nom)
            self.assertEqual(len(usos), text.count('uses:'), nom)
            for us in usos:
                with self.subTest(workflow=nom, accio=us):
                    fixada = re.fullmatch(r'([\w.-]+/[\w.-]+)(?:/[\w./-]+)?@([0-9a-f]{40}) # v\d+\.\d+\.\d+', us)
                    self.assertIsNotNone(fixada, 'No està fixada per empremta de commit, amb la versió al costat.')
                    empremtes.setdefault(fixada.group(1), set()).add(fixada.group(2))
        # Cada acció, amb la mateixa empremta a tot arreu.
        self.assertEqual({accio: len(fixades) for accio, fixades in empremtes.items() if len(fixades) != 1}, {})
        # La imatge amb què s’executa l’anàlisi dinàmica es fixa pel seu resum, no per una etiqueta.
        zap = self.un('zaproxy/action-baseline@', steps(job(QUALITAT, 'servei')))
        self.assertRegex(
            zap, r'\n          docker_name: ghcr\.io/zaproxy/zaproxy@sha256:[0-9a-f]{64} # \d+\.\d+\.\d+\n'
        )

    def test_every_job_has_a_time_limit(self):
        # H-24: sense límit, un job que es queda penjat ocupa un executor fins a sis hores.
        for nom, text in TOTS.items():
            noms = jobs(text)
            self.assertTrue(noms, nom)
            self.assertEqual(len(noms), len(re.findall(r'^    runs-on: ', text, re.M)), nom)
            for nom_job in noms:
                with self.subTest(workflow=nom, job=nom_job):
                    limit = re.search(r'^    timeout-minutes: (\d+)$', job(text, nom_job), re.M)
                    self.assertIsNotNone(limit, 'El job no té timeout-minutes.')
                    self.assertTrue(5 <= int(limit.group(1)) <= 60, limit.group(1))


if __name__ == '__main__':
    unittest.main()
