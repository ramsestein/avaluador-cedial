import copy
import unittest
from motor_cedial.m15 import evaluate, InputError

BASE = {'schema_version': 'M15-1.0', 'expedient': 'EXP-15', 'data_avaluacio': '2026-09-27', 'unitat': {'id': 'U1', 'solucio': 'S1', 'versio': '1', 'funcio': 'f', 'finalitat': 'g', 'context_us': 'h'}, 'obligacions': [], 'evidencies': [], 'revisions': [], 'derivacions': []}

class M15Tests(unittest.TestCase):
  def test_m15_bloqueja_sense_m14(self):
    result = evaluate(BASE)
    self.assertEqual(result['estat'], 'pendent_informacio')
    self.assertTrue(result['bloqueig_resolutiu'])

  def test_m15_conforme_amb_evidencia_requerida(self):
    data = copy.deepcopy(BASE)
    data['obligacions'] = [{'id': 'OB-1', 'subjecte': 'proveidor', 'criteri_acceptacio': 'registre', 'evidencies_requerides': ['E-1'], 'estat_aplicabilitat': 'aplicable'}]
    data['evidencies'] = [{'id': 'E-1', 'referencia': 'doc.pdf', 'localitzador': 'p1'}]
    data['revisions'] = [{'obligacio_id': 'OB-1', 'estat': 'conforme', 'revisor': 'R1', 'data': '2026-09-26', 'justificacio': 'verificat', 'evidencies': ['E-1']}]
    result = evaluate(data)
    self.assertEqual(result['estat'], 'resolt')
    self.assertEqual(result['estat_compliment'], 'conforme')

  def test_m15_rebutja_evidencia_inexistent(self):
    data = copy.deepcopy(BASE)
    data['obligacions'] = [{'id': 'OB-1', 'subjecte': 'proveidor', 'criteri_acceptacio': 'registre', 'evidencies_requerides': [], 'estat_aplicabilitat': 'aplicable'}]
    data['revisions'] = [{'obligacio_id': 'OB-1', 'estat': 'conforme', 'revisor': 'R1', 'data': '2026-09-26', 'justificacio': 'x', 'evidencies': ['E-404']}]
    try:
        evaluate(data)
    except InputError:
        return
    self.fail('S’havia d’invalidar una evidència inexistent')
