"""Traspàs real del JSON revisat al constructor JS i al validador/motor M04."""

import json
import subprocess
import unittest
from pathlib import Path
from motor_cedial import m04, m05

ROOT = Path(__file__).resolve().parents[1]


def run_reviewer():
    script = r'''
const fs=require('fs'),vm=require('vm');
const element=()=>({value:'',textContent:'',innerHTML:'',style:{},querySelector:()=>element(),querySelectorAll:()=>[],append:()=>{},remove:()=>{},addEventListener:()=>{}});
const elements={}; global.window={};global.document={getElementById:id=>elements[id]||(elements[id]=element()),querySelectorAll:()=>[],createElement:()=>element()};
for(const file of ['cataleg-fets.js','m06-cribratge.js','criteris-rols.js','actors-rols.js','guia-extraccio.js'])vm.runInThisContext(fs.readFileSync('revisor/'+file,'utf8'));
vm.runInThisContext(fs.readFileSync('revisor/index.html','utf8').match(/<script>\r?\n([\s\S]*?)\r?\n<\/script>/)[1]);
const c=window.CEDIAL_REVISOR_CONTRACT,a=window.CEDIAL_ACTORS;
const input=JSON.parse(fs.readFileSync('exemples/M04/formulari-revisat-actors.json','utf8'));
c.load(input);
document.querySelectorAll=s=>s==='.evidence'?input.evidencies.map(e=>({remove:()=>{},querySelector:s=>({value:e[{'.eid':'id','.eref':'referencia','.eloc':'localitzador'}[s]]})})):[];
const revised=c.build(),entry=c.buildM04(),m05entry=c.buildM05();
const errors=a.validate(revised.fets.Q02.valor,revised.evidencies,entry.data_avaluacio);
const bad=JSON.parse(JSON.stringify(revised.fets.Q02.valor));bad.rols[0].regim='MDR';
const badErrors=a.validate(bad,revised.evidencies,entry.data_avaluacio);
const missingErrors=a.validate(revised.fets.Q02.valor,[],entry.data_avaluacio);
// Llegir els controls ha de conservar true/false discreció de rols i metadades importades.
function row(values){return {querySelector:s=>({value:values[s.match(/data-key="([^"]+)"/)[1]]||''})}}
const actor=row({id:'A1',nom:'Actor',entitat_juridica:'Entitat',pais:'ES',activitats:'Ús\nSupervisió',estat:'verificat',evidencies:'E-ROLS',justificacio:'Revisat',revisor:'Anterior',data_revisio:'2026-10-04'});
const role=row({actor_id:'A1',regim:'AI_ACT',rol:'desplegador',activitat_sustentadora:'Ús professional',estat:'verificat',evidencies:'E-ROLS',justificacio:'Revisat',revisor:'Anterior',data_revisio:'2026-10-04'});
const read=a.read({querySelectorAll:s=>s==='.actor-row'?[actor]:[role]},'','');
c.load({schema_version:'M04-1.0',...entry});const reloaded=c.buildM04();
process.stdout.write(JSON.stringify({entry,m05entry,errors,badErrors,missingErrors,read,reloaded,criteria:window.CEDIAL_ROLE_CRITERIA,
  original:revised.respostes.Q02.declaracio,carried:revised.fets.Q02.declaracions_peticionari.Q02,
  markup:a.control(revised.fets.Q02.valor)}));
'''
    result = subprocess.run(
        ['node', '-e', script], cwd=ROOT, capture_output=True, text=True, encoding='utf-8', check=True
    )
    return json.loads(result.stdout)


class RevisorActorsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = run_reviewer()

    def test_q02_exports_executable_m04_with_multiple_regimes(self):
        data = self.result['entry']
        result = m04.evaluate(data)
        self.assertEqual(result['estat'], 'resolt')
        self.assertEqual(len(result['rols_revisats']), 4)
        self.assertEqual(len(result['traspassos']['M07']['rols_producte']), 2)
        self.assertEqual(self.result['errors'], [])
        self.assertEqual(self.result['original'], self.result['carried'])

    def test_browser_criteria_match_canonical_json(self):
        self.assertEqual(
            self.result['criteria'],
            json.loads((ROOT / 'disseny/M04-actors-rols/criteris-rols.json').read_text(encoding='utf-8')),
        )

    def test_m04_input_is_recognized_by_pipeline(self):
        script = r'''
const fs=require('fs'),vm=require('vm');
const elements={};const element=()=>({value:'',innerHTML:'',textContent:'',className:''});
global.window={};global.document={getElementById:id=>elements[id]||(elements[id]=element())};
const code=fs.readFileSync('pipeline/index.html','utf8').match(/<script>\r?\n([\s\S]*?)\r?\n<\/script>/)[1];
vm.runInThisContext(code);const pipelineTest=window.CEDIAL_PIPELINE;
const data=JSON.parse(process.argv[1]);pipelineTest.render(data);
process.stdout.write(JSON.stringify({module:pipelineTest.moduleOf(data),command:elements.command.innerHTML}));
'''
        result = subprocess.run(
            ['node', '-e', script, json.dumps(self.result['entry'])],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding='utf-8',
            check=True,
        )
        data = json.loads(result.stdout)
        self.assertEqual(data['module'], 'M04-INPUT')
        self.assertIn('--modul M04', data['command'])

    def test_invalid_regime_and_missing_evidence_are_rejected(self):
        self.assertTrue(self.result['badErrors'])
        self.assertTrue(self.result['missingErrors'])

    def test_m05_does_not_receive_q02_or_invalid_context(self):
        data = self.result['m05entry']
        self.assertNotIn('Q02', data['fets'])
        m05.validate(data)

    def test_imported_metadata_and_structured_controls_survive(self):
        read = self.result['read']
        self.assertEqual(read['actors'][0]['activitats'], ['Ús', 'Supervisió'])
        self.assertEqual(read['rols'][0]['revisio']['revisor'], 'Anterior')
        m04.validate({**self.result['entry'], **read})
        self.assertEqual(self.result['entry'], self.result['reloaded'])
        self.assertIn('data-key="rol"', self.result['markup'])
        self.assertNotIn('class="fval structured-text"', self.result['markup'])


if __name__ == '__main__':
    unittest.main()
