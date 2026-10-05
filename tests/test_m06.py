from copy import deepcopy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from motor_cedial import m06, m05
from m06_fixtures import DESIGN, ROOT, fixture, obs, refresh


class M06Tests(unittest.TestCase):
    def base(self, id='M06-C04'):
        return fixture(next(x for x in DESIGN if x['id'] == id))

    def test_46_design_cases_and_rule_coverage(self):
        activated = set()
        for case in DESIGN:
            with self.subTest(case=case['id']):
                result = m06.evaluate(fixture(case))
                self.assertEqual(result['estat'], case['estat_esperat'])
                self.assertEqual(result['classe_proposada'], case['classe_esperada'])
                rules = {x['regla'] for x in result['traca']}
                self.assertTrue(set(case['regles_esperades']) <= rules, set(case['regles_esperades'])-rules)
                activated |= rules
        all_rules = {r['id'] for r in json.loads((ROOT/m06.SPEC).read_text())['regles']}
        self.assertEqual(activated, all_rules)

    def test_deterministic_without_mutation_or_network(self):
        data = self.base(); original = deepcopy(data)
        with patch('socket.socket', side_effect=AssertionError('No network')):
            a = m06.evaluate(data); b = m06.evaluate(data)
        self.assertEqual(a, b)
        self.assertEqual(data, original)
        self.assertFalse(a['habilitat_per_dictamens'])
        self.assertEqual(a['mode'], 'prototip_no_aprovat')

    def test_absence_of_each_required_screen_row_blocks(self):
        for id in ['M06-C04','M06-C26']:
            data = self.base(id); regime = next(iter(data['cribratge']))
            for row in list(data['cribratge'][regime]):
                with self.subTest(regime=regime, row=row):
                    changed = deepcopy(data); del changed['cribratge'][regime][row]
                    result = m06.evaluate(changed)
                    self.assertEqual(result['estat'], 'pendent_informacio')
                    self.assertIsNone(result['classe_proposada'])

    def test_missing_clinical_inputs_never_become_low_risk(self):
        for field in ['decisio_diagnostic_terapia','impacte_mort_irreversible','impacte_greu_cirurgia','monitoratge_fisiologic','contracepcio','bucle_tancat']:
            data = self.base(); del data['fets'][field]
            with self.subTest(field=field):
                self.assertEqual(m06.evaluate(data)['estat'], 'pendent_informacio')

    def test_unknown_child_not_material_when_parent_false(self):
        data = self.base('M06-C11')
        for field in ['impacte_mort_irreversible','impacte_greu_cirurgia','monitoratge_vital_perill_immediat']:
            del data['fets'][field]
        self.assertEqual(m06.evaluate(data)['classe_proposada'], 'I')

    def test_positive_child_false_parent_conflicts(self):
        for field in ['impacte_mort_irreversible','impacte_greu_cirurgia','monitoratge_vital_perill_immediat']:
            data = self.base('M06-C11'); data['fets'][field] = obs(True)
            self.assertEqual(m06.evaluate(data)['estat'], 'revisio_experta')
        data = self.base('M06-C26'); data['fets']['ivd_r2_marcador_d'] = obs(True)
        self.assertEqual(m06.evaluate(data)['estat'], 'revisio_experta')

    def test_forged_or_stale_m05_rejected(self):
        data = self.base(); data['resultat_m05_sha256'] = '0'*64
        with self.assertRaises(m06.InputError): m06.evaluate(data)
        data = self.base(); data['entrada_m05']['unitat']['versio'] = 'changed'
        with self.assertRaises(m06.InputError): m06.evaluate(data)

    def test_actual_unit_changes_require_requalification(self):
        for field in ['id','versio','finalitat','funcio','context_us']:
            data = self.base(); data['unitat'][field] = 'changed'
            self.assertEqual(m06.evaluate(data)['estat'], 'revisio_experta')

    def test_relation_must_agree_with_m05(self):
        data = self.base(); data['fets']['relacio'] = obs('nomes_control')
        self.assertEqual(m06.evaluate(data)['estat'], 'revisio_experta')

    def test_maximum_candidate_does_not_bypass_unknown(self):
        data = self.base('M06-C06'); del data['fets']['contracepcio']
        result = m06.evaluate(data)
        self.assertEqual(result['estat'], 'pendent_informacio')
        self.assertIsNone(result['classe_proposada'])
        self.assertIn('III', [x['classe'] for x in result['classes_candidates']])

    def test_screen_fact_disagreement(self):
        data = self.base(); data['cribratge']['MDR']['11a'] = obs('no_aplicable')
        self.assertEqual(m06.evaluate(data)['estat'], 'revisio_experta')

    def test_control_missing_or_cross_regime(self):
        data = self.base('M06-C13'); del data['dispositiu_controlat']
        self.assertEqual(m06.evaluate(data)['estat'], 'pendent_informacio')
        data = self.base('M06-C13'); data['dispositiu_controlat'].update(regim='IVDR',classe='A')
        self.assertEqual(m06.evaluate(data)['estat'], 'revisio_experta')

    def test_previous_class_never_fills_missing_facts(self):
        data = self.base('M06-C33'); del data['fets']['impacte_mort_irreversible']
        result = m06.evaluate(data)
        self.assertEqual(result['estat'],'pendent_informacio')
        self.assertEqual(result['comparacio_previa'],'pendent_contrast')

    def test_invalid_values_dates_and_evidence(self):
        for value in [1,0,'true',[],{}]:
            data = self.base(); data['fets']['contracepcio']['valor'] = value
            with self.subTest(value=value), self.assertRaises(m06.InputError): m06.evaluate(data)
        for key, value in [('evidencies',[]),('revisor',''),('justificacio',''),('data_revisio','2026-09-18')]:
            data = self.base(); data['fets']['contracepcio'][key] = value
            with self.subTest(key=key), self.assertRaises(m06.InputError): m06.evaluate(data)
        data = self.base(); data['fets']['contracepcio']['evidencies'] = ['MISSING']
        with self.assertRaises(m06.InputError): m06.evaluate(data)

    def test_unknown_fields_rejected(self):
        for where in ['root','fets','screen']:
            data = self.base()
            obj = data if where=='root' else data['fets'] if where=='fets' else data['cribratge']['MDR']
            obj['unexpected'] = obs(False)
            with self.assertRaises(m06.InputError): m06.evaluate(data)

    def test_calibrator_or_control_claim_in_matrix_requires_review(self):
        for row in ['IR1.5', 'IR1.6']:
            data = self.base('M06-C26'); data['cribratge']['IVDR'][row] = obs('aplicable')
            result = m06.evaluate(data)
            self.assertEqual(result['estat'], 'revisio_experta')
            self.assertIn('M06-V24', {x['regla'] for x in result['traca']})

    def test_conflict_precedes_missing(self):
        data = self.base(); data['fets']['contracepcio'] = {'estat':'contradictori','valor':None}
        del data['fets']['impacte_mort_irreversible']
        self.assertEqual(m06.evaluate(data)['estat'],'revisio_experta')

    def test_rule15_beats_residual_and_rule6_not_default(self):
        self.assertEqual(m06.evaluate(self.base('M06-C12'))['classe_proposada'],'IIb')
        data = self.base('M06-C26'); data['cribratge'] = {}
        self.assertIsNone(m06.evaluate(data)['classe_proposada'])

    def test_locked_file_mutation_and_manifest_omission_detected(self):
        lock = json.loads((ROOT/'motor_cedial/paquet-m06.lock.json').read_text())
        with tempfile.TemporaryDirectory() as d:
            temp = Path(d)
            for entry in lock['fitxers']:
                target = temp/entry['ruta']; target.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(ROOT/entry['ruta'],target)
            path = temp/'motor_cedial/paquet-m06.lock.json'; path.write_text(json.dumps(lock))
            m06.load_package(temp)
            table = temp/m06.SPEC; original = table.read_text(); table.write_text(original+' ')
            with self.assertRaises(m06.PackageError): m06.load_package(temp)
            table.write_text(original)
            lock['fitxers'].pop(); path.write_text(json.dumps(lock))
            with self.assertRaises(m06.PackageError): m06.load_package(temp)

    def test_cli_report_no_overwrite_and_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as d:
            temp=Path(d); inp=temp/'input.json'; inp.write_text(json.dumps(self.base()))
            out=temp/'out'
            cmd=[sys.executable,'-m','motor_cedial',str(inp),'--modul','M06','--sortida',str(out)]
            result=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn('IIa',(out/'informe.md').read_text())
            before=(out/'resultat.json').read_bytes()
            self.assertEqual(subprocess.run(cmd,cwd=ROOT,capture_output=True).returncode,2)
            self.assertEqual((out/'resultat.json').read_bytes(),before)
            inp.write_text('{"schema_version":"M06-1.0","schema_version":"M06-1.0"}')
            self.assertEqual(subprocess.run(cmd,cwd=ROOT,capture_output=True).returncode,2)


if __name__ == '__main__': unittest.main()
