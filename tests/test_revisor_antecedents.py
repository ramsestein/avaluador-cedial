"""De M05 a M06 sense editar JSON: el revisor munta l’entrada M06 a partir de l’entrada M05 que s’ha executat i
del resultat que el motor n’ha escrit.

- L’empremta que calcula el navegador (`revisor/antecedents.js`) ha de ser, byte a byte, `motor_cedial.m05.digest`.
- El resultat carregat ha de correspondre a l’entrada carregada; si no, el revisor el rebutja i ho explica.
- L’entrada M06 exportada ha de ser acceptada pel motor, també des de la línia d’ordres.

El revisor es carrega a node amb els scripts de la pàgina i en el mateix ordre, sobre un DOM fals. El DOM fals no té
files de fets (les edicions es fan sobre l’estat, `snapshot`), però sí les files d’evidències, els fitxers triats i
les descàrregues, de manera que es proven els botons reals de muntar i d’exportar.
"""

import hashlib
import json
import os
import random
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from motor_cedial import m05, m06
from motor_cedial.__main__ import evaluate_module, no_duplicates, serialize
from motor_cedial.m05 import InputError, digest
from portal import expedient_demo

ROOT = Path(__file__).resolve().parents[1]

# Carrega `revisor/antecedents.js` sol: empremtes i comprovació d’antecedents, sense la pàgina.
EMPREMTA = r'''
const fs=require('fs'),vm=require('vm');
global.window={};
vm.runInThisContext(fs.readFileSync('revisor/antecedents.js','utf8'));
const A=window.CEDIAL_ANTECEDENTS;
const input=JSON.parse(fs.readFileSync(0,'utf8'));
const attempt=fn=>{try{return fn()}catch(error){return {error:error.message}}};
const pipeline=fs.readFileSync('pipeline/index.html','utf8').match(/const antecedents=(\{.*?\});/)[1];
const out={table:A.table,pipelineTable:vm.runInThisContext('('+pipeline+')'),texts:{},values:{},hashes:[],fields:{},pairs:{}};
for(const [name,text] of Object.entries(input.texts))out.texts[name]=attempt(()=>({canonical:A.canonical(text),digest:A.digest(text)}));
for(const name of input.values)out.values[name]=attempt(()=>A.digestValue(JSON.parse(input.texts[name])));
out.hashes=input.hashes.map(text=>A.sha256(A.utf8(text)));
for(const [target,files] of Object.entries(input.fields))out.fields[target]=attempt(()=>A.fields(target,files));
for(const [name,[module,entry,result]] of Object.entries(input.pairs))out.pairs[name]=attempt(()=>A.verify(module,entry,result));
process.stdout.write(JSON.stringify(out));
'''

