"""El contracte d’entrada de cada mòdul anomena la versió d’esquema que el seu validador accepta.

Una entrada escrita seguint el contracte no s’ha de rebutjar per la versió de l’esquema. Les entrades vàlides
dels 19 mòduls són les de l’expedient sintètic del portal, que el motor executa sense rebutjar-ne cap.
"""

import re
import unittest
from pathlib import Path

from portal import expedient_demo

ROOT = Path(__file__).resolve().parents[1]
MODULS = ['M%02d' % n for n in range(19)]


def contracte(modul):
    # El contracte de M05 és anterior a la convenció de noms dels altres.
    name = 'contracte-entrada.md' if modul == 'M05' else 'contracte-%s.md' % modul.lower()
    return (ROOT / 'motor_cedial' / name).read_text(encoding='utf-8')


class ContractesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.versions = {pas['modul']: pas['entrada']['schema_version'] for pas in expedient_demo.executa()}

    def test_every_module_has_a_valid_entry_to_compare_with(self):
        self.assertEqual(sorted(self.versions), MODULS)

    def test_the_title_names_the_schema_version_the_validator_accepts(self):
        for modul in MODULS:
            with self.subTest(modul=modul):
                title = contracte(modul).splitlines()[0]
                self.assertRegex(title, r'(^|[\s—·])%s($|[\s(])' % re.escape(self.versions[modul]))

    def test_no_contract_states_another_schema_version(self):
        for modul in MODULS:
            with self.subTest(modul=modul):
                stated = re.findall(r'`schema_version`\s*(?:=|:)\s*`"?([^`"]+)"?`', contracte(modul))
                self.assertEqual(set(stated) - {self.versions[modul]}, set())


if __name__ == '__main__':
    unittest.main()
