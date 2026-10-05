import json
import re
import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FORM = ROOT / 'formulari/index.html'
REVISOR = ROOT / 'revisor/index.html'


def question_ids():
    paths = [
        ROOT / 'disseny/M05-qualificacio-mdr-ivdr/formulari.json',
        ROOT / 'disseny/M06-classificacio-mdr-ivdr/formulari.json',
        ROOT / 'disseny/M07-via-reguladora/formulari.json',
        ROOT / 'disseny/M08-sistema-ia/formulari.json',
        ROOT / 'disseny/M09-ambit-ai-act/formulari.json',
        ROOT / 'disseny/M10-prohibicions-ai-act/formulari.json',
        ROOT / 'disseny/M11-alt-risc-producte/formulari.json',
        ROOT / 'disseny/M12-alt-risc-cas-us/formulari.json',
        ROOT / 'disseny/M13-transparencia-gpai/formulari.json',
    ]
    return [q['id'] for path in paths for q in json.loads(path.read_text())['preguntes']]


def reviewer_contract():
    node = r'''
const fs = require('fs');
const vm = require('vm');
const element = () => ({value:'',textContent:'',innerHTML:'',style:{},
  querySelector:()=>element(), querySelectorAll:()=>[], append:()=>{},
  remove:()=>{}, addEventListener:()=>{}});
global.window = {};
global.document = {getElementById:()=>element(), querySelector:()=>element(),
  querySelectorAll:()=>[], createElement:()=>element()};
vm.runInThisContext(fs.readFileSync('revisor/cataleg-fets.js','utf8'));
vm.runInThisContext(fs.readFileSync('revisor/m06-cribratge.js','utf8'));
vm.runInThisContext(fs.readFileSync('revisor/criteris-rols.js','utf8'));
vm.runInThisContext(fs.readFileSync('revisor/actors-rols.js','utf8'));
vm.runInThisContext(fs.readFileSync('revisor/guia-extraccio.js','utf8'));
const html = fs.readFileSync('revisor/index.html','utf8');
const source = html.match(/<script>\r?\n([\s\S]*?)\r?\n<\/script>/)[1];
vm.runInThisContext(source);
const c = window.CEDIAL_REVISOR_CONTRACT;
const ids = [...new Set([
  ...Object.keys(c.questionText), ...c.m06Questions, ...c.m08Questions,
  ...Object.entries(c.questionFields).flatMap(([module, fields]) =>
    fields.map((_, i) => `${module}-Q${String(i + 1).padStart(2, '0')}`)),
  ...c.inHouseQuestions
])];
const responses = Object.fromEntries(ids.map(id => [id, {declaracio:`declaracio-${id}`} ]));
c.load({format:'cedial-formulari-preparacio-1.0', identitat:{}, respostes:responses});
const facts = c.snapshot();
const carried = Object.values(facts).flatMap(f => Object.keys(f.declaracions_peticionari || {}));
const reviewed = c.build();
const sample = value => ({evidencies:[{id:'E1',referencia:'Document',localitzador:'p.1'}],fets:{monitoratge_fisiologic:{valor:value,estat:'verificat',evidencies:['E1'],revisor:'R',data_revisio:'2026-10-04',justificacio:'Revisat'}}});
const checks = {valid:c.validateReviewed(sample(false)),invalid:c.validateReviewed(sample('no')),
  missingEvidence:c.validateReviewed({...sample(true),evidencies:[]}),
  preserved:Object.keys(reviewed.fets).length===Object.keys(facts).length};
process.stdout.write(JSON.stringify({ids, carried, checks, matrices:{
  cribratge_mdr:c.matrixRules.cribratge_mdr,
  cribratge_ivdr:c.matrixRules.cribratge_ivdr
}}));
'''
    result = subprocess.run(['node', '-e', node], cwd=ROOT, check=True,
                            capture_output=True, text=True)
    return json.loads(result.stdout)


class FormulariRevisorCoverageTests(unittest.TestCase):
    def test_reviewed_export_types_and_evidence(self):
        checks = reviewer_contract()['checks']
        self.assertEqual(checks['valid'], [])
        self.assertTrue(checks['invalid'])
        self.assertTrue(checks['missingEvidence'])
        self.assertTrue(checks['preserved'])

    def test_form_contains_every_canonical_question(self):
        html = FORM.read_text()
        found = re.findall(r"\['((?:Q|M06-Q|M08-Q|M09-Q|M10-Q|M11-Q|M12-Q|M13-Q|Q-M07)[^']+)'", html)
        self.assertEqual(sorted(found), sorted(question_ids()))

    def test_reviewer_contract_covers_every_canonical_question(self):
        contract = reviewer_contract()
        self.assertEqual(sorted(contract['ids']), sorted(question_ids()))

    def test_every_form_declaration_survives_reviewer_loading(self):
        contract = reviewer_contract()
        self.assertEqual(sorted(contract['carried']), sorted(question_ids()))

    def test_m06_matrix_coverage_matches_engine_screen(self):
        contract = reviewer_contract()
        expected_mdr = [str(i) for i in range(1, 23) if i != 11] + ['11a', '11b', '11c']
        expected_ivdr = ['1.1', '1.2', '1.3', '2', '2D'] + [f'3{c}' for c in 'abcdefghijklm'] + ['4a', '4b', '5', '6', '7'] + [f'IR1.{i}' for i in range(1, 11)]
        self.assertEqual(contract['matrices']['cribratge_mdr'], expected_mdr)
        self.assertEqual(contract['matrices']['cribratge_ivdr'], expected_ivdr)

    def test_reviewer_preserves_duplicate_question_declarations(self):
        html = REVISOR.read_text()
        self.assertIn('declaracions_peticionari', html)
        self.assertIn('Declaració del peticionari', html)


if __name__ == '__main__':
    unittest.main()
