import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def guide():
    js = (ROOT / 'revisor/guia-extraccio.js').read_text(encoding='utf-8')
    return json.loads(js.split('window.CEDIAL_REVIEW_GUIDE = ', 1)[1].rstrip(';\n'))


class ReviewerGuideTests(unittest.TestCase):
    def test_generated_bundle_matches_versioned_design(self):
        result = subprocess.run(
            [sys.executable, 'revisor/genera-guia.py'],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding='utf-8',
            check=True,
        )
        self.assertEqual(json.loads(result.stdout), guide())

    def test_every_question_has_extraction_value_destination_and_trace(self):
        expected = {
            q['id']
            for p in (ROOT / 'disseny').glob('M*/formulari.json')
            for q in json.loads(p.read_text(encoding='utf-8')).get('preguntes', [])
        }
        actual = guide()['preguntes']
        self.assertEqual(set(actual), expected)
        for id, g in actual.items():
            with self.subTest(id=id):
                for key in ['pregunta_peticionari', 'pregunta_revisor', 'extreu', 'valor', 'destinacio', 'traça']:
                    self.assertGreater(len(g[key]), 15)
                self.assertNotEqual(g['extreu'], g['pregunta_peticionari'])

    def test_narrative_question_is_not_boolean_predicate(self):
        g = guide()['preguntes']['Q03']
        self.assertEqual(g['camp'], 'finalitat_medica_propia')
        self.assertNotEqual(g['pregunta_peticionari'], g['pregunta_revisor'])
        self.assertIn('administrativa', g['extreu'])
        self.assertIn('insuficient', g['extreu'])
        self.assertIn('M06', g['destinacio'])
        self.assertIn('M05-R12', g['traça'])

    def test_documentary_fields_do_not_pretend_to_be_motor_facts(self):
        questions = guide()['preguntes']
        self.assertIn('fora de fets', questions['M08-Q12']['extreu'])
        self.assertIn('objecte propi', questions['M06-Q37']['extreu'])
        self.assertIn('no acredita', questions['Q20']['extreu'])
        self.assertIn('No hi ha paquet', questions['M14-Q01']['destinacio'])
        self.assertIn('no és una dada classificatòria executable', questions['M06-Q39']['extreu'])

    def test_runtime_resolves_context_and_unknown_facts_safely(self):
        code = r'''
const fs=require('fs'),vm=require('vm');
const el=()=>({value:'',textContent:'',innerHTML:'',style:{},querySelector:()=>el(),querySelectorAll:()=>[],append:()=>{},remove:()=>{},addEventListener:()=>{}});
global.window={};global.document={getElementById:()=>el(),querySelector:()=>el(),querySelectorAll:()=>[],createElement:()=>el()};
for(const f of ['cataleg-fets.js','m06-cribratge.js','criteris-rols.js','actors-rols.js','guia-extraccio.js'])vm.runInThisContext(fs.readFileSync('revisor/'+f,'utf8'));
vm.runInThisContext(fs.readFileSync('revisor/index.html','utf8').match(/<script>\r?\n([\s\S]*?)\r?\n<\/script>/)[1]);
const c=window.CEDIAL_REVISOR_CONTRACT;
process.stdout.write(JSON.stringify({
 q03:c.guidanceControl('finalitat_medica_propia',{pregunta_id:'Q03'}),
 scoped:c.guidanceFor('mateixa_unitat',{pregunta_id:'M11-Q01'}).map(g=>g.modul),
 combined:c.guidanceFor('accio_mes_enlla',{declaracions_peticionari:{Q08:'text',Q09:'text'}}).length,
 unknown:c.guidanceControl('un_fet_inventat',{}),
 derived:c.guidanceFor('control_dispositiu',{})[0].extreu
}));
'''
        r = subprocess.run(['node', '-e', code], cwd=ROOT, capture_output=True, text=True, encoding='utf-8', check=True)
        data = json.loads(r.stdout)
        self.assertEqual(data['scoped'], ['M11'])
        self.assertEqual(data['combined'], 2)
        self.assertIn('Què has de determinar', data['q03'])
        self.assertIn('Com triar el valor', data['q03'])
        self.assertIn('sense criteri', data['unknown'])
        self.assertIn('Q12', data['derived'])

    def test_m05_relation_options_match_engine_not_m06(self):
        text = (ROOT / 'revisor/index.html').read_text(encoding='utf-8')
        self.assertIn("enumFacts.relacio_dispositiu=['component','accessori']", text)


if __name__ == '__main__':
    unittest.main()
