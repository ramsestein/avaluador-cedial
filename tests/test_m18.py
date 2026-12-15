import copy
import unittest
from motor_cedial.m18 import evaluate

BASE = {
    'schema_version': 'M18-1.0',
    'expedient': 'EXP-18',
    'data_avaluacio': '2026-09-27',
    'decisio_m17': {'estat': 'favorable', 'proposta_id': 'P', 'versio': '1'},
    'condicions': [],
    'incidents': [],
    'canvis': [],
    'fonts_noves': [],
}


class M18Tests(unittest.TestCase):
    def test_m18_no_reavaluacio_si_no_hi_ha_canvis(self):
        result = evaluate(BASE)
        self.assertEqual(result['estat'], 'seguiment_actiu')
        self.assertFalse(result['necessitat_nova_avaluacio'])
        self.assertFalse(result['recalcul_automatic'])

    def test_m18_obre_tasca_per_font_nova(self):
        data = copy.deepcopy(BASE)
        data['fonts_noves'] = [{'id': 'F1', 'versio': '2', 'estat': 'pendent_revisio'}]
        result = evaluate(data)
        self.assertEqual(result['estat'], 'reavaluacio_requerida')
        self.assertEqual(result['tasques_seguiment'][0]['tipus'], 'revisio_font')
