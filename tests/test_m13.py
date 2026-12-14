from copy import deepcopy
import unittest
from unittest.mock import patch

from motor_cedial import m08, m09, m10, m13
from tests.test_m10 import entry as m10_entry
from tests.test_m09 import obs


def entry(facts=None):
    upstream10 = m10_entry()
    upstream09 = upstream10['entrada_m09']
    upstream08 = upstream09['entrada_m08']
    values = {
        'mateixa_unitat': True,
        'interaccio_directa_persona': False,
        'origen_artificial_obvi': False,
        'sortida_sintetica': False,
        'edicio_estandard_sense_canvi_semantic': False,
        'deteccio_emocio_o_categoritzacio_biometrica': False,
        'contingut_deepfake': False,
        'text_interes_public_generat': False,
        'revisio_editorial_humana': False,
        'model_gpai_integrat': False,
        'model_gpai_risc_sistemic_declarat': False,
    }
    values.update(facts or {})
    return {
        'schema_version': 'M13-1.0',
        'expedient': upstream08['expedient'],
        'data_avaluacio': '2026-09-20',
        'unitat': deepcopy(upstream08['unitat']),
        'entrada_m08': upstream08,
        'sha_m08': m08.digest(m08.evaluate(upstream08)),
        'entrada_m09': upstream09,
        'sha_m09': m09.digest(m09.evaluate(upstream09)),
        'entrada_m10': upstream10,
        'sha_m10': m10.digest(m10.evaluate(upstream10)),
        'evidencies': deepcopy(upstream10['evidencies']),
        'fets': {key: obs(value) for key, value in values.items()},
    }


class M13Tests(unittest.TestCase):
    def test_transparency_and_gpai_are_review_triggers(self):
        self.assertEqual(
            (m13.evaluate(entry())['estat'], m13.evaluate(entry())['disparadors_transparencia']), ('resolt', [])
        )
        result = m13.evaluate(
            entry(
                {
                    'interaccio_directa_persona': True,
                    'origen_artificial_obvi': False,
                    'sortida_sintetica': True,
                    'contingut_deepfake': True,
                    'model_gpai_integrat': True,
                    'model_gpai_risc_sistemic_declarat': True,
                }
            )
        )
        self.assertEqual(result['estat'], 'resolt')
        self.assertIn('informar_interaccio_art_50_1', result['disparadors_transparencia'])
        self.assertIn('marcat_sortida_sintetica_art_50_2', result['disparadors_transparencia'])
        self.assertIn('divulgacio_deepfake_art_50_4', result['disparadors_transparencia'])
        self.assertIn('revisar_risc_sistemic_gpai', result['disparadors_transparencia'])

    def test_unknown_and_identity_conflict_are_safe(self):
        data = entry()
        data['fets']['sortida_sintetica'] = {'valor': None, 'estat': 'desconegut'}
        self.assertEqual(m13.evaluate(data)['estat'], 'pendent_informacio')
        self.assertEqual(m13.evaluate(entry({'mateixa_unitat': False}))['estat'], 'revisio_experta')

    def test_is_deterministic_and_verifies_chain(self):
        data = entry()
        original = deepcopy(data)
        with patch('socket.socket', side_effect=AssertionError('Sense xarxa')):
            self.assertEqual(m13.evaluate(data), m13.evaluate(data))
        self.assertEqual(data, original)
        data = entry()
        data['sha_m08'] = '0' * 64
        with self.assertRaises(m13.InputError):
            m13.evaluate(data)


if __name__ == '__main__':
    unittest.main()
