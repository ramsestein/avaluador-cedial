import copy
import unittest
from motor_cedial.m16 import evaluate

BASE = {'schema_version': 'M16-1.0', 'expedient': 'EXP-16', 'data_avaluacio': '2026-09-27', 'unitat': {'id': 'U1', 'solucio': 'S1', 'versio': '1', 'funcio': 'f', 'finalitat': 'g', 'context_us': 'h'}, 'resultats': {'m15': {'estat_compliment': 'pendent'}}, 'bloquejos': [], 'politica_conclusio': {'id': 'P', 'versio': '1', 'estat': 'pendent'}, 'plantilla_versionada': {'id': 'T', 'versio': '1', 'estat': 'pendent'}, 'seguiment': []}

class M16Tests(unittest.TestCase):
  def test_m16_pendent_sense_paquets(self):
    self.assertEqual(evaluate(BASE)['estat'], 'pendent_informacio')

  def test_m16_prepara_proposta_sense_decidir(self):
    data = copy.deepcopy(BASE)
    data['resultats']['m15'] = {'estat_compliment': 'conforme'}
    data['politica_conclusio']['estat'] = 'aprovat'; data['plantilla_versionada']['estat'] = 'aprovat'
    result = evaluate(data)
    self.assertEqual(result['estat'], 'proposta_preparada')
    self.assertEqual(result['proposta']['conclusio'], 'valoracio_pendent')
    self.assertFalse(result['habilitat_per_dictamens'])
