import copy
import unittest
from motor_cedial.m14 import evaluate, InputError

BASE = {
    'schema_version': 'M14-1.0', 'expedient': 'EXP-14', 'data_avaluacio': '2026-09-27',
    'unitat': {'id': 'U1', 'solucio': 'S1', 'versio': '1', 'funcio': 'f', 'finalitat': 'g', 'context_us': 'h'},
    'resultats_parcials': {}, 'fase': 'pre-implantacio', 'rols_revisats': [],
    'paquet_obligacions': {'estat': 'pendent'}, 'dates_rellevants': {}
}

class M14Tests(unittest.TestCase):
  def test_m14_bloca_sense_paquet_aprovat(self):
    result = evaluate(BASE)
    self.assertEqual(result['estat'], 'pendent_informacio')
    self.assertTrue(result['bloqueig_resolutiu'])
    self.assertEqual(result['matriu_obligacions'], [])

  def test_m14_aprovat_manté_porta_segura_sense_regles(self):
    data = copy.deepcopy(BASE)
    data['paquet_obligacions'] = {'estat': 'aprovat', 'id': 'P-OB-1', 'versio': '0.1.0'}
    result = evaluate(data)
    self.assertEqual(result['estat'], 'resolt')
    self.assertEqual(result['matriu_obligacions'], [])
    self.assertFalse(result['habilitat_per_dictamens'])

  def test_m14_rebutja_camps_extra(self):
    data = copy.deepcopy(BASE); data['extra'] = True
    try:
        evaluate(data)
    except InputError:
        return
    self.fail('S’havia d’invalidar un camp extra')

  def test_m14_determinista(self):
    self.assertEqual(evaluate(BASE), evaluate(copy.deepcopy(BASE)))
