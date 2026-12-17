"""La revisió de software comercial del revisor, amb la prova de la branca de l’equip (commit d424dba).

`tests/test_revisor_comercial.cjs` carrega el revisor real en un DOM fals de node i en comprova la càrrega, el
desament, l’exportació, la represa de la sessió i el canvi de ruta. Es fa servir tal com la va escriure l’equip:
l’empremta en garanteix que no s’ha adaptat al revisor de main.
"""

import hashlib
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROVA = ROOT / 'tests' / 'test_revisor_comercial.cjs'
EMPREMTA_EQUIP = 'e3ecac2212e0d9badc7f9c99b2dcafa3fbb2be6862eeb02a2896bdef22150abe'


class RevisorComercialTests(unittest.TestCase):
    def test_the_team_test_is_used_as_the_team_wrote_it(self):
        contingut = PROVA.read_bytes().replace(b'\r\n', b'\n')
        self.assertEqual(hashlib.sha256(contingut).hexdigest(), EMPREMTA_EQUIP)

    def test_the_team_test_of_the_commercial_review_passes(self):
        resultat = subprocess.run(
            ['node', str(PROVA.relative_to(ROOT))], cwd=ROOT, capture_output=True, text=True, encoding='utf-8'
        )
        self.assertEqual(resultat.returncode, 0, resultat.stderr[-4000:])
        self.assertIn(
            'Ruta comercial: càrrega, conservació, exportació, represa i canvi de ruta correctes.', resultat.stdout
        )


if __name__ == '__main__':
    unittest.main()
