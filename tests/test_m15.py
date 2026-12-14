import copy
import unittest
from unittest.mock import patch
from motor_cedial import m14
from motor_cedial.m05 import digest
from motor_cedial.m15 import evaluate, verify, InputError

UNIT = {'id': 'U1', 'solucio': 'S1', 'versio': '1', 'funcio': 'f', 'finalitat': 'g', 'context_us': 'h'}
M14 = {
    'schema_version': 'M14-1.0',
    'expedient': 'EXP-15',
    'data_avaluacio': '2026-09-27',
    'unitat': UNIT,
    'resultats_parcials': {},
    'fase': 'pre-implantacio',
    'rols_revisats': [],
    'paquet_obligacions': {'estat': 'pendent'},
    'dates_rellevants': {},
}
OBLIGATION = {
    'id': 'OB-1',
    'subjecte': 'proveidor',
    'criteri_acceptacio': 'registre',
    'evidencies_requerides': ['E-1'],
    'estat_aplicabilitat': 'aplicable',
}
EVIDENCE = {'id': 'E-1', 'referencia': 'doc.pdf', 'localitzador': 'p1'}
REVISION = {
    'obligacio_id': 'OB-1',
    'estat': 'conforme',
    'revisor': 'R1',
    'data': '2026-09-26',
    'justificacio': 'verificat',
    'evidencies': ['E-1'],
}


def base(upstream=None):
    upstream = upstream or m14.evaluate(M14)
    return {
        'schema_version': 'M15-2.0',
        'expedient': 'EXP-15',
        'data_avaluacio': '2026-09-27',
        'unitat': copy.deepcopy(UNIT),
        'entrada_m14': copy.deepcopy(M14),
        'resultat_m14_sha256': digest(upstream),
        'evidencies': [],
        'revisions': [],
        'derivacions': [],
    }


def resolved_m14(*obligations):
    """Resultat M14 resolt simulat: aquesta versió de M14 no en pot produir cap."""
    return dict(m14.evaluate(M14), estat='resolt', bloqueig_resolutiu=False, matriu_obligacions=list(obligations))


class M15Tests(unittest.TestCase):
    def test_m15_bloqueja_sense_matriu_m14(self):
        result = evaluate(base())
        self.assertEqual(result['estat'], 'pendent_informacio')
        self.assertTrue(result['bloqueig_resolutiu'])
        self.assertEqual(result['mancances_materials'], ['matriu_obligacions_m14'])

    def test_m15_no_accepta_obligacions_escrites_a_l_entrada(self):
        data = base()
        data['obligacions'] = [OBLIGATION]
        with self.assertRaises(InputError):
            evaluate(data)

    def test_m15_rebutja_empremta_m14_alterada(self):
        data = base()
        data['resultat_m14_sha256'] = '0' * 64
        with self.assertRaises(InputError):
            evaluate(data)

    def test_m15_unitat_diferent_de_m14_va_a_revisio(self):
        data = base()
        data['unitat']['versio'] = '2'
        self.assertEqual(evaluate(data)['estat'], 'revisio_experta')

    def test_m15_conforme_amb_matriu_m14_resolta(self):
        upstream = resolved_m14(OBLIGATION)
        data = base(upstream)
        data['evidencies'] = [EVIDENCE]
        data['revisions'] = [REVISION]
        with patch.object(m14, 'evaluate', return_value=upstream):
            result = evaluate(data)
        self.assertEqual(result['estat'], 'resolt')
        self.assertEqual(result['estat_compliment'], 'conforme')

    def test_m15_rebutja_revisio_d_obligacio_fora_de_la_matriu(self):
        upstream = resolved_m14(OBLIGATION)
        data = base(upstream)
        data['evidencies'] = [EVIDENCE]
        data['revisions'] = [dict(REVISION, obligacio_id='OB-404')]
        with patch.object(m14, 'evaluate', return_value=upstream), self.assertRaises(InputError):
            evaluate(data)

    def test_m15_rebutja_evidencia_inexistent(self):
        data = base()
        data['revisions'] = [dict(REVISION, evidencies=['E-404'])]
        with self.assertRaises(InputError):
            evaluate(data)

    def test_verify_falta_evidencia_requerida_queda_pendent(self):
        rows, missing, conflicts = verify([OBLIGATION], [dict(REVISION, evidencies=[])])
        self.assertEqual(rows[0]['resultat'], 'pendent_informacio')
        self.assertEqual((missing, conflicts), (['OB-1'], []))

    def test_verify_no_conforme_va_a_revisio(self):
        rows, missing, conflicts = verify([OBLIGATION], [dict(REVISION, estat='no_conforme')])
        self.assertEqual(rows[0]['resultat'], 'revisio_experta')
        self.assertEqual(conflicts, ['OB-1'])


if __name__ == '__main__':
    unittest.main()
