"""El revisor i el pipeline carreguen JSON aportats per tercers: cap valor pot arribar sense escapar a innerHTML."""

import json
import subprocess
import unittest
from pathlib import Path

from motor_cedial.m05 import digest

ROOT = Path(__file__).resolve().parents[1]
EVIL = '"><img src=x onerror=alert(1)>'

NODE = r'''
const fs=require('fs'),vm=require('vm');
const evil=process.argv[1];
const created=[];
const element=()=>{const e={value:'',textContent:'',innerHTML:'',className:'',style:{},dataset:{},
  querySelector:()=>element(),querySelectorAll:()=>[],append:()=>{},remove:()=>{},insertBefore:()=>{},
  addEventListener:()=>{},classList:{add:()=>{},remove:()=>{},toggle:()=>{}}};created.push(e);return e};
const elements={};
const input=JSON.parse(fs.readFileSync(0,'utf8'));
global.window={};
global.document={getElementById:id=>elements[id]||(elements[id]=element()),querySelector:()=>element(),
  querySelectorAll:()=>[],createElement:()=>element()};
const script=file=>fs.readFileSync(file,'utf8').match(/<script>\r?\n([\s\S]*?)\r?\n<\/script>/)[1];
const markup=()=>created.map(e=>String(e.innerHTML)).join('\n');

// Revisor: identitat, evidències, claus de fets, etiquetes, declaracions i valors estructurats maliciosos.
for(const file of ['cataleg-fets.js','m06-cribratge.js','criteris-rols.js','actors-rols.js','guia-extraccio.js','antecedents.js','objectes-m06.js'])
  vm.runInThisContext(fs.readFileSync('revisor/'+file,'utf8'));
vm.runInThisContext(script('revisor/index.html'));
created.length=0;
window.CEDIAL_REVISOR_CONTRACT.load({
  unitat:{id:evil,solucio:evil,versio:evil,funcio:evil,finalitat:evil,context_us:evil},
  evidencies:[{id:evil,referencia:evil,localitzador:evil}],
  fets:{[evil]:{valor:{text:'</textarea>'+evil},estat:'declarat',pregunta:evil,pregunta_id:evil,declaracio:[evil]}}
});
let revisor=markup();
// Revisor: els dos objectes opcionals de M06, amb cada camp, la llista de regles i claus sobreres malicioses;
// després, com a valor sense estructura d’una sessió antiga.
const unit={id:evil,solucio:evil,versio:evil,funcio:'</textarea>'+evil,finalitat:evil,context_us:evil,[evil]:evil};
const object={unitat:unit,regim:evil,classe:evil,autor:evil,data:evil,regles:['</textarea>'+evil],[evil]:evil,
  revisio:{valor:evil,estat:evil,evidencies:[evil],revisor:evil,data_revisio:evil,justificacio:'</textarea>'+evil,[evil]:evil}};
for(const value of [object,evil]){
  created.length=0;
  window.CEDIAL_REVISOR_CONTRACT.load({schema_version:'M06-2.0',unitat:unit,evidencies:[],fets:{},dispositiu_controlat:value,
    classe_previa:value});
  revisor+='\n'+markup();
}
// Revisor: una entrada M05 i un resultat maliciosos, muntats com a antecedent de M06 amb un expedient maliciós,
// i un resultat que es rebutja amb un missatge que en cita el mòdul.
global.FileReader=class{readAsText(file){this.result=file.text;this.onload()}};
const pick=(id,text)=>{document.getElementById(id).files=[{name:evil,text}]};
const attached=[];
(async()=>{
  for(const result of [input.resultat,input.rebutjat]){
    created.length=0;
    pick('m05Entry',input.entrada);pick('m05Result',result);document.getElementById('m06Expedient').value=evil;
    await document.getElementById('attachM05').onclick();
    attached.push(document.getElementById('antecedentStatus').textContent);
    revisor+='\n'+markup();
  }

// Pipeline: un resultat amb mòdul, estat, expedient i mòdul següent maliciosos.
created.length=0;
global.FileReader=class{readAsText(file){this.result=file.text;this.onload()}};
vm.runInThisContext(script('pipeline/index.html'));
elements.file.onchange({target:{files:[{name:'resultat.json',text:JSON.stringify({modul:evil,estat:evil,expedient:evil,seguent_modul:[evil]})}]}});
const pipeline=markup();
process.stdout.write(JSON.stringify({revisor,pipeline,attached}));
})();
'''


class EscapamentHtmlTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Una entrada amb la forma de M05 i un «resultat» que en declara l’empremta: el revisor els dona per aparellats.
        entrada = {
            'schema_version': '2.0',
            'data_avaluacio': '2026-12-05',
            'unitat': {clau: EVIL for clau in ['id', 'solucio', 'versio', 'funcio', 'finalitat', 'context_us']},
            'evidencies': [{'id': EVIL, 'referencia': EVIL, 'localitzador': EVIL}],
            'fets': {},
            EVIL: EVIL,
        }
        resultat = {'modul': 'M05', 'estat': EVIL, 'reproduccio': {'entrada_sha256': digest(entrada)}}
        payload = {
            'entrada': json.dumps(entrada),
            'resultat': json.dumps(resultat),
            'rebutjat': json.dumps({**resultat, 'modul': EVIL}),
        }
        result = subprocess.run(
            ['node', '-e', NODE, EVIL],
            cwd=ROOT,
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            encoding='utf-8',
            check=True,
        )
        cls.markup = json.loads(result.stdout)

    def test_revisor_escapa_els_valors_carregats(self):
        html = self.markup['revisor']
        self.assertIn('&lt;img src=x onerror=alert(1)&gt;', html)
        self.assertNotIn('<img', html)

    def test_revisor_escapa_els_objectes_opcionals_de_m06(self):
        html = self.markup['revisor']
        escapat = '&quot;&gt;&lt;img src=x onerror=alert(1)&gt;'
        # Els camps de text, els desplegables amb un valor fora de la llista, la llista de regles i els avisos.
        self.assertIn('data-key="id" value="' + escapat + '"', html)
        self.assertIn('<option value="' + escapat + '" selected>' + escapat + ' (no admès pel motor)</option>', html)
        self.assertIn(
            '<textarea data-key="regles" placeholder="Per exemple: Annex VIII, regla 11">&lt;/textarea&gt;' + escapat,
            html,
        )
        self.assertIn('camps que el motor no admet: <code>' + escapat + '</code>', html)
        self.assertIn('fins que omplis o buidis els camps: <code>' + escapat + '</code>', html)

    def test_revisor_munta_antecedents_maliciosos_sense_injectar_html(self):
        muntat, rebutjat = self.markup['attached']
        # Els missatges citen valors del fitxer (expedient, estat, mòdul): només poden arribar com a text.
        self.assertTrue(muntat.startswith('Entrada M06 preparada per a l’expedient ' + EVIL), muntat)
        self.assertIn('«' + EVIL + '»', muntat)
        self.assertIn('és del mòdul ' + EVIL, rebutjat)

    def test_pipeline_escapa_els_valors_carregats(self):
        html = self.markup['pipeline']
        self.assertIn('&lt;img src=x onerror=alert(1)&gt;', html)
        self.assertNotIn('<img', html)


if __name__ == '__main__':
    unittest.main()
