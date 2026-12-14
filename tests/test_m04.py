from copy import deepcopy
import unittest
from unittest.mock import patch
from motor_cedial import m04


def entry(actor_state='verificat', role_state='verificat'):
    actor = {
        'id': 'A1',
        'nom': 'Hospital',
        'entitat_juridica': 'Entitat',
        'pais': 'ES',
        'activitats': ['desplegament'],
        'revisio': {
            'estat': actor_state,
            'evidencies': ['E1'],
            'revisor': 'Revisor',
            'data_revisio': '2026-09-27',
            'justificacio': 'Revisat.',
        },
    }
    role = {
        'actor_id': 'A1',
        'regim': 'AI_ACT',
        'rol': 'desplegador',
        'activitat_sustentadora': 'Decideix i controla l’ús',
        'evidencies': ['E1'],
        'revisio': {
            'estat': role_state,
            'evidencies': ['E1'],
            'revisor': 'Revisor',
            'data_revisio': '2026-09-27',
            'justificacio': 'Revisat.',
        },
    }
    return {
        'schema_version': 'M04-1.0',
        'expedient': 'M04-SINTETIC',
        'data_avaluacio': '2026-09-27',
        'unitat': {
            'id': 'U1',
            'solucio': 'Solució',
            'versio': '1',
            'funcio': 'Funció',
            'finalitat': 'Prova',
            'context_us': 'Local',
        },
        'actors': [actor],
        'evidencies': [{'id': 'E1', 'referencia': 'Contracte', 'localitzador': '§1'}],
        'rols': [role],
    }


class M04Tests(unittest.TestCase):
    def test_empty_inventory_or_actor_without_role_is_pending(self):
        data = entry()
        data['rols'] = []
        self.assertEqual(m04.evaluate(data)['estat'], 'pendent_informacio')
        data['actors'] = []
        self.assertEqual(m04.evaluate(data)['estat'], 'pendent_informacio')

    def test_conflicts_take_priority_over_missing_information(self):
        self.assertEqual(
            m04.evaluate(entry(actor_state='contradictori', role_state='declarat'))['estat'], 'revisio_experta'
        )
        self.assertEqual(
            m04.evaluate(entry(actor_state='declarat', role_state='contradictori'))['estat'], 'revisio_experta'
        )

    def test_regimes_evidence_and_duplicate_roles(self):
        data = entry()
        data['rols'][0]['regim'] = 'MDR'
        with self.assertRaises(m04.InputError):
            m04.evaluate(data)
        data = entry()
        data['rols'][0]['evidencies'] = []
        with self.assertRaises(m04.InputError):
            m04.evaluate(data)
        data = entry()
        data['rols'].append(deepcopy(data['rols'][0]))
        with self.assertRaises(m04.InputError):
            m04.evaluate(data)

    def test_multiple_roles_and_separate_regimes_have_sourced_transfer(self):
        data = entry()
        second = deepcopy(data['rols'][0])
        second['rol'] = 'proveidor'
        data['rols'].append(second)
        third = deepcopy(second)
        third.update(regim='MDR', rol='institucio_sanitaria')
        data['rols'].append(third)
        result = m04.evaluate(data)
        self.assertEqual(result['estat'], 'resolt')
        self.assertEqual(len(result['rols_revisats']), 3)
        self.assertEqual(len(result['fonts_rols']), 3)
        self.assertEqual(len(result['traspassos']['M07']['rols_producte']), 1)
        self.assertEqual(len(result['traspassos']['M09']['rols_ia']), 2)
        self.assertTrue(result['traspassos']['M09']['pendent'])

    def test_review_statuses_are_propagated(self):
        result = m04.evaluate(entry())
        self.assertEqual((result['estat'], len(result['rols_revisats'])), ('resolt', 1))
        self.assertEqual(m04.evaluate(entry(role_state='desconegut'))['estat'], 'pendent_informacio')
        self.assertEqual(m04.evaluate(entry(role_state='contradictori'))['estat'], 'revisio_experta')

    def test_unknown_actor_and_invalid_role_are_rejected(self):
        data = entry()
        data['rols'][0]['actor_id'] = 'NO'
        with self.assertRaises(m04.InputError):
            m04.evaluate(data)
        data = entry()
        data['actors'][0]['revisio']['evidencies'] = ['NO']
        with self.assertRaises(m04.InputError):
            m04.evaluate(data)
        data = entry()
        data['rols'][0].update(regim='IVDR', rol='fabricant')
        with self.assertRaises(m04.InputError):
            m04.evaluate(data)

    def test_deterministic_without_network_or_mutation(self):
        data = entry()
        original = deepcopy(data)
        with patch('socket.socket', side_effect=AssertionError('Sense xarxa')):
            self.assertEqual(m04.evaluate(data), m04.evaluate(data))
        self.assertEqual(data, original)


if __name__ == '__main__':
    unittest.main()
