import json
import re
import subprocess
import unittest
from pathlib import Path

from motor_cedial import m06
from m06_fixtures import DESIGN, fixture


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
    return [q['id'] for path in paths for q in json.loads(path.read_text(encoding='utf-8'))['preguntes']]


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
responses['M06-Q39'] = {declaracio:'Envia una ordre per ajustar el dispositiu després de confirmació professional.',evidencies_declarades:'E12 · especificació d’interfície, §4'};
const ruleKeysForDeclaration = c.matrixGroups.cribratge_mdr.flatMap(group => group.criteris);
responses['M06-Q12'] = {declaracio:Object.fromEntries(ruleKeysForDeclaration.map(rule => [rule, {
  valor:'aplicable', justificacio:`Declaració ${rule}`, evidencies_declarades:`manual, §${rule}`
}]))};
c.load({format:'cedial-formulari-preparacio-1.0', identitat:{}, respostes:responses});
const facts = c.snapshot();
const carried = Object.values(facts).flatMap(f => Object.keys(f.declaracions_peticionari || {}));
const reviewed = c.build();
const ruleKeys = c.matrixRules.cribratge_mdr;
const clinicalFacts = Object.fromEntries([
  ['decisio_diagnostic_terapia',false],['monitoratge_fisiologic',false],
  ['relacio','independent'],['contracepcio',false],['bucle_tancat',false]
].map(([key,value])=>[key,{valor:value,estat:'verificat'}]));
const engineScreen = c.buildM06Cribratge(clinicalFacts, 'Revisor prova', '2026-10-08');
const pendingScreen = c.buildM06Cribratge({}).MDR;
const overrideFacts = {...clinicalFacts,cribratge_mdr:{valor:{'9':{
  valor:'aplicable',estat:'verificat',evidencies:['E1'],revisor:'Revisor prova',
  data_revisio:'2026-10-08',justificacio:'Excepció documental.',manual_override:true
}}}};
const overrideScreen = c.buildM06Cribratge(overrideFacts,'Revisor prova','2026-10-08');
const motorInput = JSON.parse(fs.readFileSync('exemples/M06/diagnostic-III.json','utf8'));
const reviewedMotor = {...motorInput,fets:{...motorInput.fets,cribratge_mdr:{
  valor:c.buildM06Cribratge(motorInput.fets).MDR,estat:'derivat',evidencies:[],justificacio:'Cribratge generat.'
}}};
const engineEntry = c.buildM06Entry(motorInput,reviewedMotor,'Revisor prova','2026-10-08');
 const importedForReviewer = JSON.parse(JSON.stringify(motorInput));
 importedForReviewer.cribratge.MDR['9']={valor:'aplicable',estat:'verificat',evidencies:['E-SINTETICA'],
   revisor:'Revisor anterior',data_revisio:'2026-09-17',justificacio:'Excepció prèviament documentada.'};
 c.load(importedForReviewer);
