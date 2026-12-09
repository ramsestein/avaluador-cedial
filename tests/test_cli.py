"""La línia d’ordres escriu els tres fitxers i mostra l’empremta que demanen els mòduls següents."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from motor_cedial.m05 import digest

ROOT = Path(__file__).resolve().parents[1]


def run(*args):
    return subprocess.run([sys.executable, '-m', 'motor_cedial', *map(str, args)], cwd=ROOT, capture_output=True,
                          text=True, encoding='utf-8', env={**os.environ, 'PYTHONUTF8': '1'})


class CliTests(unittest.TestCase):
    def test_writes_the_outputs_and_prints_the_result_fingerprint(self):
        with tempfile.TemporaryDirectory() as tmp:
            # L’entrada M05 que l’exemple M06 incorpora com a antecedent, amb l’empremta que en declara.
            m06_entry = json.loads((ROOT / 'exemples/M06/diagnostic-III.json').read_text(encoding='utf-8'))
            entrada = Path(tmp) / 'entrada-m05.json'
            entrada.write_text(json.dumps(m06_entry['entrada_m05'], ensure_ascii=False), encoding='utf-8')
            sortida = Path(tmp) / 'M05'
            result = run(entrada, '--modul', 'M05', '--sortida', sortida)
            self.assertEqual(result.returncode, 0, result.stderr)
            lines = result.stdout.splitlines()
            self.assertTrue(lines[0].endswith('Prototip no aprovat.'), lines[0])
            written = json.loads((sortida / 'resultat.json').read_text(encoding='utf-8'))
            # És l’empremta que una entrada M06 ha de declarar a «resultat_m05_sha256».
            self.assertEqual(lines[1], 'Empremta del resultat (sha256): ' + digest(written))
            self.assertEqual(sorted(path.name for path in sortida.iterdir()), ['entrada.json', 'informe.md', 'resultat.json'])
            self.assertEqual(json.loads((sortida / 'entrada.json').read_text(encoding='utf-8')), m06_entry['entrada_m05'])
            self.assertEqual(digest(written), m06_entry['resultat_m05_sha256'])

    def test_refuses_an_existing_output_folder_and_invalid_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            existing = run(ROOT / 'exemples/M05/diagnostic-sintetic.json', '--sortida', tmp)
            self.assertEqual(existing.returncode, 2)
            self.assertIn('No s’ha completat l’avaluació', existing.stderr)
            self.assertEqual(list(Path(tmp).iterdir()), [])
            broken = Path(tmp) / 'entrada.json'
            broken.write_text('{"schema_version": "2.0", "schema_version": "2.0"}', encoding='utf-8')
            duplicated = run(broken, '--sortida', Path(tmp) / 'sortida')
            self.assertEqual(duplicated.returncode, 2)
            self.assertIn('Clau JSON duplicada', duplicated.stderr)
            self.assertFalse((Path(tmp) / 'sortida').exists())


if __name__ == '__main__':
    unittest.main()
