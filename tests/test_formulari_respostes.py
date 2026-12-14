"""El formulari només exporta el que el peticionari ha respost, i una importació substitueix l’expedient.

Executa les funcions reals de `formulari/index.html` (lectura de respostes, exportació, importació) sobre un
DOM mínim: una pregunta sense resposta no pot aparèixer a l’expedient com si s’hagués contestat.
"""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

NODE = r'''
const fs=require('fs');
const page=fs.readFileSync('formulari/index.html','utf8');
const source=page.match(/\n(\s*function selectValue\(name\)[\s\S]*?)\n\s*function updateSummary\(\)/)[1];

// DOM mínim: camps amb nom, preguntes (articles) i els pocs elements amb id que fan servir aquestes funcions.
const fields=[],articles=[];
const add=(name,type,value='')=>{const field={name,type,value,checked:false};fields.push(field);return field};
const classes=()=>{const set=new Set();return {toggle:(c,on)=>{on?set.add(c):set.delete(c)},contains:c=>set.has(c)}};
const question=(id,type,options=[],group='base')=>{
  articles.push({dataset:{id},classList:classes(),group});
  if(type==='text')add(id,'textarea');else options.forEach(option=>add(id,type,option));
  add('e-'+id,'textarea');
};
question('Q01','radio',['si','no','desconegut']);
question('Q05','checkbox',['a','b','c']);
question('Q09','text');
question('Q-M07-via_solicitada','radio',['ordinaria','in_house','recerca']);
question('Q-M07-H03','text',[],'in-house');
question('M06-Q02','radio',['independent','accessori','nomes_control']);
question('M06-Q03','text');
question('M06-Q39','text');
articles.push({dataset:{id:'M06-Q12',informative:'true'},classList:classes(),group:'base'});  // sense camps: es genera a la revisió
['expedient','unitat_id'].forEach(name=>add(name,'text'));
const byId={'cedial-form':{reset(){fields.forEach(f=>{f.checked=false;if(f.type!=='radio'&&f.type!=='checkbox')f.value=''})}},
  notes:{value:''},reviewer:{value:''},'review-date':{value:''}};
const nameOf=selector=>(/^\[name="(.+)"\]$/.exec(selector)||[])[1];
const document={
  querySelectorAll:selector=>{const name=nameOf(selector);if(name!==undefined)return fields.filter(f=>f.name===name);
    if(selector==='.question')return articles;if(selector==='.in-house')return articles.filter(a=>a.group==='in-house');return []},
  querySelector:selector=>{const id=(/^\.question\[data-id="(.+)"\]$/.exec(selector)||[])[1];return articles.find(a=>a.dataset.id===id)||null}
};
const $=selector=>selector[0]==='#'?byId[selector.slice(1)]:fields.find(f=>f.name===nameOf(selector))||null;
const api=new Function('document','$','basic','updateSummary','defaultDate',
  source+';return {selectValue,data,applyData,updateVisibility};')(document,$,[['expedient'],['unitat_id']],()=>{},()=>{});
const check=(name,value)=>{fields.find(f=>f.name===name&&f.value===value).checked=true};
const text=(name,value)=>{fields.find(f=>f.name===name).value=value};
const answers=draft=>api.data(draft).respostes;
const out={};

api.updateVisibility();
out.blank=answers();
out.blankValues={radio:api.selectValue('Q01'),checkbox:api.selectValue('Q05'),text:api.selectValue('Q09')};

check('Q01','no');check('Q05','b');text('Q09','Text lliure');
out.answered=answers();

// Preguntes condicionals: ocultes, no s’exporten però es conserven a l’esborrany.
check('Q-M07-via_solicitada','in_house');text('Q-M07-H03','Transferència a un altre centre');
check('M06-Q02','nomes_control');text('M06-Q39','Ajusta el cabal');
api.updateVisibility();
out.visible=answers();
fields.filter(f=>f.name==='Q-M07-via_solicitada'||f.name==='M06-Q02').forEach(f=>{f.checked=false});
check('Q-M07-via_solicitada','recerca');check('M06-Q02','accessori');
api.updateVisibility();
out.hiddenExport=answers();
out.hiddenDraft=answers(true);

// Importació: substitueix, i informa del que no ha pogut aplicar.
text('expedient','EXP-ANTERIOR');
out.unmatched=api.applyData({format:'cedial-formulari-preparacio-1.0',identitat:{expedient:'EXP-NOU'},respostes:{
  Q05:{declaracio:['a','c'],evidencies_declarades:'Manual'},Q09:{declaracio:'Nou text'},
  Q01:{declaracio:'Text lliure en una pregunta tancada'},Q77:{declaracio:'si'},
  'M06-Q12':{declaracio:{'1':{valor:'aplicable'}}},Q05b:null}});
out.imported={Q01:api.selectValue('Q01'),Q05:api.selectValue('Q05'),Q09:api.selectValue('Q09'),
  expedient:$('[name="expedient"]').value,evidence:$('[name="e-Q05"]').value,route:api.selectValue('Q-M07-via_solicitada')};

// Un fitxer que no és del formulari es rebutja sense tocar el que hi havia.
check('Q01','si');
out.rejected=[{format:'una-altra-cosa'},null,{format:'cedial-formulari-preparacio-1.0',respostes:[]},
  {format:'cedial-formulari-preparacio-1.0',identitat:'text'}].map(value=>{try{api.applyData(value);return 'acceptat'}catch(error){return 'rebutjat'}});
out.afterRejected=api.selectValue('Q01');
process.stdout.write(JSON.stringify(out));
'''


class FormulariRespostesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        result = subprocess.run(
            ['node', '-e', NODE], cwd=ROOT, capture_output=True, text=True, encoding='utf-8', check=True
        )
        cls.out = json.loads(result.stdout)

    def test_unanswered_questions_are_not_exported(self):
        # Només els dos marcadors intencionats del detall de control; cap pregunta tancada rep un valor per defecte.
        self.assertEqual(sorted(self.out['blank']), ['M06-Q03', 'M06-Q39'])
        self.assertEqual(self.out['blankValues'], {'radio': '', 'checkbox': [], 'text': ''})

    def test_answers_are_exported_as_given(self):
        answered = self.out['answered']
        self.assertEqual(answered['Q01']['declaracio'], 'no')
        self.assertEqual(answered['Q05']['declaracio'], ['b'])
        self.assertEqual(answered['Q09']['declaracio'], 'Text lliure')

    def test_hidden_conditional_answers_stay_in_the_draft_only(self):
        self.assertEqual(self.out['visible']['Q-M07-H03']['declaracio'], 'Transferència a un altre centre')
        self.assertEqual(self.out['visible']['M06-Q39']['declaracio'], 'Ajusta el cabal')
        for question in ['Q-M07-H03', 'M06-Q03', 'M06-Q39']:
            self.assertNotIn(question, self.out['hiddenExport'])
        self.assertEqual(self.out['hiddenDraft']['Q-M07-H03']['declaracio'], 'Transferència a un altre centre')
        self.assertEqual(self.out['hiddenDraft']['M06-Q39']['declaracio'], 'Ajusta el cabal')

    def test_import_replaces_the_form_and_reports_what_it_could_not_apply(self):
        self.assertEqual(self.out['unmatched'], ['Q01', 'Q77', 'M06-Q12', 'Q05b'])
        self.assertEqual(
            self.out['imported'],
            {
                'Q01': '',
                'Q05': ['a', 'c'],
                'Q09': 'Nou text',
                'expedient': 'EXP-NOU',
                'evidence': 'Manual',
                'route': '',
            },
        )

    def test_foreign_files_are_rejected_without_touching_the_form(self):
        self.assertEqual(self.out['rejected'], ['rebutjat'] * 4)
        self.assertEqual(self.out['afterRejected'], 'si')


if __name__ == '__main__':
    unittest.main()
