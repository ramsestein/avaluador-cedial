import copy
import unittest
from unittest.mock import patch
from motor_cedial import m15, m16
from motor_cedial.m05 import digest
from motor_cedial.m16 import evaluate, report, InputError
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
        # Com a la branca de l’equip, la revisió comercial confirma l’ús hospitalari (M16-R01, T-029).
        with patch.object(m15, 'evaluate', return_value=upstream):
            result = evaluate(commercial(approve(base(upstream))))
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
            result = evaluate(commercial(approve(base(upstream))))
        self.assertEqual(result['estat'], 'proposta_preparada')
        self.assertEqual(result['proposta']['conclusio'], 'valoracio_pendent')
        self.assertFalse(result['habilitat_per_dictamens'])


def commercial(data, aligned='si', case=None, registry_match=None):
    """Resultats de la revisió comercial que llegeixen les clàusules de la branca de l’equip (P-M16-002, P-M16-003)."""
    entries = {'validacio_adequacio_us_hospitalari': {'context_i_finalitat_alineats': aligned}}
    if registry_match is not None:
        entries['validacio_registre_ia_alt_risc'] = {'registre_correspon_producte': registry_match}
    data['resultats']['revisio_comercial'] = dict({'entrades': entries}, **({'cas': case} if case else {}))
    return data


def prepared(data):
    """Avalua amb M15 conforme i la política i la plantilla registrades com a aprovades."""
    upstream = conforming_m15()
    data['entrada_m15'] = m15_base()
    data['resultat_m15_sha256'] = digest(upstream)
    with (
        patch.object(m15, 'evaluate', return_value=upstream),
        patch.object(m16, 'load_package', return_value=registry()),
    ):
        return evaluate(approve(data))


class M16ClausulesTests(unittest.TestCase):
    """T-029: les clàusules internes de la branca de l’equip (M16 0.3.0) sobre l’entrada M16-2.0 de main."""

    def test_m16_incorpora_la_clausula_d_us_hospitalari(self):
        result = prepared(commercial(base()))
        self.assertEqual(result['estat'], 'proposta_preparada')
        self.assertEqual(result['proposta']['condicions'][0]['id'], 'M16-CI-001')
        self.assertIn('responsables clínics o funcionals', result['proposta']['condicions'][0]['text'])
        self.assertIn('## Condicions internes', report(result))
        self.assertFalse(result['habilitat_per_dictamens'])

    def test_m16_deixa_pendent_la_clausula_sense_confirmacio(self):
        for aligned in ['no_es_pot_determinar', 'no', '']:
            with self.subTest(valor=aligned):
                result = prepared(commercial(base(), aligned=aligned))
                self.assertEqual(result['estat'], 'pendent_informacio')
                self.assertIn('adequacio_us_hospitalari_confirmada', result['proposta']['pendents'])
                self.assertEqual(result['proposta']['condicions'], [])

    def test_m16_sense_revisio_comercial_la_clausula_queda_pendent(self):
        result = prepared(base())
        self.assertIn('adequacio_us_hospitalari_confirmada', result['proposta']['pendents'])

    def test_m16_annex_iii_registre_confirmat(self):
        result = prepared(commercial(base(), case='annex_iii', registry_match='si'))
        self.assertEqual(result['estat'], 'proposta_preparada')
        self.assertEqual([item['id'] for item in result['proposta']['condicions']], ['M16-CI-001', 'M16-CI-002'])
        self.assertIn('article 49.3', result['proposta']['condicions'][1]['text'])
        self.assertIn('registre nacional', report(result))
        self.assertNotIn('registre_ia_alt_risc_confirmat', result['proposta']['pendents'])

    def test_m16_annex_iii_registre_no_coincident_o_desconegut(self):
        for match, pending in [('no', 'registre_ia_alt_risc_no_coincident'), ('', 'registre_ia_alt_risc_confirmat')]:
            with self.subTest(valor=match):
                result = evaluate(commercial(base(), case='annex_iii', registry_match=match))
                self.assertIn(pending, result['proposta']['pendents'])
                self.assertIn('M16-CI-002', [item['id'] for item in result['proposta']['condicions']])

    def test_m16_conserva_les_comprovacions_de_main(self):
        data = commercial(approve(base()))
        data['resultats']['m15'] = {'estat_compliment': 'conforme'}
        with self.assertRaises(InputError):
            evaluate(data)
        result = evaluate(commercial(approve(base())))
        self.assertIn('politica_conclusio_aprovada', result['bloquejos'])

    def test_m16_el_paquet_0_4_0_inclou_les_decisions_de_les_clausules(self):
        lock, _ = m16.load_package()
        self.assertEqual(lock['versio'], '0.4.0')
        paths = {row['ruta'] for row in lock['fitxers']}
        self.assertTrue(
            {
                'disseny/decisions/P-M16-002-clausula-us-hospitalari.md',
                'disseny/decisions/P-M16-003-registre-annex-iii.md',
                'motor_cedial/paquet-m15.lock.json',
            }
            <= paths
        )


if __name__ == '__main__':
    unittest.main()
