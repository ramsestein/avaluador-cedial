from copy import deepcopy
import unittest
from unittest.mock import patch
from motor_cedial import m01


def entry(conflicts=None):
    return {
        'schema_version': 'M01-1.0',
        'expedient': 'M01-SINTETIC',
        'data_avaluacio': '2026-09-27',
        'unitat': {
            'id': 'U1',
            'solucio': 'Solució',
            'versio': '1',
            'funcio': 'Funció',
            'finalitat': 'Prova',
            'context_us': 'Local',
        },
        'fase': 'pilot',
        'sollicitant': 'Equip CEDIAL de prova',
        'responsables': ['Responsable funcional', 'Responsable tècnic'],
        'conflictes_interes': conflicts if conflicts is not None else ['Cap conflicte declarat'],
        'derivacions_inicials': ['privacitat', 'seguretat'],
        'evidencies': [{'id': 'E1', 'referencia': 'Memòria', 'localitzador': '§1'}],
    }


class M01Tests(unittest.TestCase):
    def test_delimits_complete_expedient(self):
        result = m01.evaluate(entry())
        self.assertEqual((result['estat'], result['abast_cedial']), ('resolt', 'pendent_acceptacio_institucional'))

    def test_missing_conflict_declaration_is_pending(self):
        self.assertEqual(m01.evaluate(entry([]))['estat'], 'pendent_informacio')

    def test_deterministic_without_network_or_mutation(self):
        data = entry()
        original = deepcopy(data)
        with patch('socket.socket', side_effect=AssertionError('Sense xarxa')):
            self.assertEqual(m01.evaluate(data), m01.evaluate(data))
        self.assertEqual(data, original)


if __name__ == '__main__':
    unittest.main()
