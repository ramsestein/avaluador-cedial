from copy import deepcopy
import unittest
from unittest.mock import patch

from motor_cedial import m05, m06, m07, m08, m09, m10, m11
from tests.m06_fixtures import fixture, obs as obs07
from tests.test_m09 import entry as m09_entry, obs


def m07_entry(regime='MDR', hypotheses=None):
    upstream = fixture(
        {'id': 'M11-SINTETIC', 'nom': 'Producte fictici M11', 'regim': regime, 'hipotesis': hypotheses or {}}
    )
    values = [
        ('mateixa_unitat', True),
        ('rol_revisat', True),
        ('via_solicitada', 'ordinaria'),
        ('via_especial', False),
        ('esteril', False),
        ('funcio_mesura', False),
        ('quirurgic_reutilitzable', False),
    ]
    return {
        'schema_version': 'M07-2.0',
        'expedient': upstream['expedient'],
        'data_avaluacio': upstream['data_avaluacio'],
        'unitat': deepcopy(upstream['unitat']),
        'entrada_m06': upstream,
        'resultat_m06_sha256': m05.digest(m06.evaluate(upstream)),
        'evidencies': deepcopy(upstream['evidencies']),
        'fets': {key: obs07(value) for key, value in values},
    }


def compatible_m09(m07_data, m08_facts=None):
    data = m09_entry(m08_facts=m08_facts)
    data['expedient'] = m07_data['expedient']
    data['unitat'] = deepcopy(m07_data['unitat'])
    data['entrada_m08']['expedient'] = m07_data['expedient']
    data['entrada_m08']['unitat'] = deepcopy(m07_data['unitat'])
    data['resultat_m08_sha256'] = m08.digest(m08.evaluate(data['entrada_m08']))
    return data


def compatible_m10(m09_data):
    values = {name: False for name in m10.FACTS}
    values['mateixa_unitat'] = True
    return {
        'schema_version': 'M10-1.0',
        'expedient': m09_data['expedient'],
        'data_avaluacio': '2026-09-20',
        'unitat': deepcopy(m09_data['unitat']),
        'entrada_m09': m09_data,
        'resultat_m09_sha256': m09.digest(m09.evaluate(m09_data)),
        'evidencies': deepcopy(m09_data['evidencies']),
        'fets': {key: obs(value) for key, value in values.items()},
    }


def entry(facts=None, m09_facts=None):
    upstream07 = m07_entry('MDR', {'decisio_diagnostic_terapia': True})
    upstream09 = compatible_m09(upstream07, m09_facts)
    upstream10 = compatible_m10(upstream09)
    values = {
        'mateixa_unitat': True,
        'cobert_annex_i': True,
        'sistema_o_component_seguretat': True,
        'avaluacio_tercer_requerida': True,
    }
    values.update(facts or {})
    return {
        'schema_version': 'M11-1.0',
        'expedient': upstream07['expedient'],
        'data_avaluacio': '2026-09-20',
        'unitat': deepcopy(upstream07['unitat']),
        'entrada_m07': upstream07,
        'sha_m07': m07.digest(m07.evaluate(upstream07)),
        'entrada_m09': upstream09,
        'sha_m09': m09.digest(m09.evaluate(upstream09)),
        'entrada_m10': upstream10,
        'sha_m10': m10.digest(m10.evaluate(upstream10)),
        'evidencies': deepcopy(upstream10['evidencies']),
        'fets': {key: obs(value) for key, value in values.items()},
    }


class M11Tests(unittest.TestCase):
    def test_accumulates_article_6_1_conditions(self):
        result = m11.evaluate(entry())
        self.assertEqual((result['estat'], result['alt_risc_via_producte']), ('resolt', True))
        for field in ['cobert_annex_i', 'sistema_o_component_seguretat', 'avaluacio_tercer_requerida']:
            with self.subTest(field=field):
                result = m11.evaluate(entry({field: False}))
                if field == 'avaluacio_tercer_requerida':
                    self.assertEqual(result['estat'], 'revisio_experta')
                else:
                    self.assertEqual((result['estat'], result['alt_risc_via_producte']), ('resolt', False))

    def test_safe_gates_for_unknown_conflict_and_non_applicable_scope(self):
        data = entry()
        data['fets']['cobert_annex_i'] = {'valor': None, 'estat': 'desconegut'}
        self.assertEqual(m11.evaluate(data)['estat'], 'pendent_informacio')
        self.assertEqual(m11.evaluate(entry({'mateixa_unitat': False}))['estat'], 'revisio_experta')
        no_scope = entry(m09_facts={'inferencia': False, 'tecnica': 'regles_manuals_només'})
        self.assertEqual(m11.evaluate(no_scope)['estat'], 'no_aplicable')

    def test_is_deterministic_and_verifies_chain(self):
        data = entry()
        original = deepcopy(data)
        with patch('socket.socket', side_effect=AssertionError('Sense xarxa')):
            self.assertEqual(m11.evaluate(data), m11.evaluate(data))
        self.assertEqual(data, original)
        data = entry()
        data['sha_m09'] = '0' * 64
        with self.assertRaises(m11.InputError):
            m11.evaluate(data)


if __name__ == '__main__':
    unittest.main()