const loadedMotorRows = Object.keys(c.snapshot().cribratge_mdr.valor);
const preservedOverrides = Object.values(c.snapshot().cribratge_mdr.valor).filter(row=>row.manual_override).length;
const preservedException = c.snapshot().cribratge_mdr.valor['9'].valor;
const sample = value => ({evidencies:[{id:'E1',referencia:'Document',localitzador:'p.1'}],fets:{monitoratge_fisiologic:{valor:value,estat:'verificat',evidencies:['E1'],revisor:'R',data_revisio:'2026-10-04',justificacio:'Revisat'}}});
const checks = {valid:c.validateReviewed(sample(false)),invalid:c.validateReviewed(sample('no')),
  missingEvidence:c.validateReviewed({...sample(true),evidencies:[]}),
  preserved:Object.keys(reviewed.fets).length===Object.keys(facts).length};
 process.stdout.write(JSON.stringify({ids, carried, checks, matrices:{
  cribratge_mdr:c.matrixRules.cribratge_mdr,
  groups:c.matrixGroups.cribratge_mdr,
  applicantDeclarationPresent:Object.hasOwn(facts.cribratge_mdr,'declaracions_peticionari'),
  loadedMotorRows,
  preservedOverrides,
  preservedException,
  controlDetail:facts.control_dispositiu_detall,
  controlDetailGuidance:c.guidanceFor('control_dispositiu_detall',{pregunta_id:'M06-Q39'})[0],
  reviewerOutputEvidence:reviewed.respostes['M06-Q39']?.evidencies_declarades,
  engineScreen,
  pendingScreen,
  overrideScreen,
  engineEntry,
  obsoleteRegimePresent:Object.hasOwn(c.matrixRules,'cribratge_ivdr')
}}));
'''
    result = subprocess.run(['node', '-e', node], cwd=ROOT, check=True,
                            capture_output=True, text=True, encoding='utf-8')
    return json.loads(result.stdout)


class FormulariRevisorCoverageTests(unittest.TestCase):
    def test_reviewed_export_types_and_evidence(self):
        checks = reviewer_contract()['checks']
        self.assertEqual(checks['valid'], [])
        self.assertTrue(checks['invalid'])
        self.assertTrue(checks['missingEvidence'])
        self.assertTrue(checks['preserved'])

    def test_form_contains_every_canonical_question(self):
        html = FORM.read_text(encoding='utf-8')
        found = re.findall(r"\['((?:Q|M06-Q|M08-Q|M09-Q|M10-Q|M11-Q|M12-Q|M13-Q|Q-M07)[^']+)'", html)
        self.assertEqual(sorted(found), sorted(question_ids()))

    def test_reviewer_contract_covers_every_canonical_question(self):
        contract = reviewer_contract()
        self.assertEqual(sorted(contract['ids']), sorted(question_ids()))

    def test_every_applicant_declaration_survives_reviewer_loading(self):
        contract = reviewer_contract()
        self.assertEqual(sorted(contract['carried']), sorted(set(question_ids()) - {'M06-Q12'}))

    def test_control_detail_and_document_reference_reach_reviewer(self):
        matrices = reviewer_contract()['matrices']
        detail = matrices['controlDetail']
        self.assertEqual(detail['declaracions_peticionari']['M06-Q39'],
                         'Envia una ordre per ajustar el dispositiu després de confirmació professional.')
        self.assertEqual(detail['evidencies'], [])
        self.assertEqual(matrices['reviewerOutputEvidence'],
                         'E12 · especificació d’interfície, §4')
        self.assertIn('Documents que declara el peticionari (pendents de contrast)',
                      REVISOR.read_text(encoding='utf-8'))
        guidance = matrices['controlDetailGuidance']
        self.assertIn('ordres o paràmetres', guidance['extreu'])
        self.assertIn('conseqüències', guidance['extreu'])
        self.assertIn('especificacions d’interfície', guidance['extreu'])

    def test_m06_matrix_coverage_is_mdr_only(self):
        contract = reviewer_contract()
        expected_mdr = m06.SCREEN['MDR']
        self.assertEqual(contract['matrices']['cribratge_mdr'], expected_mdr)
        self.assertFalse(contract['matrices']['obsoleteRegimePresent'])

    def test_m06_matrix_groups_22_rules_and_preserves_engine_keys(self):
        matrices = reviewer_contract()['matrices']
        groups = matrices['groups']
        self.assertEqual([group['regla'] for group in groups], [str(i) for i in range(1, 23)])
        self.assertEqual(len(groups), 22)
        self.assertEqual(sum(len(group['criteris']) for group in groups), 24)
        self.assertEqual(groups[10]['criteris'], ['11a', '11b', '11c'])
        flattened = [rule for group in groups for rule in group['criteris']]
        self.assertEqual(set(flattened), set(m06.SCREEN['MDR']))
        self.assertFalse(matrices['applicantDeclarationPresent'])
        self.assertEqual(set(matrices['loadedMotorRows']), set(m06.SCREEN['MDR']))
        self.assertEqual(matrices['preservedOverrides'],len(m06.SCREEN['MDR']))
        self.assertEqual(matrices['preservedException'],'aplicable')

    def test_reviewer_generates_rules_preserves_exceptions_and_exports_motor_contract(self):
        matrices = reviewer_contract()['matrices']
        matrix = matrices['engineScreen']['MDR']
        self.assertEqual(set(matrix), set(m06.SCREEN['MDR']))
        self.assertEqual(matrix['1']['valor'],'no_aplicable')
        self.assertEqual(matrix['1']['estat'],'derivat')
        self.assertEqual(matrix['1']['origen'],'abast_software')
        self.assertEqual(matrix['1']['derivacio'],'M06-G12')
        self.assertEqual(matrix['11a']['valor'],'no_aplicable')
        self.assertEqual(matrix['11a']['estat'],'derivat')
        self.assertEqual(matrix['11c']['valor'],'aplicable')
        self.assertEqual(matrix['13']['valor'],'aplicable')
        self.assertEqual(matrix['15']['valor'],'no_aplicable')
        self.assertEqual(matrix['22']['valor'],'no_aplicable')
        self.assertEqual(matrices['pendingScreen']['11a']['estat'],'desconegut')
        exception = matrices['overrideScreen']['MDR']['9']
        self.assertEqual(exception['valor'],'aplicable')
        self.assertEqual(exception['estat'],'verificat')
        self.assertNotIn('manual_override',exception)
        data = fixture(next(case for case in DESIGN if case['id'] == 'M06-C04'))
        data['data_avaluacio'] = '2026-10-08'
        exported = matrices['engineEntry']
        self.assertNotIn('cribratge_mdr', exported['fets'])
        self.assertEqual(set(exported['cribratge']['MDR']), set(m06.SCREEN['MDR']))
        m06.validate(exported)
        self.assertEqual(m06.evaluate(exported)['classe_proposada'],'III')
        data['cribratge']={'MDR':matrices['overrideScreen']['MDR']}
        data['evidencies'].append({'id':'E1','referencia':'Document de prova','localitzador':'apartat 1'})
        self.assertEqual(m06.evaluate(data)['estat'],'revisio_experta')
        self.assertIn('M06-D08',{row['regla'] for row in m06.evaluate(data)['traca']})

    def test_reviewer_preserves_duplicate_question_declarations(self):
        html = REVISOR.read_text(encoding='utf-8')
        self.assertIn('declaracions_peticionari', html)
        self.assertIn('No hi ha cap declaració del peticionari: el cribratge es deriva', html)
        self.assertIn('buildM06Cribratge', html)
        self.assertIn('id="exportM06"', html)


if __name__ == '__main__':
    unittest.main()
