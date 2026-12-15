from copy import deepcopy
import unittest
from unittest.mock import patch
from tests.test_m09 import entry as m09_entry, obs
from motor_cedial import m09, m10


def entry(facts=None):
    upstream = m09_entry()
    values = {name: False for name in m10.FACTS}
    values['mateixa_unitat'] = True
    values.update(facts or {})
    return {
        'schema_version': 'M10-1.0',
        'expedient': upstream['expedient'],
        'data_avaluacio': '2026-09-20',
        'unitat': deepcopy(upstream['unitat']),
        'entrada_m09': upstream,
        'resultat_m09_sha256': m09.digest(m09.evaluate(upstream)),
        'evidencies': deepcopy(upstream['evidencies']),
        'fets': {key: obs(value) for key, value in values.items()},
    }


class M10Tests(unittest.TestCase):
    def test_all_negative_is_only_no_indicator(self):
        r = m10.evaluate(entry())
        self.assertEqual(
            (r['estat'], r['estat_cribratge'], r['bloqueig_resolutiu']), ('resolt', 'sense_indici_identificat', False)
        )

    def test_indicators_never_confirm_infringement(self):
        for field in [
            'manipulacio_o_engany_danyificatiu',
            'raspallat_facial_no_dirigit',
            'rbi_temps_real_espai_public_aplicacio_llei',
        ]:
            r = m10.evaluate(entry({field: True}))
            self.assertEqual(
                (r['estat'], r['estat_cribratge'], r['bloqueig_resolutiu']),
                ('revisio_experta', 'indici_prohibicio', True),
            )

    def test_exceptions_and_unknowns_are_safe(self):
        r = m10.evaluate(entry({'inferència_emocio_feina_educacio': True, 'emocio_finalitat_medica_o_seguretat': True}))
        self.assertEqual(r['estat_cribratge'], 'sense_indici_identificat')
        data = entry()
        data['fets']['puntuacio_social_perjudicial'] = {'valor': None, 'estat': 'desconegut'}
        self.assertEqual(m10.evaluate(data)['estat'], 'pendent_informacio')

    def test_deterministic_and_chain_is_verified(self):
        data = entry()
        original = deepcopy(data)
        with patch('socket.socket', side_effect=AssertionError('xarxa')):
            self.assertEqual(m10.evaluate(data), m10.evaluate(data))
        self.assertEqual(data, original)
        data = entry()
        data['resultat_m09_sha256'] = '0' * 64
        with self.assertRaises(m10.InputError):
            m10.evaluate(data)

    def test_observation_contract_is_the_one_of_m09(self):
        # Un fet verificat sense revisor o sense justificació no pot acabar en «sense_indici_identificat».
        fet = 'puntuacio_social_perjudicial'
        for camp, valor in [('revisor', ''), ('revisor', None), ('revisor', 123), ('justificacio', '  ')]:
            data = entry()
            data['fets'][fet][camp] = valor
            with self.subTest(camp=camp, valor=valor), self.assertRaises(m10.InputError):
                m10.evaluate(data)
        # Les metadades es validen en qualsevol estat, i una evidència ha de ser un identificador de text.
        data = entry()
        data['fets'][fet] = {'valor': None, 'estat': 'declarat', 'data_revisio': 'ahir'}
        with self.assertRaises(m10.InputError):
            m10.evaluate(data)
        data = entry()
        data['fets'][fet]['evidencies'] = [['E1']]
        with self.assertRaises(m10.InputError):
            m10.evaluate(data)
        # El que M09 accepta, M10 també: un fet declarat amb la justificació del peticionari.
        data = entry()
        data['fets'][fet] = {'valor': False, 'estat': 'declarat', 'justificacio': 'Declarat pel sol·licitant.'}
        self.assertEqual(m10.evaluate(data)['estat'], 'pendent_informacio')


if __name__ == '__main__':
    unittest.main()
