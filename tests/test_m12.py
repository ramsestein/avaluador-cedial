from copy import deepcopy
import unittest
from unittest.mock import patch

from motor_cedial import m09, m10, m12
from tests.test_m10 import entry as m10_entry
from tests.test_m09 import obs


def entry(facts=None):
    upstream10 = m10_entry()
    upstream09 = upstream10['entrada_m09']
    values = {
        'mateixa_unitat': True,
        'cas_annex_iii': 'cap',
        'filtre_art_6_3_documentat': False,
        'perfilat_persones_fisiques': False,
    }
    values.update(facts or {})
    return {
        'schema_version': 'M12-1.0',
        'expedient': upstream09['expedient'],
        'data_avaluacio': '2026-09-20',
        'unitat': deepcopy(upstream09['unitat']),
        'entrada_m09': upstream09,
        'sha_m09': m09.digest(m09.evaluate(upstream09)),
        'entrada_m10': upstream10,
        'sha_m10': m10.digest(m10.evaluate(upstream10)),
        'evidencies': deepcopy(upstream10['evidencies']),
        'fets': {key: obs(value) for key, value in values.items()},
    }


class M12Tests(unittest.TestCase):
    def test_annex_iii_and_profiling_are_resolved_conservatively(self):
        self.assertEqual((m12.evaluate(entry())['estat'], m12.evaluate(entry())['alt_risc_via_us']), ('resolt', False))
        high = m12.evaluate(entry({'cas_annex_iii': 'ocupacio'}))
        self.assertEqual((high['estat'], high['alt_risc_via_us']), ('resolt', True))
        profiled = m12.evaluate(
            entry({'cas_annex_iii': 'ocupacio', 'perfilat_persones_fisiques': True, 'filtre_art_6_3_documentat': True})
        )
        self.assertEqual((profiled['estat'], profiled['alt_risc_via_us']), ('resolt', True))

    def test_filter_and_missing_data_do_not_close_the_case(self):
        filtered = m12.evaluate(entry({'cas_annex_iii': 'ocupacio', 'filtre_art_6_3_documentat': True}))
        self.assertEqual((filtered['estat'], filtered['alt_risc_via_us']), ('revisio_experta', None))
        data = entry()
        data['fets']['cas_annex_iii'] = {'valor': None, 'estat': 'desconegut'}
        self.assertEqual(m12.evaluate(data)['estat'], 'pendent_informacio')
        self.assertEqual(m12.evaluate(entry({'mateixa_unitat': False}))['estat'], 'revisio_experta')

    def test_is_deterministic_and_verifies_chain(self):
        data = entry()
        original = deepcopy(data)
        with patch('socket.socket', side_effect=AssertionError('Sense xarxa')):
            self.assertEqual(m12.evaluate(data), m12.evaluate(data))
        self.assertEqual(data, original)
        data = entry()
        data['sha_m10'] = '0' * 64
        with self.assertRaises(m12.InputError):
            m12.evaluate(data)


if __name__ == '__main__':
    unittest.main()
