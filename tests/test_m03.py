from copy import deepcopy
import unittest
from unittest.mock import patch
from motor_cedial import m03


def obs(value, state='verificat'):
    if state != 'verificat':
        return {'valor': None, 'estat': state}
    return {
        'valor': value,
        'estat': state,
        'evidencies': ['E1'],
        'revisor': 'Revisor',
        'data_revisio': '2026-09-27',
        'justificacio': 'Revisat.',
    }


def entry(facts=None):
    unit = {
        'id': 'U1',
        'solucio': 'Solució',
        'versio': '1',
        'funcio': 'Funció',
        'finalitat': 'Prova',
        'context_us': 'Local',
    }
    values = {
        'mateixa_unitat': True,
        'mateix_context': True,
        'mateix_regim': True,
        'emissor_identificat': True,
        'canvis_materials': False,
    }
    values.update(facts or {})
    previous = {
        'id': 'PREV-1',
        'regim': 'MDR',
        'categoria': 'IIa',
        'emissor': 'Organització',
        'data': '2026-09-01',
        'document': 'Informe',
        'versio': '1',
        'unitat': deepcopy(unit),
        'justificacio': 'Regles documentades.',
    }
    return {
        'schema_version': 'M03-1.0',
        'expedient': 'M03-SINTETIC',
        'data_avaluacio': '2026-09-27',
        'unitat': unit,
        'classificacio_previa': previous,
        'evidencies': [{'id': 'E1', 'referencia': 'Informe', 'localitzador': '§1'}],
        'fets': {key: obs(value) for key, value in values.items()},
    }


class M03Tests(unittest.TestCase):
    def test_reuses_only_matching_dimension(self):
        result = m03.evaluate(entry())
        self.assertEqual((result['estat'], result['dimensions_reutilitzables']), ('resolt', ['MDR:IIa']))
        self.assertEqual(m03.evaluate(entry({'canvis_materials': True}))['estat'], 'revisio_experta')

    def test_missing_and_unit_mismatch_are_safe(self):
        data = entry()
        data['fets']['mateix_context'] = obs(None, 'desconegut')
        self.assertEqual(m03.evaluate(data)['estat'], 'pendent_informacio')
        data = entry()
        data['classificacio_previa']['unitat']['versio'] = '0'
        self.assertEqual(m03.evaluate(data)['estat'], 'revisio_experta')

    def test_deterministic_without_network_or_mutation(self):
        data = entry()
        original = deepcopy(data)
        with patch('socket.socket', side_effect=AssertionError('Sense xarxa')):
            self.assertEqual(m03.evaluate(data), m03.evaluate(data))
        self.assertEqual(data, original)


if __name__ == '__main__':
    unittest.main()