# Carrega el revisor com la pàgina i recorre el circuit amb els seus botons.
REVISOR = r'''
const fs=require('fs'),vm=require('vm');
const page=fs.readFileSync('revisor/index.html','utf8');
const unescape=text=>text.replace(/&(amp|lt|gt|quot|#39);/g,(_,name)=>({amp:'&',lt:'<',gt:'>',quot:'"','#39':"'"}[name]));
let rows=[];const downloads=[];let blob='';
function element(){
  const fields={};
  const e={value:'',textContent:'',innerHTML:'',className:'',style:{},dataset:{},files:[],querySelectorAll:()=>[],
    append:child=>{if(/(^| )evidence( |$)/.test(child.className))rows.push(child)},addEventListener:()=>{},
    remove:()=>{rows=rows.filter(row=>row!==e)},click:()=>{if(e.download)downloads.push({name:e.download,text:blob})},
    // Els tres camps d’una fila d’evidència es llegeixen del que la pàgina hi ha escrit.
    querySelector:selector=>{
      const name={'.eid':'eid','.eref':'eref','.eloc':'eloc'}[selector];
      if(!name)return element();
      if(!fields[name])fields[name]={value:unescape((e.innerHTML.match(new RegExp('class="'+name+'" value="([^"]*)"'))||[])[1]||'')};
      return fields[name];
    }};
  return e;
}
const elements={};
const $=id=>elements[id]||(elements[id]=element());
global.window={};
global.document={body:{appendChild:()=>{}},getElementById:$,createElement:()=>element(),querySelectorAll:selector=>selector==='.evidence'?rows:[]};
global.FileReader=class{readAsText(file){if(file.broken){this.onerror();return}this.result=file.text;this.onload()}};
global.Blob=class{constructor(parts){this.text=parts.join('')}};
global.URL={createObjectURL:value=>{blob=value.text;return 'blob:'},revokeObjectURL:()=>{}};
global.setTimeout=()=>0;
// Els mateixos scripts que la pàgina i en el mateix ordre: abans i després del script principal.
const inline=page.match(/<script>\r?\n([\s\S]*?)\r?\n<\/script>/);
const sources=text=>[...text.matchAll(/<script src="([^"]+)"><\/script>/g)].map(match=>match[1]);
for(const file of sources(page.slice(0,inline.index)))vm.runInThisContext(fs.readFileSync('revisor/'+file,'utf8'));
vm.runInThisContext(inline[1]);
for(const file of sources(page.slice(inline.index)))vm.runInThisContext(fs.readFileSync('revisor/'+file,'utf8'));

const c=window.CEDIAL_REVISOR_CONTRACT;
const input=JSON.parse(fs.readFileSync(0,'utf8'));
const read=file=>JSON.parse(fs.readFileSync(file,'utf8'));
const copy=value=>JSON.parse(JSON.stringify(value));
const header=(reviewer,date)=>{elements.reviewer.value=reviewer;elements.reviewDate.value=date};
// Com a la pàgina: la fila buida que hi ha en carregar és la primera evidència; si no n’hi ha, se n’afegeix una.
function evidence(e){let row=rows.find(r=>!r.querySelector('.eref').value);if(!row){elements.addEvidence.onclick();row=rows[rows.length-1]}
  row.querySelector('.eid').value=e.id;row.querySelector('.eref').value=e.referencia;row.querySelector('.eloc').value=e.localitzador}
const verify=(key,value,extra={})=>{const facts=c.snapshot();
  facts[key]={...facts[key],valor:value,estat:'verificat',evidencies:['E01'],justificacio:'Contrastat amb la documentació.',...extra}};
const file=(name,text)=>text===undefined?undefined:{name,text};
// Tria els dos fitxers i prem «Munta l’entrada M06»; retorna el missatge que veu la persona revisora.
async function attach(entry,result,expedient){
  $('m05Entry').files=[file('entrada-m05.json',entry)].filter(Boolean);
  $('m05Result').files=[file('resultat.json',result)].filter(Boolean);
  if(expedient!==undefined)$('m06Expedient').value=expedient;
  await $('attachM05').onclick();
  return $('antecedentStatus').textContent;
}
// Prem un botó d’exportació; retorna el fitxer descarregat, o el missatge si no s’ha exportat res.
function press(id){const before=downloads.length;elements[id].onclick();
  return downloads.length>before?downloads[downloads.length-1]:{message:elements.out.textContent}}
const E01={id:'E01',referencia:'Memòria funcional sintètica',localitzador:'§3'};
const M05={unitat_delimitada:true,finalitat_coherent:true,es_software:true,cas_especial:false,finalitat_medica_propia:true,
  accessori:false,control_dispositiu:false,accio_mes_enlla:true,benefici_individual:true,finalitat_mdr:true};
const M06={relacio:'independent',decisio_diagnostic_terapia:true,impacte_mort_irreversible:false,impacte_greu_cirurgia:false,
  monitoratge_fisiologic:false,monitoratge_vital_perill_immediat:false,contracepcio:false,bucle_tancat:false};
const reviewM06=()=>Object.entries(M06).forEach(([key,value])=>verify(key,value));
// M06-Q01: la fila d’identitat amb la comparació amb M05 que tria la persona revisora.
const identity=match=>verify('unitat',copy(c.build().unitat),{identitat_m05:match});
function fromForm(){c.load(read('exemples/formulari-peticionari-complet-sintetic.json'));header('REVISOR-PROVA','2026-12-04');
  evidence(E01);Object.entries(M05).forEach(([key,value])=>verify(key,value))}
const out={};

(async()=>{
  if(!input.entrada){
    // Primera passada: del formulari a l’entrada M05, que el motor executarà fora de la pàgina.
    fromForm();
    out.m05=press('exportM05');
    out.expedient=elements.m06Expedient.value;
    out.withoutSession=press('exportM06').message;
    return;
  }
  // --- Sense cap sessió: només els dos fitxers i l’expedient ------------------------------------------------
  out.missingFiles=await attach(undefined,input.resultat,'EXP-NET');
  out.missingExpedient=await attach(input.entrada,input.resultat,'   ');
  out.cleanMessage=await attach(input.entrada,input.resultat,'EXP-NET');
  out.cleanFacts=Object.keys(c.snapshot());
  out.cleanEvidence=c.build().evidencies;
  out.untouched=press('exportM06');
  header('REVISOR-PROVA','2026-12-05');
  identity(null);
  out.identityPending=press('exportM06').message;
  identity(true);reviewM06();
  out.clean=press('exportM06');
  // El registre desat i tornat a carregar conserva l’antecedent i la comparació d’identitat.
  elements.save.onclick();
  c.load(JSON.parse(downloads[downloads.length-1].text));
  out.reloaded=press('exportM06');
  c.snapshot().unitat={...c.snapshot().unitat,identitat_m05:false,estat:'contradictori'};
  out.discrepant=press('exportM06');
  // L’entrada M06 exportada es pot tornar a carregar i exportar: ja incorpora l’antecedent.
  c.load(JSON.parse(out.clean.text));
  out.reexported=press('exportM06');

  // --- Amb el formulari carregat: es conserven les declaracions i les revisions -----------------------------
  fromForm();
  out.sameM05=press('exportM05').text===input.entrada;
  out.keptMessage=await attach(input.entrada,input.resultat);
  out.keptExpedient=elements.m06Expedient.value;
  out.keptDeclaration=c.snapshot().relacio.declaracions_peticionari;
  out.keptM05Fact=c.snapshot().es_software.estat;
  identity(true);reviewM06();
  // Un fet d’un altre mòdul a mig revisar no ha d’impedir exportar M06.
  c.snapshot().sistema_maquina={...c.snapshot().sistema_maquina,valor:true,estat:'verificat',evidencies:[],justificacio:''};
  out.kept=press('exportM06');
  out.exportMessage=elements.out.textContent;

  // --- Fitxers que no es corresponen: es rebutgen i la sessió no canvia -------------------------------------
  const before=JSON.stringify(c.build());
  out.mismatch=await attach(input.entrada,input.altreResultat);
  out.wrongModule=await attach(input.entrada,input.resultatM06);
  out.twoResults=await attach(input.resultat,input.resultat);
  out.noResult=await attach(input.entrada,input.entrada);
  out.notJson=await attach(input.entrada,'{"modul":');
  $('m05Entry').files=[{name:'entrada-m05.json',broken:true}];$('m05Result').files=[file('resultat.json',input.resultat)];
  await $('attachM05').onclick();
  out.unreadable=$('antecedentStatus').textContent;
  out.sessionKept=JSON.stringify(c.build())===before;
  // Els dos fitxers en l’altre ordre i la còpia de l’entrada que el motor desa a la carpeta de sortida.
  out.swapped=await attach(input.resultat,input.copiaEntrada);
  out.swappedEntry=press('exportM06');

  // --- Un resultat M05 no resolt s’incorpora, amb avís ------------------------------------------------------
  out.pendingMessage=await attach(input.entradaPendent,input.resultatPendent);
  out.pending=press('exportM06');

  // --- Una sessió d’una altra unitat se substitueix ---------------------------------------------------------
  c.load(read('exemples/M05/diagnostic-sintetic.json'));
  out.replacedMessage=await attach(input.entrada,input.resultat,'EXP-NET');
  out.replacedFacts=Object.keys(c.snapshot());
})().then(()=>process.stdout.write(JSON.stringify(out)),error=>{console.error(error);process.exit(1)});
'''

