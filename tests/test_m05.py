import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from motor_cedial.m05 import evaluate, canonical, report, load_package, InputError, PackageError, ROOT
from motor_cedial.__main__ import no_duplicates

CASES = json.loads((ROOT / 'tests/casos_m05.json').read_text())['casos']

def case(id='T02'):
    return copy.deepcopy(next(c['entrada'] for c in CASES if c['id'] == id))

class M05Tests(unittest.TestCase):
    def test_22_scenarios(self):
        for c in CASES:
            with self.subTest(c=c['id']):
                result = evaluate(c['entrada'])
                for key in ['qualificacio', 'regim', 'estat']:
                    self.assertEqual(result[key], c['esperat'][key])
                self.assertTrue(set(c['esperat']['regles']) <= {e['regla'] for e in result['traca']})
                self.assertFalse(result['habilitat_per_dictamens'])

    def test_every_rule_exercised(self):
        triggered = {t['regla'] for c in CASES for t in evaluate(c['entrada'])['traca']}
        self.assertEqual(triggered, {f'M05-R{i:02}' for i in range(1, 21)})

    def test_missing_material_facts_never_default_negative(self):
        for fact in ['unitat_delimitada','finalitat_coherent','es_software','cas_especial','ruo_conflictiu','finalitat_medica_propia','control_dispositiu','accio_mes_enlla','benefici_individual','finalitat_ivd','finalitat_mdr']:
            with self.subTest(fact=fact):
                d = case(); del d['fets'][fact]
                r = evaluate(d)
                self.assertEqual(r['estat'], 'pendent_informacio')
                self.assertNotEqual(r['qualificacio'], 'no_mdsw_via_ordinaria')
                self.assertIn(fact, [x['fet'] for x in r['mancances']])

    def test_declarations_not_verified(self):
        for status in ['declarat', 'desconegut', 'contradictori']:
            d = case(); d['fets']['finalitat_medica_propia']['estat'] = status
            if status == 'desconegut':
                d['fets']['finalitat_medica_propia']['valor'] = None
            self.assertEqual(evaluate(d)['estat'], 'revisio_experta' if status == 'contradictori' else 'pendent_informacio')

    def test_metadata_and_evidence_required(self):
        for key in ['evidencies', 'revisor', 'justificacio', 'data_revisio']:
            d = case(); del d['fets']['es_software'][key]
            with self.subTest(key=key), self.assertRaises(InputError):
                evaluate(d)

    def test_input_validation(self):
        mutations = [lambda d: d['fets']['es_software'].update(valor='yes'),
                     lambda d: d['fets']['es_software'].update(valor=1),
                     lambda d: d['fets']['es_software'].update(evidencies=['absent']),
                     lambda d: d['fets']['es_software'].update(data_revisio='2030-01-01'),
                     lambda d: d['fets'].update(es_softwar={}),
                     lambda d: d.update(aprovat=True),
                     lambda d: d.update(data_avaluacio='avui')]
        for mutation in mutations:
            d = case(); mutation(d)
            with self.assertRaises(InputError): evaluate(d)

    def test_deterministic_and_no_mutation(self):
        d = case(); before = canonical(d)
        r1 = evaluate(d); r2 = evaluate(json.loads(json.dumps(d, sort_keys=True)))
        self.assertEqual(canonical(r1), canonical(r2))
        self.assertEqual(report(r1), report(r2))
        self.assertEqual(canonical(d), before)

    def test_network_not_used(self):
        with patch('socket.socket', side_effect=AssertionError('Network forbidden')):
            self.assertEqual(evaluate(case())['regim'], 'MDR')

    def test_mixed_indeterminate_requires_expert(self):
        d = case('T06'); d['fets']['predomini_qualitatiu']['valor'] = 'indeterminat'
        r = evaluate(d)
        self.assertEqual((r['estat'],r['qualificacio'],r['regim']), ('revisio_experta','mdsw_propi','pendent'))

    def test_unknown_predominance_preserves_qualification(self):
        r = evaluate(case('T08'))
        self.assertEqual(r['qualificacio'], 'mdsw_propi')
        self.assertIn('Q18', [q for m in r['mancances'] for q in m['preguntes']])

    def test_special_case_blocks_ordinary_negative(self):
        d = case('T01'); d['fets']['cas_especial']['valor'] = True
        self.assertEqual(evaluate(d)['estat'], 'revisio_experta')
        self.assertEqual(evaluate(d)['qualificacio'], 'pendent')

    def test_accessory_unknown_blocks_negative(self):
        d = case('T01'); del d['fets']['accessori']
        self.assertEqual(evaluate(d)['estat'], 'pendent_informacio')
        self.assertEqual(evaluate(d)['qualificacio'], 'pendent')

    def test_medical_purpose_and_basic_action_need_review(self):
        d = case(); d['fets']['accio_mes_enlla']['valor'] = False
        self.assertEqual(evaluate(d)['estat'], 'revisio_experta')

    def test_conflicting_derived_purposes(self):
        d = case('T01'); d['fets']['finalitat_mdr']['valor'] = True
        r = evaluate(d)
        self.assertEqual(r['estat'], 'revisio_experta')
        self.assertEqual(r['qualificacio'], 'pendent')

    def test_control_own_purpose_not_accessory(self):
        d = case('T12'); d['fets']['regim_combinacio_clar']['valor'] = True
        r = evaluate(d)
        self.assertEqual((r['qualificacio'],r['regim']), ('mdsw_propi','MDR'))
        self.assertTrue(r['relacions']['control_dispositiu'])

    def test_unknown_device_relation_preserves_control(self):
        d = case('T11'); del d['fets']['relacio_dispositiu']
        r = evaluate(d)
        self.assertEqual((r['qualificacio'],r['regim'],r['estat']), ('software_control','IVDR','pendent_informacio'))

    def test_inconsistent_accessory_component(self):
        d = case('T10'); d['fets']['relacio_dispositiu']['valor'] = 'component'
        self.assertEqual(evaluate(d)['estat'], 'revisio_experta')

    def test_prior_never_bypasses_current_checks(self):
        d = case('T18'); d['fets']['previ_comparable']['valor'] = True
        self.assertEqual(evaluate(d)['qualificacio_previa'], 'discrepant_amb_recalcul')
        self.assertEqual(evaluate(d)['estat'], 'revisio_experta')
        d['qualificacio_previa']['regim'] = 'MDR'
        self.assertEqual(evaluate(d)['qualificacio_previa'], 'concordant_amb_recalcul')
        del d['fets']['finalitat_ivd']
        self.assertEqual(evaluate(d)['regim'], 'pendent')

    def test_prior_noncomparable_does_not_pollute_new_calculation(self):
        d = case('T18')
        self.assertEqual(evaluate(d)['regim'], 'MDR')
        del d['fets']['previ_comparable']
        self.assertEqual(evaluate(d)['estat'], 'resolt')
        self.assertEqual(evaluate(d)['qualificacio_previa'], 'no_reutilitzada')

    def test_context_does_not_change_qualification(self):
        for context in [{'us_intern':True}, {'fase':'pilot'}, {'ce_declarat':False}, {'notes':'cloud; supervisió humana'}]:
            d=case(); d['context'].update(context)
            r=evaluate(d)
            self.assertEqual((r['qualificacio'],r['regim']), ('mdsw_propi','MDR'))

    def test_modules_evaluated_separately(self):
        archive,clinical=case('T01'),case('T20')
        archive['context']['modular']=True
        self.assertNotEqual(evaluate(archive)['qualificacio'],evaluate(clinical)['qualificacio'])

    def test_lock_detects_modified_source(self):
        lock, _, _ = load_package()
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);(root/'motor_cedial').mkdir()
            (root/'motor_cedial/paquet-m05.lock.json').write_text(json.dumps(lock))
            first=root/lock['fitxers'][0]['ruta'];first.parent.mkdir(parents=True)
            first.write_text('changed')
            with self.assertRaises(PackageError):load_package(root)

    def test_duplicate_json_keys_rejected(self):
        with self.assertRaises(InputError):json.loads('{"fets":{},"fets":{}}',object_pairs_hook=no_duplicates)

if __name__ == '__main__': unittest.main()
