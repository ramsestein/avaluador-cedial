import json
import re
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / 'formulari/index.html').read_text(encoding='utf-8')


def question_ids():
    """Les preguntes dels formularis versionats que la pàgina ha de portar, de M05 a M13."""
    sources = [
        ROOT / 'disseny/M05-qualificacio-mdr-ivdr/formulari.json',
        ROOT / 'disseny/M06-classificacio-mdr-ivdr/formulari.json',
        ROOT / 'disseny/M07-via-reguladora/formulari.json',
        ROOT / 'disseny/M08-sistema-ia/formulari.json',
        ROOT / 'disseny/M09-ambit-ai-act/formulari.json',
        ROOT / 'disseny/M10-prohibicions-ai-act/formulari.json',
        ROOT / 'disseny/M11-alt-risc-producte/formulari.json',
        ROOT / 'disseny/M12-alt-risc-cas-us/formulari.json',
        ROOT / 'disseny/M13-transparencia-gpai/formulari.json',
    ]
    return [q['id'] for source in sources for q in json.loads(source.read_text(encoding='utf-8'))['preguntes']]


class FormulariTests(unittest.TestCase):
    def test_all_versioned_questions_are_present_once(self):
        expected = question_ids()
        found = re.findall(r"\['((?:Q|M06-Q|M08-Q|M09-Q|M10-Q|M11-Q|M12-Q|M13-Q|Q-M07)[^']+)'", HTML)
        self.assertGreater(len(expected), 0)
        self.assertEqual(sorted(found), sorted(expected))

    def test_active_forms_have_no_ivdr_rule_or_route(self):
        self.assertNotIn('cribratge_ivdr', HTML)
        self.assertNotIn('possible-regime', HTML)
        self.assertNotIn('ivd_r', HTML)
        self.assertNotIn('value="IVDR"', HTML)

    def test_form_is_explicitly_a_non_executable_preparation_record(self):
        self.assertIn('cedial-formulari-preparacio-1.0', HTML)
        self.assertIn('declaracions_pendents_de_revisio', HTML)
        self.assertIn('No és una entrada executable del motor ni un dictamen CEDIAL', HTML)
        self.assertNotIn('m05.evaluate', HTML)
        self.assertNotIn('m06.evaluate', HTML)
        self.assertNotIn('m07.evaluate', HTML)
        self.assertNotIn('m08.evaluate', HTML)

    def test_m06_q12_is_generated_internally_not_declared_by_petitioner(self):
        self.assertIn('El cribratge de les regles MDR es generarà durant la revisió', HTML)
        self.assertIn("const generatedScreen = id === 'M06-Q12'", HTML)
        self.assertIn("article.classList.add('informative')", HTML)
        self.assertNotIn('data-screen-rule', HTML)
        self.assertNotIn('Declara les 22 regles MDR per separat', HTML)
        self.assertIn('No cal declarar l’aplicabilitat de les regles', HTML)

    def test_m06_device_control_details_are_conditional_and_descriptive(self):
        design = json.loads((ROOT / 'disseny/M06-classificacio-mdr-ivdr/formulari.json').read_text(encoding='utf-8'))
        question = next(q for q in design['preguntes'] if q['id'] == 'M06-Q39')
        self.assertEqual(question['camp'], 'control_dispositiu_detall')
        self.assertIn('no resolta', question['mostrar_si'])
        self.assertIn('control/influència', question['mostrar_si'])
        self.assertIn('M06-Q39', HTML)
        self.assertIn('["M06-Q03","M06-Q39"]', HTML)
        self.assertIn("const hidden=article.classList.contains('hidden');", HTML)
        self.assertIn('if(hidden&&!draft)return;', HTML)
        self.assertIn('hasResponse(article) || evidence || pendingControlDetail', HTML)
        self.assertIn('ordres o paràmetres', HTML)
        self.assertIn('Diagrama funcional o de control', HTML)

    def test_no_network_dependency_is_declared(self):
        self.assertNotIn('fetch(', HTML)
        self.assertNotIn('http://', HTML)
        self.assertNotIn('https://', HTML)
        self.assertIn('localStorage', HTML)


if __name__ == '__main__':
    unittest.main()
