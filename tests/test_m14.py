import copy
import unittest
from unittest.mock import patch
from motor_cedial import m14
from motor_cedial.m14 import evaluate, InputError

BASE = {
    'schema_version': 'M14-1.0',
    'expedient': 'EXP-14',
    'data_avaluacio': '2026-09-27',
    'unitat': {'id': 'U1', 'solucio': 'S1', 'versio': '1', 'funcio': 'f', 'finalitat': 'g', 'context_us': 'h'},
    'resultats_parcials': {},
    'fase': 'pre-implantacio',
    'rols_revisats': [],
    'paquet_obligacions': {'estat': 'pendent'},
    'dates_rellevants': {},
}


def registry(*packages):
    lock, table = m14.load_package()
    return lock, dict(table, paquets_aprovats=[{'id': i, 'versio': v} for i, v in packages])


class M14Tests(unittest.TestCase):
    def test_m14_bloca_sense_paquet_aprovat(self):
        result = evaluate(BASE)
        self.assertEqual(result['estat'], 'pendent_informacio')
        self.assertTrue(result['bloqueig_resolutiu'])
        self.assertEqual(result['matriu_obligacions'], [])

    def test_m14_no_accepta_un_paquet_autodeclarat_aprovat(self):
        data = copy.deepcopy(BASE)
        data['paquet_obligacions'] = {'estat': 'aprovat', 'id': 'P-OB-1', 'versio': '0.1.0'}
        result = evaluate(data)
        self.assertEqual(result['estat'], 'pendent_informacio')
        self.assertTrue(result['bloqueig_resolutiu'])
        self.assertFalse(result['paquet_registrat'])
        self.assertIn('paquet_declarat_aprovat_no_registrat', result['obligacions_pendents_aplicabilitat'])

    def test_m14_paquet_registrat_sense_regles_no_resol(self):
        data = copy.deepcopy(BASE)
        data['paquet_obligacions'] = {'estat': 'aprovat', 'id': 'P-OB-1', 'versio': '0.1.0'}
        with patch.object(m14, 'load_package', return_value=registry(('P-OB-1', '0.1.0'))):
            result = evaluate(data)
        self.assertTrue(result['paquet_registrat'])
        self.assertEqual(result['estat'], 'pendent_informacio')
        self.assertEqual(result['matriu_obligacions'], [])
        self.assertEqual(result['obligacions_pendents_aplicabilitat'], ['regles_obligacions_executables'])
        self.assertFalse(result['habilitat_per_dictamens'])

    def test_m14_versio_diferent_del_registre_no_compta(self):
        data = copy.deepcopy(BASE)
        data['paquet_obligacions'] = {'estat': 'aprovat', 'id': 'P-OB-1', 'versio': '0.2.0'}
        with patch.object(m14, 'load_package', return_value=registry(('P-OB-1', '0.1.0'))):
            self.assertFalse(evaluate(data)['paquet_registrat'])

    def test_m14_rebutja_camps_extra(self):
        data = copy.deepcopy(BASE)
        data['extra'] = True
        with self.assertRaises(InputError):
            evaluate(data)

    def test_m14_determinista(self):
        self.assertEqual(evaluate(BASE), evaluate(copy.deepcopy(BASE)))


if __name__ == '__main__':
    unittest.main()
