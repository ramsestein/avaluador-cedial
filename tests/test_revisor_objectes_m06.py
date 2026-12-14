"""Els dos objectes opcionals de l’entrada M06 (`dispositiu_controlat`, M06-Q03, i `classe_previa`, M06-Q37)
s’omplen amb camps, sense escriure JSON, i el motor accepta el que el revisor n’exporta.

El revisor es carrega a node amb els scripts de la pàgina i en el mateix ordre, sobre un DOM fals. Les files
d’aquests dos fets sí que hi són: cada camp es llegeix de l’HTML que hi escriu `revisor/objectes-m06.js` i s’hi
escriu com ho faria la persona revisora, de manera que es prova el camí real (dibuixar, llegir, desar, exportar).
La resta de fets s’editen sobre l’estat (`snapshot`), com a `tests/test_revisor_antecedents.py`.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from motor_cedial import m06

ROOT = Path(__file__).resolve().parents[1]
EXEMPLE = 'exemples/M06/classe-previa-discrepant.json'

REVISOR = r'''
const fs=require('fs'),vm=require('vm');
const page=fs.readFileSync('revisor/index.html','utf8');
const unescape=text=>text.replace(/&(amp|lt|gt|quot|#39);/g,(_,name)=>({amp:'&',lt:'<',gt:'>',quot:'"','#39':"'"}[name]));
let evidences=[];const downloads=[];let blob='';
// Un camp `data-key` tal com la pàgina l’ha escrit a l’HTML de la fila: input, select o textarea.
function written(html,key){
  const at=html.indexOf('data-key="'+key+'"');
  if(at<0)return null;
  const open=html.lastIndexOf('<',at),tag=html.slice(open+1).match(/^\w+/)[0],head=html.slice(open,html.indexOf('>',at)+1);
  if(tag==='input')return {value:unescape((head.match(/ value="([^"]*)"/)||[])[1]||''),checked:false,type:(head.match(/ type="([^"]*)"/)||[])[1]||'text'};
  const body=html.slice(open+head.length,html.indexOf('</'+tag+'>',at));
  if(tag==='textarea')return {value:unescape(body)};
  const options=[...body.matchAll(/<option value="([^"]*)"( selected)?>/g)],chosen=options.find(option=>option[2])||options[0];
  return {value:chosen?unescape(chosen[1]):'',options:options.map(option=>unescape(option[1]))};
}
function element(){
  let html='';const found={};
  const e={value:'',textContent:'',className:'',style:{},dataset:{},files:[],querySelectorAll:()=>[],addEventListener:()=>{},
    append:child=>{if(child.className==='grid evidence')evidences.push(child);else if(e.rows&&child.className==='fact')e.rows.push(child)},
    remove:()=>{evidences=evidences.filter(row=>row!==e)},click:()=>{if(e.download)downloads.push({name:e.download,text:blob})},
    querySelector:selector=>{
      if(selector in found)return found[selector];
      const evidence={'.eid':'eid','.eref':'eref','.eloc':'eloc'}[selector],key=(selector.match(/^\[data-key="([^"]+)"\]$/)||[])[1];
      if(evidence)return found[selector]={value:unescape((html.match(new RegExp('class="'+evidence+'" value="([^"]*)"'))||[])[1]||'')};
      if(key)return found[selector]=written(html,key);
      if(selector==='.object-editor')return found[selector]=html.includes('class="object-editor"')?element():null;
      return found[selector]=element();
    }};
  Object.defineProperty(e,'innerHTML',{get:()=>html,set:value=>{html=String(value);for(const name of Object.keys(found))delete found[name];if(e.rows)e.rows.length=0}});
  return e;
}
const elements={};
const $=id=>elements[id]||(elements[id]=element());
$('facts').rows=[];
global.window={};
global.FileReader=class{readAsText(file){this.result=file.text;this.onload()}};
global.Blob=class{constructor(parts){this.text=parts.join('')}};
global.URL={createObjectURL:value=>{blob=value.text;return 'blob:'},revokeObjectURL:()=>{}};
global.setTimeout=()=>0;
// Només les files dels dos objectes es llegeixen dels seus controls; la resta de fets, de l’estat.
const OBJECTS=['dispositiu_controlat','classe_previa'];
global.document={getElementById:$,createElement:()=>element(),
  querySelectorAll:selector=>selector==='.evidence'?evidences:selector==='.fact'?$('facts').rows.filter(row=>OBJECTS.includes(row.dataset.fact)):[]};
// Els mateixos scripts que la pàgina i en el mateix ordre: abans i després del script principal.
const inline=page.match(/<script>\r?\n([\s\S]*?)\r?\n<\/script>/);
const sources=text=>[...text.matchAll(/<script src="([^"]+)"><\/script>/g)].map(match=>match[1]);
const loaded=[...sources(page.slice(0,inline.index)),'(pàgina)',...sources(page.slice(inline.index))];
for(const file of sources(page.slice(0,inline.index)))vm.runInThisContext(fs.readFileSync('revisor/'+file,'utf8'));
vm.runInThisContext(inline[1]);
for(const file of sources(page.slice(inline.index)))vm.runInThisContext(fs.readFileSync('revisor/'+file,'utf8'));

const c=window.CEDIAL_REVISOR_CONTRACT,objects=window.CEDIAL_M06_OBJECTS;
const input=JSON.parse(fs.readFileSync(0,'utf8'));
const read=file=>JSON.parse(fs.readFileSync(file,'utf8'));
const copy=value=>JSON.parse(JSON.stringify(value));
const header=(reviewer,date)=>{elements.reviewer.value=reviewer;elements.reviewDate.value=date};
function evidence(e){elements.addEvidence.onclick();const row=evidences[evidences.length-1];
  row.querySelector('.eid').value=e.id;row.querySelector('.eref').value=e.referencia;row.querySelector('.eloc').value=e.localitzador}
const verify=(key,value,extra={})=>{const facts=c.snapshot();
  facts[key]={...facts[key],valor:value,estat:'verificat',evidencies:['E01'],justificacio:'Contrastat amb la documentació.',...extra}};
async function attach(entry,result,expedient){
  $('m05Entry').files=[{name:'entrada-m05.json',text:entry}];$('m05Result').files=[{name:'resultat.json',text:result}];
  if(expedient!==undefined)$('m06Expedient').value=expedient;
  await $('attachM05').onclick();
  return $('antecedentStatus').textContent;
}
function press(id){const before=downloads.length;elements[id].onclick();
  return downloads.length>before?downloads[downloads.length-1]:{message:elements.out.textContent}}
const E01={id:'E01',referencia:'Memòria funcional sintètica',localitzador:'§3'};
// Software amb finalitat mèdica pròpia que, a més, controla un dispositiu.
const M05={unitat_delimitada:true,finalitat_coherent:true,es_software:true,cas_especial:false,finalitat_medica_propia:true,
  accessori:false,control_dispositiu:true,regim_combinacio_clar:true,accio_mes_enlla:true,benefici_individual:true,finalitat_mdr:true};
const M06={relacio:'control_i_finalitat_propia',decisio_diagnostic_terapia:true,impacte_mort_irreversible:false,impacte_greu_cirurgia:false,
  monitoratge_fisiologic:false,monitoratge_vital_perill_immediat:false,contracepcio:false,bucle_tancat:false};
const reviewM06=()=>{verify('unitat',copy(c.build().unitat),{identitat_m05:true});Object.entries(M06).forEach(([key,value])=>verify(key,value))};
function fromForm(){c.load(read('exemples/formulari-peticionari-complet-sintetic.json'));header('REVISOR-PROVA','2026-12-04');
  evidence(E01);Object.entries(M05).forEach(([key,value])=>verify(key,value))}

// --- La fila d’un objecte, com la veu i l’omple la persona revisora ----------------------------------------
const UNIT=['id','solucio','versio','funcio','finalitat','context_us'];
const FIELDS={dispositiu_controlat:[...UNIT,'regim','classe','acreditat'],classe_previa:[...UNIT,'regim','classe','acreditat','autor','data','regles']};
const rowOf=key=>{const row=$('facts').rows.find(item=>item.dataset.fact===key);if(!row)throw Error('fila absent: '+key);return row};
const at=(key,name)=>{const field=rowOf(key).querySelector('[data-key="'+name+'"]');if(!field)throw Error(key+': camp absent: '+name);return field};
function fill(key,values){for(const [name,value] of Object.entries(values)){const field=at(key,name);
  if(field.options&&!field.options.includes(value))throw Error(key+'.'+name+': «'+value+'» no és al desplegable');field.value=value}}
function review(key,state,evidences='',justification=''){const row=rowOf(key);
  row.querySelector('.fstate').value=state;row.querySelector('.fev').value=evidences;row.querySelector('.fjust').value=justification}
const shown=key=>({camps:Object.fromEntries(FIELDS[key].map(name=>[name,at(key,name).value])),opcions:at(key,'classe').options,
  tipusData:key==='classe_previa'?at(key,'data').type:null,estat:rowOf(key).querySelector('.fstate').value,
  evidencies:rowOf(key).querySelector('.fev').value,justificacio:rowOf(key).querySelector('.fjust').value,
  avisos:[...rowOf(key).innerHTML.matchAll(/<p class="notice">([\s\S]*?)<\/p>/g)].map(match=>match[1]),
  copia:rowOf(key).innerHTML.includes('class="copy-unit"'),areaJson:rowOf(key).innerHTML.includes('structured-text')});
const DEVICE={id:'BOMBA-INF-3',solucio:'Bomba d’infusió sintètica',versio:'3.2',funcio:'Administra la infusió programada.',
  finalitat:'Infusió controlada de medicació en pacients hospitalitzats.',context_us:'Unitats d’hospitalització; ús per infermeria.'};
const reviewDevice=()=>{fill('dispositiu_controlat',{...DEVICE,classe:'IIb',acreditat:'true'});
  review('dispositiu_controlat','verificat','E01','Fitxa tècnica i declaració de conformitat del dispositiu.')};
const out={scripts:loaded};

(async()=>{
  if(!input.entrada){
    // Primera passada: del formulari a l’entrada M05, que el motor executarà fora de la pàgina.
    fromForm();
    out.m05=press('exportM05');
    return;
  }
  // --- Sessió neta: els dos fitxers de M05 i després els camps ----------------------------------------------
  out.attached=await attach(input.entrada,input.resultat,'EXP-OBJECTES');
  header('REVISOR-PROVA','2026-12-05');
  reviewM06();
  out.empty={dispositiu:shown('dispositiu_controlat'),previa:shown('classe_previa')};
  out.withoutDevice=press('exportM06');
  fill('dispositiu_controlat',{id:DEVICE.id,classe:'IIb'});
  out.partial=press('exportM06').message;
  out.partialKept=c.build().fets.dispositiu_controlat.valor;
  fill('dispositiu_controlat',DEVICE);
  review('dispositiu_controlat','verificat','E01','Fitxa tècnica i declaració de conformitat del dispositiu.');
  out.unanswered=press('exportM06').message;
  fill('dispositiu_controlat',{acreditat:'true'});
  out.device=press('exportM06');

  // Classificació anterior: la identitat es copia de la unitat avaluada amb el botó.
  objects.copyUnit(rowOf('classe_previa'),c.build().unitat);
  fill('classe_previa',{classe:'IIb',autor:'Comitè de producte sanitari (fictici)',data:'2026-11-30',
    regles:'Annex VIII, regla 11\n\n  Annex VIII, 3.3  ',acreditat:'true'});
  review('classe_previa','verificat','E01','Informe de classificació anterior de la mateixa versió.');
  out.previous=press('exportM06');
  fill('classe_previa',{classe:'IIa'});
  out.previousDiscrepant=press('exportM06');
  fill('classe_previa',{data:'2027-01-01'});
  out.futureDate=press('exportM06').message;
  fill('classe_previa',{data:'2026-11-30'});

  // El registre desat i tornat a carregar mostra els mateixos camps i exporta el mateix.
  elements.save.onclick();
  c.load(JSON.parse(downloads[downloads.length-1].text));
  out.reloadedShown={dispositiu:shown('dispositiu_controlat'),previa:shown('classe_previa')};
  out.reloaded=press('exportM06');

  // Un objecte a mig revisar no es perd en desar, encara que la fila sigui «desconegut».
  review('dispositiu_controlat','desconegut','E01','Pendent de rebre la declaració de conformitat.');
  out.unknownState=press('exportM06');
  elements.save.onclick();
  c.load(JSON.parse(downloads[downloads.length-1].text));
  out.unknownShown=shown('dispositiu_controlat');

  // «Buida tots els camps»: no hi ha objecte ni revisió.
  objects.clear(rowOf('dispositiu_controlat'));objects.clear(rowOf('classe_previa'));
  out.clearedShown=shown('classe_previa');
  out.cleared=press('exportM06');

  // --- Una entrada M06 que ja porta l’objecte: es mostra en camps i es torna a exportar igual ---------------
  c.load(JSON.parse(input.exemple));
  out.loadedShown={dispositiu:shown('dispositiu_controlat'),previa:shown('classe_previa')};
  out.loaded=press('exportM06');

  // --- Camps que el contracte no defineix: es conserven i s’avisa, fins que es demana treure’ls -------------
  const extra=JSON.parse(input.exemple);
  extra.classe_previa.notes='nota interna';extra.classe_previa.unitat.pais='ES';extra.classe_previa.revisio.origen='manual';
  c.load(extra);
  out.extraShown=shown('classe_previa');
  out.extraBlocked=press('exportM06').message;
  out.extraKept=c.build().fets.classe_previa.valor;
  at('classe_previa','treu_extres').checked=true;
  out.extraUnsigned=press('exportM06').message;
  // Treure’ls és una edició de la fila: la signa qui consta a la capçalera.
  header('REVISOR-PROVA','2026-12-05');
  out.extraRemoved=press('exportM06');

  // --- Valors fora de les llistes i tipus inesperats: es mostren, no es canvien en silenci ------------------
  const odd=JSON.parse(input.exemple);
  Object.assign(odd.classe_previa,{regim:'IVDR',classe:'A',data:'17/09/2026',regles:'Regla 11'});
  c.load(odd);
  out.oddShown=shown('classe_previa');
  out.oddBlocked=press('exportM06').message;

  // --- Sessions desades abans d’aquests camps: l’objecte escrit com a JSON i un valor sense estructura -----
  const legacy=JSON.parse(out.device.text),typed=legacy.dispositiu_controlat;
  delete legacy.dispositiu_controlat;
  legacy.fets.dispositiu_controlat={valor:typed,estat:'declarat',evidencies:[],justificacio:'Justificació general antiga'};
  legacy.fets.classe_previa={valor:'IIa segons l’informe antic',estat:'declarat',evidencies:[],justificacio:''};
  c.load(legacy);
  out.legacyShown={dispositiu:shown('dispositiu_controlat'),previa:shown('classe_previa')};
  out.legacyKept=c.build().fets.classe_previa.valor;
  out.legacyBlocked=press('exportM06').message;
  objects.clear(rowOf('classe_previa'));
  out.legacy=press('exportM06');

  // --- Amb el formulari carregat: la declaració del peticionari es conserva al costat dels camps ------------
  fromForm();
  out.sameM05=press('exportM05').text===input.entrada;
  out.keptMessage=await attach(input.entrada,input.resultat);
  out.formShown=shown('dispositiu_controlat');
  out.declaration=c.snapshot().dispositiu_controlat.declaracio;
  reviewM06();reviewDevice();
  out.form=press('exportM06');
})().then(()=>process.stdout.write(JSON.stringify(out)),error=>{console.error(error);process.exit(1)});
'''

UNIT = ['id', 'solucio', 'versio', 'funcio', 'finalitat', 'context_us']
DEVICE = {
    'id': 'BOMBA-INF-3',
    'solucio': 'Bomba d’infusió sintètica',
    'versio': '3.2',
    'funcio': 'Administra la infusió programada.',
    'finalitat': 'Infusió controlada de medicació en pacients hospitalitzats.',
    'context_us': 'Unitats d’hospitalització; ús per infermeria.',
}
REVIEW = {
    'valor': True,
    'estat': 'verificat',
    'evidencies': ['E01'],
    'revisor': 'REVISOR-PROVA',
    'data_revisio': '2026-12-05',
}


def node(script, payload):
    result = subprocess.run(
        ['node', '-e', script],
        cwd=ROOT,
        input=json.dumps(payload, ensure_ascii=False),
        capture_output=True,
        text=True,
        encoding='utf-8',
    )
    if result.returncode:
        raise AssertionError(result.stderr)
    return json.loads(result.stdout)


def cli(*args):
    return subprocess.run(
        [sys.executable, '-m', 'motor_cedial'] + [str(arg) for arg in args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding='utf-8',
        env={**os.environ, 'PYTHONUTF8': '1'},
    )


def pending(result):
    return {item['fet']: item['tipus'] for item in result['preguntes_pendents']}


class ObjectesM06Tests(unittest.TestCase):
    """Del formulari a una entrada M06 amb dispositiu controlat i classe prèvia, sense escriure JSON."""

    @classmethod
    def setUpClass(cls):
        cls.first = node(REVISOR, {})
        cls.exemple = json.loads((ROOT / EXEMPLE).read_text(encoding='utf-8'))
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            entrada = folder / 'entrada-m05.json'
            entrada.write_text(cls.first['m05']['text'], encoding='utf-8')
            cls.m05 = cli(entrada, '--modul', 'M05', '--sortida', folder / 'M05')
            if cls.m05.returncode:
                raise AssertionError(cls.m05.stdout + cls.m05.stderr)
            cls.out = node(
                REVISOR,
                {
                    'entrada': cls.first['m05']['text'],
                    'resultat': (folder / 'M05/resultat.json').read_text(encoding='utf-8'),
                    'exemple': json.dumps(cls.exemple, ensure_ascii=False),
                },
            )
            path = folder / 'entrada-m06.json'
            path.write_text(cls.out['form']['text'], encoding='utf-8')
            cls.m06 = cli(path, '--modul', 'M06', '--sortida', folder / 'M06')
            cls.written = (
                json.loads((folder / 'M06/resultat.json').read_text(encoding='utf-8'))
                if cls.m06.returncode == 0
                else None
            )

    def entry(self, name):
        self.assertIn('text', self.out[name], self.out[name])
        return json.loads(self.out[name]['text'])

    def test_the_page_loads_the_fields_before_its_own_script(self):
        scripts = self.out['scripts']
        self.assertIn('objectes-m06.js', scripts)
        self.assertLess(scripts.index('objectes-m06.js'), scripts.index('(pàgina)'))

    def test_m05_qualifies_software_that_controls_a_device(self):
        self.assertIn('resolt: mdsw_propi / MDR', self.m05.stdout)

    def test_both_objects_have_fields_and_no_json_area(self):
        for name, key in [('dispositiu', 'dispositiu_controlat'), ('previa', 'classe_previa')]:
            row = self.out['empty'][name]
            with self.subTest(objecte=key):
                self.assertFalse(row['areaJson'])
                self.assertEqual(row['opcions'], ['', 'I', 'IIa', 'IIb', 'III'])
                self.assertEqual(row['camps']['regim'], 'MDR')
                self.assertTrue(
                    all(row['camps'][field] == '' for field in UNIT + ['classe', 'acreditat']), row['camps']
                )
                self.assertEqual((row['estat'], row['avisos']), ('desconegut', []))
        self.assertEqual(self.out['empty']['previa']['tipusData'], 'date')
        self.assertTrue(self.out['empty']['previa']['copia'])
        self.assertFalse(self.out['empty']['dispositiu']['copia'])

    def test_without_the_device_the_engine_asks_for_it(self):
        entry = self.entry('withoutDevice')
        self.assertNotIn('dispositiu_controlat', entry)
        result = m06.evaluate(entry)
        self.assertEqual(result['estat'], 'pendent_informacio')
        self.assertEqual(pending(result).get('dispositiu_controlat'), 'pendent')

    def test_a_half_filled_device_is_not_exported_and_is_not_lost(self):
        message = self.out['partial']
        self.assertTrue(
            message.startswith('No es pot exportar M06: M06-Q03 (dispositiu_controlat): falta a la identitat: '),
            message,
        )
        for label in ['Solució o producte', 'Versió', 'Funció', 'Finalitat prevista', 'Context d’ús']:
            self.assertIn(label, message)
        self.assertNotIn('ID,', message)
        self.assertIn('Completa’l o buida’n tots els camps', message)
        kept = self.out['partialKept']
        self.assertEqual((kept['unitat']['id'], kept['classe'], kept['regim']), (DEVICE['id'], 'IIb', 'MDR'))

    def test_a_verified_review_needs_its_answer(self):
        self.assertIn(
            'M06-Q03 (dispositiu_controlat): respon Sí o No a la pregunta de la revisió', self.out['unanswered']
        )

    def test_the_device_filled_in_with_fields_gives_its_class_to_the_software(self):
        entry = self.entry('device')
        self.assertEqual(
            entry['dispositiu_controlat'],
            {
                'unitat': DEVICE,
                'regim': 'MDR',
                'classe': 'IIb',
                'revisio': {**REVIEW, 'justificacio': 'Fitxa tècnica i declaració de conformitat del dispositiu.'},
            },
        )
        self.assertNotIn('classe_previa', entry)
        result = m06.evaluate(entry)
        self.assertEqual((result['estat'], result['classe_proposada']), ('resolt', 'IIb'))
        self.assertIn(('IIb', 'M06-G07'), {(c['classe'], c['regla']) for c in result['classes_candidates']})

    def test_a_previous_class_filled_in_with_fields_is_compared_by_the_engine(self):
        entry = self.entry('previous')
        self.assertEqual(
            entry['classe_previa'],
            {
                'unitat': entry['unitat'],
                'regim': 'MDR',
                'classe': 'IIb',
                'revisio': {**REVIEW, 'justificacio': 'Informe de classificació anterior de la mateixa versió.'},
                'autor': 'Comitè de producte sanitari (fictici)',
                'data': '2026-11-30',
                'regles': ['Annex VIII, regla 11', 'Annex VIII, 3.3'],
            },
        )
        result = m06.evaluate(entry)
        self.assertEqual(
            (result['estat'], result['classe_proposada'], result['comparacio_previa']), ('resolt', 'IIb', 'concordant')
        )
        discrepant = m06.evaluate(self.entry('previousDiscrepant'))
        self.assertEqual((discrepant['estat'], discrepant['comparacio_previa']), ('revisio_experta', 'discrepant'))

    def test_a_previous_class_dated_after_the_evaluation_is_refused_with_both_dates(self):
        self.assertIn(
            'M06-Q37 (classe_previa): la data de la classificació (2027-01-01) és posterior a la data d’avaluació (2026-12-05)',
            self.out['futureDate'],
        )

    def test_a_saved_review_shows_the_same_fields_and_exports_the_same(self):
        shown = self.out['reloadedShown']
        self.assertEqual({field: shown['dispositiu']['camps'][field] for field in UNIT}, DEVICE)
        self.assertEqual(
            (
                shown['dispositiu']['camps']['classe'],
                shown['dispositiu']['camps']['acreditat'],
                shown['dispositiu']['estat'],
                shown['dispositiu']['evidencies'],
            ),
            ('IIb', 'true', 'verificat', 'E01'),
        )
        previa = shown['previa']
        self.assertEqual(
            (previa['camps']['classe'], previa['camps']['autor'], previa['camps']['data'], previa['camps']['regles']),
            ('IIa', 'Comitè de producte sanitari (fictici)', '2026-11-30', 'Annex VIII, regla 11\nAnnex VIII, 3.3'),
        )
        self.assertEqual(self.entry('reloaded'), self.entry('previousDiscrepant'))

    def test_an_unreviewed_object_is_exported_as_unknown_and_survives_saving(self):
        entry = self.entry('unknownState')
        self.assertEqual(entry['dispositiu_controlat']['unitat'], DEVICE)
        self.assertEqual(
            entry['dispositiu_controlat']['revisio'],
            {
                'valor': None,
                'estat': 'desconegut',
                'evidencies': ['E01'],
                'revisor': 'REVISOR-PROVA',
                'data_revisio': '2026-12-05',
                'justificacio': 'Pendent de rebre la declaració de conformitat.',
            },
        )
        self.assertEqual(pending(m06.evaluate(entry)).get('dispositiu_controlat'), 'pendent')
        shown = self.out['unknownShown']
        self.assertEqual({field: shown['camps'][field] for field in UNIT}, DEVICE)
        self.assertEqual(
            (shown['camps']['classe'], shown['camps']['acreditat'], shown['estat']), ('IIb', 'true', 'desconegut')
        )

    def test_emptying_the_fields_removes_the_object_and_its_review(self):
        shown = self.out['clearedShown']
        self.assertEqual((shown['estat'], shown['evidencies'], shown['justificacio']), ('desconegut', '', ''))
        entry = self.entry('cleared')
        self.assertNotIn('dispositiu_controlat', entry)
        self.assertNotIn('classe_previa', entry)
        m06.validate(entry)

    def test_an_entry_that_brings_the_object_shows_it_in_fields_and_exports_it_unchanged(self):
        original = self.exemple['classe_previa']
        shown = self.out['loadedShown']['previa']
        self.assertEqual({field: shown['camps'][field] for field in UNIT}, original['unitat'])
        self.assertEqual(
            (
                shown['camps']['regim'],
                shown['camps']['classe'],
                shown['camps']['acreditat'],
                shown['camps']['autor'],
                shown['camps']['data'],
                shown['camps']['regles'],
            ),
            ('MDR', original['classe'], 'true', original['autor'], original['data'], '\n'.join(original['regles'])),
        )
        # L’observació que portava l’objecte passa a ser la revisió de la fila.
        self.assertEqual(
            (shown['estat'], shown['evidencies'], shown['justificacio']),
            ('verificat', ', '.join(original['revisio']['evidencies']), original['revisio']['justificacio']),
        )
        self.assertEqual(self.out['loadedShown']['dispositiu']['camps']['id'], '')
        entry = self.entry('loaded')
        self.assertEqual(entry['classe_previa'], original)
        self.assertNotIn('dispositiu_controlat', entry)
        before, after = m06.evaluate(self.exemple), m06.evaluate(entry)
        for field in ['estat', 'classe_proposada', 'comparacio_previa']:
            self.assertEqual(after[field], before[field], field)

    def test_fields_outside_the_contract_are_kept_and_reported_until_removed(self):
        notice = ' '.join(self.out['extraShown']['avisos'])
        for name in ['notes', 'unitat.pais', 'revisio.origen']:
            self.assertIn('<code>' + name + '</code>', notice)
        self.assertIn(
            'M06-Q37 (classe_previa): porta camps que el motor no admet (notes, unitat.pais, revisio.origen)',
            self.out['extraBlocked'],
        )
        kept = self.out['extraKept']
        self.assertEqual(
            (kept['notes'], kept['unitat']['pais'], kept['revisio']['origen']), ('nota interna', 'ES', 'manual')
        )
        # Sense els camps sobrers la fila ha canviat: pren el revisor i la data de la capçalera, que han de constar.
        self.assertIn('classe_previa: revisió incompleta', self.out['extraUnsigned'])
        original = self.exemple['classe_previa']
        self.assertEqual(
            self.entry('extraRemoved')['classe_previa'],
            {**original, 'revisio': {**original['revisio'], 'revisor': 'REVISOR-PROVA', 'data_revisio': '2026-12-05'}},
        )

    def test_values_outside_the_lists_are_shown_and_reported_not_replaced(self):
        shown = self.out['oddShown']
        self.assertEqual(
            (shown['camps']['regim'], shown['camps']['classe'], shown['camps']['data'], shown['camps']['regles']),
            ('IVDR', 'A', '17/09/2026', 'Regla 11'),
        )
        self.assertEqual(shown['tipusData'], 'text')
        self.assertIn('A', shown['opcions'])
        message = self.out['oddBlocked']
        for problem in [
            'el règim ha de ser MDR',
            'falta la classe (I, IIa, IIb o III)',
            'falta la data de la classificació o no és vàlida',
        ]:
            self.assertIn(problem, message)
        # Una sola regla escrita com a text es llegeix com la llista d’una regla.
        self.assertNotIn('falten les regles', message)

    def test_an_object_typed_as_json_in_an_older_session_is_shown_in_fields(self):
        device = self.out['legacyShown']['dispositiu']
        self.assertEqual({field: device['camps'][field] for field in UNIT}, DEVICE)
        self.assertEqual(
            (
                device['camps']['classe'],
                device['camps']['acreditat'],
                device['estat'],
                device['evidencies'],
                device['justificacio'],
            ),
            ('IIb', 'true', 'verificat', 'E01', 'Fitxa tècnica i declaració de conformitat del dispositiu.'),
        )
        self.assertEqual(self.entry('legacy')['dispositiu_controlat'], self.entry('device')['dispositiu_controlat'])

    def test_an_unstructured_value_stays_visible_until_the_fields_replace_it(self):
        previa = self.out['legacyShown']['previa']
        self.assertEqual(len(previa['avisos']), 1)
        self.assertIn('IIa segons l’informe antic', previa['avisos'][0])
        self.assertEqual(self.out['legacyKept'], 'IIa segons l’informe antic')
        self.assertIn('classe_previa: cal omplir els camps de l’objecte', self.out['legacyBlocked'])
        self.assertNotIn('classe_previa', self.entry('legacy'))

    def test_from_the_form_to_an_entry_that_the_engine_accepts_from_the_command_line(self):
        self.assertTrue(self.out['sameM05'])
        self.assertIn('S’han conservat els fets i les declaracions de la sessió', self.out['keptMessage'])
        # La declaració del peticionari continua sent text; els camps comencen buits.
        self.assertIn('No controla cap dispositiu', self.out['declaration'])
        self.assertEqual((self.out['formShown']['camps']['id'], self.out['formShown']['estat']), ('', 'declarat'))
        entry = self.entry('form')
        self.assertEqual(entry['dispositiu_controlat']['unitat'], DEVICE)
        self.assertEqual(entry['dispositiu_controlat']['revisio']['data_revisio'], '2026-12-04')
        self.assertEqual(self.m06.returncode, 0, self.m06.stdout + self.m06.stderr)
        self.assertIn('resolt: IIb / MDR', self.m06.stdout)
        self.assertEqual(self.written['classe_proposada'], 'IIb')
        self.assertEqual(
            self.written['fets_utilitzats']['dispositiu_controlat'], entry['dispositiu_controlat']['revisio']
        )


if __name__ == '__main__':
    unittest.main()