M06_KEYS = {
    'schema_version',
    'expedient',
    'data_avaluacio',
    'unitat',
    'entrada_m05',
    'resultat_m05_sha256',
    'evidencies',
    'fets',
    'cribratge',
}
M06_FACTS = {
    'mateixa_unitat',
    'relacio',
    'decisio_diagnostic_terapia',
    'impacte_mort_irreversible',
    'impacte_greu_cirurgia',
    'monitoratge_fisiologic',
    'monitoratge_vital_perill_immediat',
    'contracepcio',
    'bucle_tancat',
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


def text_of(value):
    """El text que el motor escriu als fitxers de la carpeta de sortida."""
    return serialize(value)


class EmpremtaTests(unittest.TestCase):
    """L’empremta del navegador és la de Python sobre tots els fitxers i resultats del repositori."""

    @classmethod
    def setUpClass(cls):
        texts = {}
        # Tots els JSON d’exemples/ i de sortides/: entrades, formularis i resultats desats.
        for path in sorted(list((ROOT / 'exemples').rglob('*.json')) + list((ROOT / 'sortides').rglob('*.json'))):
            texts[path.relative_to(ROOT).as_posix()] = path.read_text(encoding='utf-8')
        cls.files = sorted(texts)
        # Els resultats que el motor calcula ara sobre els exemples executables i sobre l’expedient de demostració.
        cls.computed = 0
        for path in sorted((ROOT / 'exemples').glob('M[0-9][0-9]/*.json')):
            try:
                result, _ = evaluate_module(path.parent.name, json.loads(path.read_text(encoding='utf-8')))
            except InputError:
                continue  # fitxers de revisió que no són entrades del motor
            texts['resultat de ' + path.relative_to(ROOT).as_posix()] = text_of(result)
            cls.computed += 1
        cls.passos = {pas['modul']: pas for pas in expedient_demo.executa()}
        for modul, pas in cls.passos.items():
            texts['demo ' + modul + ' entrada'] = text_of(pas['entrada'])
            texts['demo ' + modul + ' resultat'] = text_of(pas['resultat'])
            # El mateix document escrit com ho faria una altra eina: només ASCII, sense espais.
            texts['demo ' + modul + ' resultat ASCII'] = json.dumps(pas['resultat'])
        # Nombres: el navegador no distingeix 1 de 1.0 ni conserva enters grans; el text canònic sí.
        rnd = random.Random(20261205)
        floats = [struct.unpack('<d', struct.pack('<Q', rnd.getrandbits(64)))[0] for _ in range(4000)]
        floats = [x for x in floats if x == x and abs(x) != float('inf')]
        floats += [
            0.1,
            1.0,
            -0.0,
            1e15,
            1e16,
            9999999999999998.0,
            1e-4,
            1e-5,
            0.000123,
            123456.789,
            5e-324,
            1.7976931348623157e308,
            1e21,
            1e22,
            2.0**53 + 2,
            1.5e300,
            100.0,
            1e-7,
            0.3,
            2.5e-5,
        ]
        texts['decimals'] = json.dumps(floats)
        texts['enters'] = json.dumps([0, -1, 2**53, 2**53 + 1, -(2**64), 10**40, 7])
        texts['lexemes'] = (
            '[1.0, 1E2, 1e2, -0, -0.0, 0e0, 1.50, 12345678901234567890123456789, 1e-7, 2.5e+3, 0.1e1, 123e-2]'
        )
        # Cadenes i claus: no ASCII sense escapar, controls escapats i ordre de claus per punt de codi.
        texts['cadenes'] = json.dumps(
            {
                'a b': 'x\u007f ',
                'é': 'ç·’«»',
                'z': '\x00\x01\x1f\b\f\n\r\t"\\/',
                'traça': ['avís', {'à': None, 'a': True, 'A': False}],
            },
            ensure_ascii=False,
        )
        texts['claus'] = json.dumps(
            {'\U0001f600': 1, '￿': 2, '': 3, '퟿': 4, 'a': 5, '\U00010000': 6, '': 7}, ensure_ascii=False
        )
        texts['escapaments'] = r'{"é😀":"\/A\n ", "￿":1, "😀":2, "a":[ ], "b":{ }}'
        cls.texts = texts
        # El que Python no pot digerir tampoc s’accepta al navegador.
        cls.rejected = {
            'clau duplicada': '{"a": 1, "a": 2}',
            'substitut aïllat': r'{"a": "\ud800"}',
            'fora de rang': '[1e999]',
            'incomplet': '{"a": [1, 2',
            'cua': '{} x',
            'NaN': '[NaN]',
            'coma final': '[1,]',
            'zero inicial': '[01]',
            'control': '"a\tb"',
            'buit': '',
        }
        hashes = ['', 'abc', 'ç\U0001f600'] + ['x' * n for n in range(50, 131)] + ['é' * 1000]
        cls.hashes = hashes
        # Antecedents de tots els mòduls que n’incorporen, a partir de l’expedient de demostració.
        fields = {
            target: {
                modul: {
                    'entrada': text_of(cls.passos[modul]['entrada']),
                    'resultat': text_of(cls.passos[modul]['resultat']),
                }
                for modul in needs
            }
            for target, needs in expedient_antecedents(cls.passos).items()
        }
        m05_entry, m05_result = cls.passos['M05']['entrada'], cls.passos['M05']['resultat']
        other = json.loads((ROOT / 'exemples/M05/diagnostic-sintetic.json').read_text(encoding='utf-8'))
        lossy = '{"schema_version": "2.0", "pes": 1.0}'
        pairs = {
            'ok': ['M05', text_of(m05_entry), text_of(m05_result)],
            'intercanviats': ['M05', text_of(m05_result), text_of(m05_entry)],
            'una altra entrada': ['M05', text_of(other), text_of(m05_result)],
            'un altre mòdul': ['M05', text_of(m05_entry), text_of(cls.passos['M06']['resultat'])],
            'dos resultats': ['M05', text_of(m05_result), text_of(m05_result)],
            'cap resultat': ['M05', text_of(m05_entry), text_of(m05_entry)],
            'llista': ['M05', '[1]', text_of(m05_result)],
            'nombres': [
                'M05',
                lossy,
                json.dumps({'modul': 'M05', 'reproduccio': {'entrada_sha256': digest(json.loads(lossy))}}),
            ],
        }
        cls.out = node(
            EMPREMTA,
            {
                'texts': {**texts, **cls.rejected},
                'values': cls.files,
                'hashes': hashes,
                'fields': {**fields, 'M05': {}, 'M06 sense fitxers': {}},
                'pairs': pairs,
            },
        )

    def test_canonical_text_and_digest_match_python_on_every_example_and_output(self):
        self.assertGreaterEqual(len(self.files), 40)
        self.assertGreaterEqual(self.computed, 20)
        for name, text in self.texts.items():
            with self.subTest(fitxer=name):
                value = json.loads(text)
                self.assertEqual(self.out['texts'][name].get('canonical'), m05.canonical(value))
                self.assertEqual(self.out['texts'][name].get('digest'), digest(value))

    def test_stored_results_keep_the_fingerprint_of_their_entry(self):
        # El que comprova el revisor abans d’incorporar un antecedent: «reproduccio.entrada_sha256» és l’empremta de l’entrada.
        folders = sorted(path.parent for path in (ROOT / 'sortides').rglob('resultat.json'))
        self.assertGreaterEqual(len(folders), 10)
        for folder in folders:
            entrada, resultat = [
                (folder / name).relative_to(ROOT).as_posix() for name in ['entrada.json', 'resultat.json']
            ]
            with self.subTest(sortida=folder.name):
                declared = json.loads(self.texts[resultat])['reproduccio']['entrada_sha256']
                self.assertEqual(self.out['texts'][entrada]['digest'], declared)

    def test_numbers_strings_and_key_order_are_written_as_python_writes_them(self):
        canonical = {
            name: self.out['texts'][name]['canonical'] for name in ['lexemes', 'claus', 'escapaments', 'enters']
        }
        self.assertEqual(
            canonical['lexemes'], '[1.0,100.0,100.0,0,-0.0,0.0,1.5,12345678901234567890123456789,1e-07,2500.0,1.0,1.23]'
        )
        self.assertEqual(
            canonical['enters'], '[0,-1,9007199254740992,9007199254740993,-18446744073709551616,' + str(10**40) + ',7]'
        )
        self.assertEqual(
            [key for key in json.loads(canonical['claus'])], ['', 'a', '퟿', '', '￿', '\U00010000', '\U0001f600']
        )
        self.assertEqual(canonical['escapaments'], '{"a":[],"b":{},"é\U0001f600":"/A\\n ","￿":1,"\U0001f600":2}')

    def test_what_python_cannot_digest_is_rejected(self):
        for name in self.rejected:
            with self.subTest(cas=name):
                self.assertIn('error', self.out['texts'][name])
        self.assertIn('clau duplicada «a»', self.out['texts']['clau duplicada']['error'])
        with self.assertRaises(InputError):
            json.loads(self.rejected['clau duplicada'], object_pairs_hook=no_duplicates)
        with self.assertRaises(UnicodeEncodeError):
            digest(json.loads(self.rejected['substitut aïllat']))
        with self.assertRaises(ValueError):
            digest(json.loads(self.rejected['fora de rang']))

    def test_sha256_matches_hashlib_around_block_boundaries(self):
        self.assertEqual(self.out['hashes'], [hashlib.sha256(text.encode('utf-8')).hexdigest() for text in self.hashes])

    def test_digest_of_a_value_is_the_digest_of_the_file_the_page_writes(self):
        for name in self.files:
            with self.subTest(fitxer=name):
                self.assertEqual(self.out['values'][name], digest(json.loads(self.texts[name])))

    def test_antecedent_table_is_the_one_of_the_pipeline(self):
        self.assertEqual(self.out['table'], self.out['pipelineTable'])
        self.assertEqual(self.out['table'], expedient_antecedents(self.passos))

    def test_antecedent_fields_of_every_module_are_the_ones_the_engine_accepts(self):
        # El mecanisme és el mateix per a tots els mòduls amb antecedents; el revisor només l’ofereix per a M06.
        for target, needs in self.out['table'].items():
            entrada = self.passos[target]['entrada']
            with self.subTest(modul=target):
                found = self.out['fields'][target]
                self.assertEqual(found['camps'], {clau: entrada[clau] for clau in found['camps']})
                self.assertEqual(
                    set(found['camps']), {'entrada_' + modul.lower() for modul in needs} | set(needs.values())
                )
                self.assertEqual(
                    {modul: resultat['estat'] for modul, resultat in found['resultats'].items()},
                    {modul: self.passos[modul]['resultat']['estat'] for modul in needs},
                )
        self.assertIn('no incorpora antecedents', self.out['fields']['M05']['error'])
        self.assertIn('no incorpora antecedents', self.out['fields']['M06 sense fitxers']['error'])

    def test_result_must_belong_to_the_entry(self):
        pairs = self.out['pairs']
        m05_pas = self.passos['M05']
        for name in ['ok', 'intercanviats']:
            with self.subTest(cas=name):
                self.assertEqual(pairs[name]['entrada'], m05_pas['entrada'])
                self.assertEqual(pairs[name]['empremta'], digest(m05_pas['resultat']))
        expected = {
            'una altra entrada': 'no correspon a aquesta entrada de M05',
            'un altre mòdul': 'és del mòdul M06, no de M05',
            'dos resultats': 'Els dos fitxers són resultats',
            'cap resultat': 'Cap dels dos fitxers és un resultat.json',
            'llista': 'no conté un objecte JSON',
            'nombres': 'conté nombres que el navegador no pot tornar a escriure',
        }
        for name, message in expected.items():
            with self.subTest(cas=name):
                self.assertIn(message, pairs[name].get('error', ''))


def expedient_antecedents(passos):
    """Antecedents i camps d’empremta que porta cada entrada de l’expedient de demostració, acceptada pel motor."""
    table = {}
    for modul, pas in passos.items():
        incorporats = sorted(clau[len('entrada_') :].upper() for clau in pas['entrada'] if clau.startswith('entrada_m'))
        if incorporats:
            camps = {}
            for anterior in incorporats:
                empremta = digest(passos[anterior]['resultat'])
                camps[anterior] = [
                    clau
                    for clau, valor in pas['entrada'].items()
                    if valor == empremta and not clau.startswith('entrada_')
                ]
            assert all(len(found) == 1 for found in camps.values()), camps
            table[modul] = {anterior: found[0] for anterior, found in camps.items()}
    return table


class RevisorM06Tests(unittest.TestCase):
    """Formulari → revisor → M05 (línia d’ordres) → revisor → M06 (línia d’ordres), amb els botons de la pàgina."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        folder = Path(cls.tmp.name)
        cls.first = node(REVISOR, {})
        entrada = folder / cls.first['m05']['name']
        entrada.write_text(cls.first['m05']['text'], encoding='utf-8')
        cls.m05_run = cli(entrada, '--modul', 'M05', '--sortida', folder / 'M05')
        if cls.m05_run.returncode:
            raise AssertionError(cls.m05_run.stderr)
        cls.m05_entry = json.loads(cls.first['m05']['text'])
        resultat = (folder / 'M05/resultat.json').read_text(encoding='utf-8')
        cls.m05_result = json.loads(resultat)
        # Un resultat d’una altra entrada, un resultat d’un altre mòdul i un M05 que queda pendent.
        altre, _ = evaluate_module(
            'M05', json.loads((ROOT / 'exemples/M05/diagnostic-sintetic.json').read_text(encoding='utf-8'))
        )
        pendent = json.loads(cls.first['m05']['text'])
        pendent['fets']['finalitat_mdr'] = {'valor': None, 'estat': 'desconegut'}
        cls.pendent_result, _ = evaluate_module('M05', pendent)
        cls.out = node(
            REVISOR,
            {
                'entrada': cls.first['m05']['text'],
                'resultat': resultat,
                'copiaEntrada': (folder / 'M05/entrada.json').read_text(encoding='utf-8'),
                'altreResultat': text_of(altre),
                'resultatM06': (ROOT / 'sortides/M06/demo-diagnostic-III-v0.2.0/resultat.json').read_text(
                    encoding='utf-8'
                ),
                'entradaPendent': text_of(pendent),
                'resultatPendent': text_of(cls.pendent_result),
            },
        )

    def entry(self, name):
        exported = self.out[name]
        self.assertIn('text', exported, exported.get('message'))
        return json.loads(exported['text'])

    def test_m06_cannot_be_exported_before_the_antecedent_is_attached(self):
        self.assertEqual(self.first['expedient'], 'EXP-SINTETIC-CEDIAL-2026-001')
        self.assertIn('munta primer l’entrada', self.first['withoutSession'])

    def test_entry_built_from_the_form_session_is_resolved_by_the_command_line(self):
        self.assertTrue(self.out['sameM05'])
        self.assertTrue(
            self.out['keptMessage'].startswith('Entrada M06 preparada per a l’expedient EXP-SINTETIC-CEDIAL-2026-001.'),
            self.out['keptMessage'],
        )
        fingerprint = self.m05_run.stdout.splitlines()[1].rsplit(' ', 1)[1]
        self.assertIn(fingerprint, self.out['keptMessage'])
        entry = self.entry('kept')
        self.assertEqual(self.out['kept']['name'], 'EXP-SINTETIC-CEDIAL-2026-001-M06-entrada.json')
        self.assertEqual(set(entry), M06_KEYS)
        self.assertEqual(entry['expedient'], self.out['keptExpedient'])
        self.assertEqual(entry['entrada_m05'], self.m05_entry)
        self.assertEqual(entry['resultat_m05_sha256'], fingerprint)
        self.assertEqual(entry['resultat_m05_sha256'], digest(self.m05_result))
        self.assertEqual(entry['unitat'], self.m05_entry['unitat'])
        self.assertEqual(set(entry['fets']), M06_FACTS)
        self.assertEqual(set(entry['cribratge']['MDR']), set(m06.SCREEN['MDR']))
        # La comparació d’identitat de M06-Q01 és el fet «mateixa_unitat» del motor, amb la revisió de la fila.
        self.assertEqual(
            entry['fets']['mateixa_unitat'],
            {
                'valor': True,
                'estat': 'verificat',
                'evidencies': ['E01'],
                'revisor': 'REVISOR-PROVA',
                'data_revisio': '2026-12-04',
                'justificacio': 'Contrastat amb la documentació.',
            },
        )
        folder = Path(self.tmp.name)
        path = folder / self.out['kept']['name']
        path.write_text(self.out['kept']['text'], encoding='utf-8')
        run = cli(path, '--modul', 'M06', '--sortida', folder / 'M06')
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertTrue(run.stdout.startswith('resolt: IIa / MDR.'), run.stdout)
        written = json.loads((folder / 'M06/resultat.json').read_text(encoding='utf-8'))
        self.assertEqual(written['resultat_m05'], self.m05_result)

    def test_form_session_keeps_declarations_and_reviews(self):
        self.assertIn('S’han conservat els fets i les declaracions', self.out['keptMessage'])
        self.assertEqual(self.out['keptDeclaration'], {'M06-Q02': 'independent'})
        self.assertEqual(self.out['keptM05Fact'], 'verificat')
        self.assertTrue(self.out['exportMessage'].startswith('Entrada M06 exportada'), self.out['exportMessage'])

    def test_entry_built_from_the_two_files_alone_is_accepted(self):
        self.assertIn('Entrada M06 preparada per a l’expedient EXP-NET.', self.out['cleanMessage'])
        self.assertNotIn('conservat', self.out['cleanMessage'])
        self.assertEqual(
            set(self.out['cleanFacts']),
            M06_FACTS - {'mateixa_unitat'} | {'unitat', 'dispositiu_controlat', 'classe_previa', 'cribratge_mdr'},
        )
        self.assertEqual(self.out['cleanEvidence'], self.m05_entry['evidencies'])
        # Sense cap revisió, l’entrada ja compleix el contracte: el motor la deixa pendent, no la rebutja.
        untouched = self.entry('untouched')
        self.assertEqual(untouched['data_avaluacio'], self.m05_entry['data_avaluacio'])
        self.assertEqual(m06.evaluate(untouched)['estat'], 'pendent_informacio')
        clean = self.entry('clean')
        self.assertEqual(set(clean), M06_KEYS)
        self.assertEqual(clean['data_avaluacio'], '2026-12-05')
        result = m06.evaluate(clean)
        self.assertEqual((result['estat'], result['classe_proposada']), ('resolt', 'IIa'))
        self.assertEqual(self.entry('reloaded'), clean)
        self.assertEqual(self.entry('reexported'), clean)

    def test_identity_comparison_is_required_and_a_discrepancy_goes_to_expert_review(self):
        self.assertIn('tria «Coincident» o «Discrepància»', self.out['identityPending'])
        discrepant = self.entry('discrepant')
        self.assertEqual(discrepant['fets']['mateixa_unitat']['estat'], 'contradictori')
        self.assertIsNone(discrepant['fets']['mateixa_unitat']['valor'])
        self.assertEqual(m06.evaluate(discrepant)['estat'], 'revisio_experta')

    def test_files_that_do_not_belong_together_are_refused_and_the_session_is_kept(self):
        prefix = 'No s’ha muntat l’entrada M06: '
        expected = {
            'missingFiles': 'tria els dos fitxers',
            'missingExpedient': 'Indica l’identificador de l’expedient',
            'mismatch': 'El resultat no correspon a aquesta entrada de M05',
            'wrongModule': 'El resultat carregat és del mòdul M06, no de M05.',
            'twoResults': 'Els dos fitxers són resultats del motor',
            'noResult': 'Cap dels dos fitxers és un resultat.json del motor',
            'notJson': 'El fitxer del resultat de M05 no és un JSON vàlid',
            'unreadable': 'no s’ha pogut llegir entrada-m05.json',
        }
        for name, message in expected.items():
            with self.subTest(cas=name):
                self.assertTrue(self.out[name].startswith(prefix), self.out[name])
                self.assertIn(message, self.out[name])
        self.assertIn('Carrega l’entrada i el resultat.json de la mateixa execució', self.out['mismatch'])
        self.assertTrue(self.out['sessionKept'])

    def test_files_in_the_other_order_and_the_copy_written_by_the_engine_are_accepted(self):
        self.assertTrue(self.out['swapped'].startswith('Entrada M06 preparada'), self.out['swapped'])
        entry = self.entry('swappedEntry')
        self.assertEqual(entry['entrada_m05'], self.m05_entry)
        self.assertEqual(m06.evaluate(entry)['estat'], 'resolt')

    def test_unresolved_m05_result_is_attached_with_a_warning(self):
        self.assertEqual(self.pendent_result['estat'], 'pendent_informacio')
        self.assertIn('Atenció: l’estat del resultat M05 és «pendent_informacio»', self.out['pendingMessage'])
        self.assertNotIn('Atenció', self.out['keptMessage'])
        entry = self.entry('pending')
        self.assertEqual(entry['resultat_m05_sha256'], digest(self.pendent_result))
        self.assertEqual(m06.evaluate(entry)['estat'], 'pendent_informacio')

    def test_session_of_another_unit_is_replaced(self):
        self.assertIn('La sessió anterior era d’una altra unitat i s’ha substituït.', self.out['replacedMessage'])
        self.assertEqual(
            set(self.out['replacedFacts']),
            M06_FACTS - {'mateixa_unitat'} | {'unitat', 'dispositiu_controlat', 'classe_previa', 'cribratge_mdr'},
        )


if __name__ == '__main__':
    unittest.main()
