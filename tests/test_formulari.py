import json
import re
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / 'formulari/index.html').read_text()


class FormulariTests(unittest.TestCase):
    def test_all_versioned_questions_are_present_once(self):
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
        expected = [q['id'] for source in sources for q in json.loads(source.read_text())['preguntes']]
        found = re.findall(r"\['((?:Q|M06-Q|M08-Q|M09-Q|M10-Q|M11-Q|M12-Q|M13-Q|Q-M07)[^']+)'", HTML)
        self.assertEqual(len(expected), 144)
        self.assertEqual(sorted(found), sorted(expected))

    def test_form_is_explicitly_a_non_executable_preparation_record(self):
        self.assertIn('cedial-formulari-preparacio-1.0', HTML)
        self.assertIn('declaracions_pendents_de_revisio', HTML)
        self.assertIn('No és una entrada executable del motor ni un dictamen CEDIAL', HTML)
        self.assertNotIn('m05.evaluate', HTML)
        self.assertNotIn('m06.evaluate', HTML)
        self.assertNotIn('m07.evaluate', HTML)
        self.assertNotIn('m08.evaluate', HTML)

    def test_no_network_dependency_is_declared(self):
        self.assertNotIn('fetch(', HTML)
        self.assertNotIn('http://', HTML)
        self.assertNotIn('https://', HTML)
        self.assertIn('localStorage', HTML)


if __name__ == '__main__':
    unittest.main()
