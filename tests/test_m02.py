from copy import deepcopy
import unittest
from unittest.mock import patch

from motor_cedial import m02


def obs(value, state='verificat'):
    if state != 'verificat':
        return {'valor': None, 'estat': state}
    return {
        'valor': value,
        'estat': state,
        'evidencies': ['E1'],
        'revisor': 'Revisor de prova',
        'data_revisio': '2026-09-27',
        'justificacio': 'Justificació sintètica.',
    }


def entry(facts=None):
    return {
        'schema_version': 'M02-1.0',
        'expedient': 'M02-SINTETIC',
        'data_avaluacio': '2026-09-27',
        'unitat': {
            'id': 'U1',
            'solucio': 'Solució',
            'versio': '1',
            'funcio': 'Funció',
            'finalitat': 'Prova',
            'context_us': 'Local',
        },
        'evidencies': [{'id': 'E1', 'referencia': 'Document de prova', 'localitzador': '§1'}],
        'fets': facts or {'fet_a': obs(True)},
    }


class M02Tests(unittest.TestCase):
    def test_statuses_are_separated(self):
        result = m02.evaluate(
            entry(
                {
                    'validat': obs(True),
                    'declarat': obs(None, 'declarat'),
                    'desconegut': obs(None, 'desconegut'),
                    'conflicte': obs(None, 'contradictori'),
                }
            )
        )
        self.assertEqual(result['estat'], 'revisio_experta')
        self.assertEqual(result['fets_validats'], ['validat'])
        self.assertEqual(result['mancances'], ['declarat', 'desconegut'])
        self.assertEqual(result['contradiccions'], ['conflicte'])

    def test_invalid_evidence_and_dates_are_rejected(self):
        data = entry()
        data['fets']['fet_a']['evidencies'] = ['NO']
        with self.assertRaises(m02.InputError):
            m02.evaluate(data)
        data = entry()
        data['fets']['fet_a']['data_revisio'] = '2026-09-28'
        with self.assertRaises(m02.InputError):
            m02.evaluate(data)

    def test_is_deterministic_and_does_not_mutate(self):
        data = entry()
        original = deepcopy(data)
        with patch('socket.socket', side_effect=AssertionError('Sense xarxa')):
            self.assertEqual(m02.evaluate(data), m02.evaluate(data))
        self.assertEqual(data, original)


if __name__ == '__main__':
    unittest.main()
