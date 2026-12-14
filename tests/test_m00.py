from copy import deepcopy
import unittest
from unittest.mock import patch

from motor_cedial import m00


def entry():
    return {'schema_version': 'M00-1.0', 'expedient': 'M00-SINTETIC', 'data_avaluacio': '2026-09-20'}


class M00Tests(unittest.TestCase):
    def test_snapshot_is_deterministic_and_complete(self):
        data = entry()
        original = deepcopy(data)
        with patch('socket.socket', side_effect=AssertionError('Sense xarxa')):
            result = m00.evaluate(data)
            self.assertEqual(result, m00.evaluate(data))
        self.assertEqual(data, original)
        self.assertEqual(
            [row['modul'] for row in result['paquets']], ['M05', 'M06', 'M07', 'M08', 'M09', 'M10', 'M11', 'M12', 'M13']
        )

    def test_invalid_input_is_rejected(self):
        for change in [lambda data: data.update(extra=True), lambda data: data.update(data_avaluacio='20/09/2026')]:
            data = entry()
            change(data)
            with self.assertRaises(m00.InputError):
                m00.evaluate(data)


if __name__ == '__main__':
    unittest.main()
