import copy
import unittest
from motor_cedial.m17 import evaluate

BASE = {
    'schema_version': 'M17-1.0',
    'expedient': 'EXP-17',
    'data_avaluacio': '2026-09-27',
    'proposta_id': 'PROP-1',
    'deliberacio': {},
    'participants': ['P1'],
    'abstencions': [],
    'decisio_institucional': {
        'estat': 'pendent',
        'data': None,
        'responsable': None,
        'justificacio': None,
        'signatura': None,
    },
    'condicions': [],
}


class M17Tests(unittest.TestCase):
    def test_m17_pendent_fins_decisio(self):
        self.assertEqual(evaluate(BASE)['estat'], 'pendent_informacio')

    def test_m17_registra_decisio_adoptada(self):
        data = copy.deepcopy(BASE)
        data['decisio_institucional'] = {
            'estat': 'favorable_amb_condicions',
            'data': '2026-09-27',
            'responsable': 'C1',
            'justificacio': 'acta',
            'signatura': 'SIG',
        }
        result = evaluate(data)
        self.assertEqual(result['estat'], 'registre_preparat')
        self.assertFalse(result['habilitat_per_dictamens'])
