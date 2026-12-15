import copy
import unittest
from unittest.mock import patch
from motor_cedial import m15, m16
from motor_cedial.m05 import digest
from motor_cedial.m16 import evaluate, InputError
from test_m15 import base as m15_base


def base(upstream=None):
    m15_entry = m15_base()
    upstream = upstream or m15.evaluate(m15_entry)
    return {
        'schema_version': 'M16-2.0',
        'expedient': 'EXP-15',
        'data_avaluacio': '2026-09-27',
        'unitat': copy.deepcopy(m15_entry['unitat']),
        'entrada_m15': m15_entry,
        'resultat_m15_sha256': digest(upstream),
        'resultats': {},
        'bloquejos': [],
        'politica_conclusio': {'id': 'P', 'versio': '1', 'estat': 'pendent'},
        'plantilla_versionada': {'id': 'T', 'versio': '1', 'estat': 'pendent'},
        'seguiment': [],
    }


def approve(data):
    data['politica_conclusio']['estat'] = 'aprovat'
    data['plantilla_versionada']['estat'] = 'aprovat'
    return data


def registry():
    lock, table = m16.load_package()
    return lock, dict(
        table, politiques_aprovades=[{'id': 'P', 'versio': '1'}], plantilles_aprovades=[{'id': 'T', 'versio': '1'}]
    )


def conforming_m15():
    """Resultat M15 conforme simulat: aquesta versió de M14 no permet arribar-hi."""
    return dict(m15.evaluate(m15_base()), estat='resolt', estat_compliment='conforme', bloqueig_resolutiu=False)


class M16Tests(unittest.TestCase):
    def test_m16_pendent_sense_paquets(self):
        result = evaluate(base())
        self.assertEqual(result['estat'], 'pendent_informacio')
        self.assertIn('M15_conforme', result['bloquejos'])

    def test_m16_no_accepta_m15_escrit_a_ma(self):
        data = approve(base())
        data['resultats'] = {'m15': {'estat_compliment': 'conforme'}}
        with self.assertRaises(InputError):
            evaluate(data)

    def test_m16_no_accepta_politica_i_plantilla_autodeclarades(self):
        upstream = conforming_m15()
        with patch.object(m15, 'evaluate', return_value=upstream):
            result = evaluate(approve(base(upstream)))
        self.assertEqual(result['estat'], 'pendent_informacio')
        self.assertEqual(result['bloquejos'], ['plantilla_versionada_aprovada', 'politica_conclusio_aprovada'])

    def test_m16_rebutja_empremta_m15_alterada(self):
        data = base()
        data['resultat_m15_sha256'] = '0' * 64
        with self.assertRaises(InputError):
            evaluate(data)

    def test_m16_prepara_proposta_sense_decidir(self):
        upstream = conforming_m15()
        with (
            patch.object(m15, 'evaluate', return_value=upstream),
            patch.object(m16, 'load_package', return_value=registry()),
        ):
            result = evaluate(approve(base(upstream)))
        self.assertEqual(result['estat'], 'proposta_preparada')
        self.assertEqual(result['proposta']['conclusio'], 'valoracio_pendent')
        self.assertFalse(result['habilitat_per_dictamens'])


if __name__ == '__main__':
    unittest.main()
