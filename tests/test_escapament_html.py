"""El revisor i el pipeline carreguen JSON aportats per tercers: cap valor pot arribar sense escapar a innerHTML."""
import json
import subprocess
import unittest
from pathlib import Path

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
global.window={};
global.document={getElementById:id=>elements[id]||(elements[id]=element()),querySelector:()=>element(),
  querySelectorAll:()=>[],createElement:()=>element()};
const script=file=>fs.readFileSync(file,'utf8').match(/<script>\r?\n([\s\S]*?)\r?\n<\/script>/)[1];
const markup=()=>created.map(e=>String(e.innerHTML)).join('\n');

// Revisor: identitat, evidències, claus de fets, etiquetes, declaracions i valors estructurats maliciosos.
for(const file of ['cataleg-fets.js','m06-cribratge.js','criteris-rols.js','actors-rols.js','guia-extraccio.js'])
  vm.runInThisContext(fs.readFileSync('revisor/'+file,'utf8'));
vm.runInThisContext(script('revisor/index.html'));
created.length=0;
window.CEDIAL_REVISOR_CONTRACT.load({
  unitat:{id:evil,solucio:evil,versio:evil,funcio:evil,finalitat:evil,context_us:evil},
  evidencies:[{id:evil,referencia:evil,localitzador:evil}],
  fets:{[evil]:{valor:{text:'</textarea>'+evil},estat:'declarat',pregunta:evil,pregunta_id:evil,declaracio:[evil]}}
});
const revisor=markup();

// Pipeline: un resultat amb mòdul, estat, expedient i mòdul següent maliciosos.
created.length=0;
global.FileReader=class{readAsText(file){this.result=file.text;this.onload()}};
vm.runInThisContext(script('pipeline/index.html'));
elements.file.onchange({target:{files:[{name:'resultat.json',text:JSON.stringify({modul:evil,estat:evil,expedient:evil,seguent_modul:[evil]})}]}});
const pipeline=markup();
process.stdout.write(JSON.stringify({revisor,pipeline}));
'''


class EscapamentHtmlTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        result = subprocess.run(['node', '-e', NODE, EVIL], cwd=ROOT, capture_output=True, text=True, encoding='utf-8', check=True)
        cls.markup = json.loads(result.stdout)

    def test_revisor_escapa_els_valors_carregats(self):
        html = self.markup['revisor']
        self.assertIn('&lt;img src=x onerror=alert(1)&gt;', html)
        self.assertNotIn('<img', html)

    def test_pipeline_escapa_els_valors_carregats(self):
        html = self.markup['pipeline']
        self.assertIn('&lt;img src=x onerror=alert(1)&gt;', html)
        self.assertNotIn('<img', html)


if __name__ == '__main__':
    unittest.main()
