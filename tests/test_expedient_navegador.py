"""El circuit al navegador: formulari → revisor → motor → mòdul següent, sense fitxers ni línia d’ordres.

És el lloc que `portal/construeix.py` construeix per defecte: l’aplicació completa. Aquí es comprova que:

- sense el motor (`--sense-motor`), les eines publicades són les del repositori i res no apunta al motor; amb
  el motor, el formulari i el revisor reben una sola addició i el pont només fa servir el que les pàgines exposen;
- la sessió (`motor/expedient.js`) només accepta el resultat que correspon a l’entrada, incorpora a cada mòdul
  els antecedents que ha avaluat i marca el que queda desfasat;
- l’entrada de cada mòdul es desa abans d’avaluar-la, i amb les carpetes de l’expedient del servidor
  (`portal/serveix.py`) cada pàgina hi recull el que li cal i hi desa, fitxer a fitxer, el que produeix;
- les entrades que el pont avalua des del revisor són les que el revisor exportaria, amb les mateixes
  comprovacions, i la revisió desada a la sessió es recupera igual;
- el pont (`motor/pont.js`) passa el formulari al revisor, recupera la revisió i desa cada avaluació.

Que el motor del navegador doni, encadenant els mòduls, els resultats publicats es comprova amb l’intèrpret
real a `tests/test_motor_navegador.py`.
"""

import contextlib
import io
import json
import re
import tempfile
import unittest
from pathlib import Path

from motor_cedial.__main__ import evaluate_module, main, serialize
from portal import construeix, expedient_demo, obte_pyodide, serveix
from test_motor_navegador import FALS, arxiu_fals
from test_portal import barra_identitat
from test_revisor_antecedents import REVISOR, expedient_antecedents, node

ROOT = Path(__file__).resolve().parents[1]
MODULS = list(expedient_demo.MODULS)
# M19, la revisió de software comercial, no és a l’expedient sintètic: sense entrada, queda per avaluar (T-032).
FORA_DEL_SINTETIC = {'M19': 'a_punt'}
DIFERENT = 'es va avaluar amb un %s diferent del que hi ha ara a l’expedient'


def text(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


def demo():
    """L’expedient sintètic tal com l’escriu el motor, i cada entrada sense els antecedents que incorpora."""
    passos = {pas['modul']: pas for pas in expedient_demo.executa()}
    taula = expedient_antecedents(passos)
    pelades = {}
    for modul, pas in passos.items():
        fora = {'entrada_' + anterior.lower() for anterior in taula.get(modul, {})} | set(taula.get(modul, {}).values())
        pelades[modul] = json.dumps(
            {clau: valor for clau, valor in pas['entrada'].items() if clau not in fora}, ensure_ascii=False, indent=2
        )
    fitxers = [
        {
            'modul': modul,
            'entrada': serialize(pas['entrada']),
            'resultat': serialize(pas['resultat']),
            'informe': pas['informe'],
        }
        for modul, pas in passos.items()
    ]
    return fitxers, pelades, taula


def m19_natiu():
    """M19 amb un exemple de l’equip, tal com l’escriu i el signa la línia d’ordres (dades de firma sintètiques)."""
    entrada = text('exemples/M19/baix-risc.json')
    with tempfile.TemporaryDirectory() as tmp:
        carpeta, fitxer = Path(tmp) / 'M19', Path(tmp) / 'entrada.json'
        fitxer.write_text(entrada, encoding='utf-8')
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            assert main([str(fitxer), '--modul', 'M19', '--sortida', str(carpeta)]) == 0
        avaluat = {nom: (carpeta / nom).read_text(encoding='utf-8') for nom in ('resultat.json', 'dictamen.md')}
        with contextlib.redirect_stdout(io.StringIO()):
            assert (
                main(
                    [
                        '--signar-m19',
                        str(carpeta),
                        '--nom-signant=Persona Signant Sintètica',
                        '--carrec-signant=Responsable sintètic',
                        '--data-firma=2026-12-17',
                        '--firma=CONF-SINT-001',
                    ]
                )
                == 0
            )
        return {
            'entrada': entrada,
            'stdout': out.getvalue(),
            'resultat': avaluat['resultat.json'],
            'dictamen': avaluat['dictamen.md'],
            'signat': (carpeta / 'dictamen-signat.md').read_text(encoding='utf-8'),
            'signatura': (carpeta / 'signatura.json').read_text(encoding='utf-8'),
        }


def altre_m05():
    entrada = text('exemples/M05/diagnostic-sintetic.json')
    resultat, informe = evaluate_module('M05', json.loads(entrada))
    return {'entrada': entrada, 'resultat': serialize(resultat), 'informe': informe}


class LlocEnllacatTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        tmp = Path(cls.tmp.name)
        arxiu, lock = arxiu_fals(FALS)
        obte_pyodide.obte(tmp / 'interpret', lock, obre=lambda adreca: contextlib.closing(io.BytesIO(arxiu)))
        cls.sense, cls.amb = tmp / 'sense', tmp / 'amb'
        construeix.construeix(cls.sense, versio='prova', motor=False)
        construeix.construeix(cls.amb, versio='prova', motor=True, pyodide=tmp / 'interpret', lock_pyodide=lock)

    def test_without_the_engine_the_tools_are_the_repository_files_and_nothing_points_to_it(self):
        for rel in construeix.AFEGITS:
            with self.subTest(fitxer=rel):
                self.assertEqual((self.sense / rel).read_bytes(), (ROOT / rel).read_bytes())
        for path in self.sense.rglob('*'):
            if path.suffix in {'.html', '.js'}:
                with self.subTest(fitxer=path.name):
                    self.assertNotRegex(
                        path.read_text(encoding='utf-8'),
                        r'motor/(?:index\.html|expedient\.js|pont\.js|treballador\.mjs)',
                    )

    def test_with_the_engine_the_three_tools_get_one_addition_and_nothing_else(self):
        # T-020: el pipeline també rep el pont, per llegir el recorregut de l’expedient. P-005: la pàgina de
        # regles rep la sèrie de canvis de la correcció.
        self.assertEqual(
            sorted(construeix.AFEGITS),
            ['formulari/index.html', 'pipeline/index.html', 'regles/index.html', 'revisor/index.html'],
        )
        for rel, (davant, afegit) in construeix.AFEGITS.items():
            with self.subTest(fitxer=rel):
                original = (self.sense / rel).read_text(encoding='utf-8')
                enllacada = (self.amb / rel).read_text(encoding='utf-8')
                self.assertEqual(original.count(davant), 1)
                self.assertNotIn(afegit, original)
                self.assertEqual(enllacada, original.replace(davant, afegit + davant))
                # Tot el que l’addició enllaça és dins del lloc.
                destins = re.findall(r'(?:href|src)="([^"#]+)"', afegit)
                self.assertTrue(destins)
                for desti in destins:
                    resolt = (self.amb / rel).parent.joinpath(desti).resolve()
                    self.assertTrue(resolt.is_file() and self.amb.resolve() in resolt.parents, desti)
        for rel in ['formulari/index.html', 'pipeline/index.html', 'revisor/index.html']:
            with self.subTest(pont=rel):
                pagina = (self.amb / rel).read_text(encoding='utf-8')
                # El pont va al final, després dels scripts de la pàgina: en fa servir el que exposen.
                self.assertEqual(
                    re.findall(r'<script src="([^"]+)"', pagina)[-2:], ['../motor/expedient.js', '../motor/pont.js']
                )
                self.assertRegex(
                    pagina[pagina.index(construeix.PONT) + len(construeix.PONT) :], r'\A</body>\s*</html>\s*\Z'
                )
        # El revisor ja carrega les empremtes que la sessió necessita; el formulari no en calcula cap. El pipeline
        # les carrega amb el pont: sense elles no sabria quins mòduls avaluats són vigents.
        self.assertIn(
            '<script src="antecedents.js"></script>', (self.amb / 'revisor/index.html').read_text(encoding='utf-8')
        )
        self.assertEqual(
            re.findall(r'<script src="([^"]+)"', (self.amb / 'pipeline/index.html').read_text(encoding='utf-8')),
            ['../revisor/antecedents.js', '../dades/expedient.js', '../motor/expedient.js', '../motor/pont.js'],
        )
        # La portada de l’aplicació completa és la del repositori, tal qual: el circuit hi és al navegador.
        self.assertEqual((self.amb / 'index.html').read_bytes(), (ROOT / 'index.html').read_bytes())
        portada = (self.amb / 'index.html').read_text(encoding='utf-8')
        self.assertIn('<a class="button" href="motor/index.html">', portada)
        self.assertLess(
            portada.index('<strong>Regles pendents d’aprovació.</strong>'), portada.index('motor/index.html')
        )

    def test_every_page_of_the_complete_site_carries_the_logo_and_the_approval_label(self):
        pagines = sorted(
            path.relative_to(self.amb).as_posix() for path in self.amb.rglob('*.html') if 'paquet' not in path.parts
        )
        self.assertEqual(
            pagines,
            [
                'demo/index.html',
                'formulari/index.html',
                'index.html',
                'motor/index.html',
                'pipeline/index.html',
                'regles/index.html',
                'revisor/index.html',
            ],
        )
        for rel in pagines:
            with self.subTest(pagina=rel):
                pagina = (self.amb / rel).read_text(encoding='utf-8')
                self.assertEqual(barra_identitat(pagina, rel), [])
                self.assertIn(
                    '<link rel="stylesheet" href="%smarca/clinic.css">' % ('' if rel == 'index.html' else '../'), pagina
                )
        # La barra del circuit es posa sota la del logotip.
        pont = text('motor/pont.js')
        self.assertIn("const marca = $('clinic-barra');", pont)
        self.assertIn('marca ? marca.nextSibling : document.body.firstChild', pont)

    def test_a_page_without_its_insertion_point_stops_the_build(self):
        for rel, (davant, _) in construeix.AFEGITS.items():
            for cas, contingut in [('absent', b'<html></html>'), ('repetit', (davant + ' ' + davant).encode('utf-8'))]:
                with self.subTest(fitxer=rel, cas=cas), self.assertRaises(construeix.ErrorPortal):
                    construeix.amb_afegit(rel, contingut)

    def test_the_bridge_uses_only_what_the_pages_expose(self):
        pont, client = text('motor/pont.js'), text('motor/expedient.js')
        revisor, formulari, pipeline = (
            text('revisor/index.html'),
            text('formulari/index.html'),
            text('pipeline/index.html'),
        )
        contractes = (
            re.search(r'window\.CEDIAL_REVISOR_CONTRACT=\{(.*?)\};\n', revisor).group(1)
            + ','
            + re.search(r'window\.CEDIAL_FORMULARI_CONTRACT=\{(.*?)\};', formulari).group(1)
            + ','
        )
        cridats = set(re.findall(r'\bcontracte\.(\w+)\(', pont + client))
        self.assertEqual(
            cridats,
            {
                'snapshot',
                'build',
                'buildM05',
                'buildM06',
                'attachM05',
                'load',
                'loaded',
                'exportableM05',
                'isCommercial',
                'validateReviewed',
                'data',
                'answered',
            },
        )
        for nom in cridats:
            with self.subTest(funcio=nom):
                self.assertRegex(contractes, r'(?:^|,)%s[:,]' % nom)
        exposa = re.search(r'window\.CEDIAL_PIPELINE=\{([^}]*)\}', pipeline).group(1).split(',')
        self.assertEqual(set(re.findall(r'\bpipeline\.(\w+)\(', pont)), {'expedient'})
        self.assertIn('expedient', exposa)
        actors = re.search(r'window\.CEDIAL_ACTORS=\{([^}]*)\}', text('revisor/actors-rols.js')).group(1).split(',')
        self.assertLessEqual(set(re.findall(r'\bactors\.(\w+)\(', client)), set(actors))
        # Elements de les pàgines que el pont fa servir, a part dels que ell mateix crea.
        propis = set(re.findall(r"\bid: '(\w+)'", pont))
        demanats = set(re.findall(r"\$\('([\w-]+)'\)", pont)) - propis
        self.assertEqual(
            demanats,
            {
                'save-status',
                'summary',
                'antecedents',
                'antecedentStatus',
                'm06Expedient',
                'status',
                'clinic-barra',
                'save',
                'out',
                'clear',
                'ordres',
            },
        )
        for ident in demanats:
            with self.subTest(element=ident):
                self.assertRegex(revisor + formulari + pipeline, r'\bid="%s"' % ident)

    def test_the_form_hands_over_exactly_what_it_downloads(self):
        formulari, pont = text('formulari/index.html'), text('motor/pont.js')
        self.assertIn('new Blob([JSON.stringify(data(),null,2)]', formulari)
        self.assertIn('window.CEDIAL_FORMULARI_CONTRACT={data,load:loadExpedient,answered};', formulari)
        # El que el pont posa al formulari (el desat a l’expedient o el sintètic) entra com un fitxer importat.
        self.assertIn(
            'function loadExpedient(value) { const unmatched=applyData(value); clearTimeout(timer); persist(); return unmatched; }',
            formulari,
        )
        self.assertIn("const SINTETIC = '../exemples/formulari-peticionari-complet-sintetic.json';", pont)
        self.assertIn('exemples/formulari-peticionari-complet-sintetic.json', construeix.PUBLICAT)
        self.assertIn('sessio.posaFormulari(JSON.stringify(contracte.data(), null, 2));', pont)
        # I el revisor avalua el text que descarregaria: JSON.stringify(valor, null, 2).
        self.assertIn('new Blob([JSON.stringify(v,null,2)]', text('revisor/index.html'))
        self.assertIn('const fitxer = entrada => JSON.stringify(entrada, null, 2);', text('motor/expedient.js'))


SESSIO = r'''
const fs=require('fs'),vm=require('vm');
global.window={};
for(const rel of ['revisor/antecedents.js','motor/expedient.js'])vm.runInThisContext(fs.readFileSync(rel,'utf8'),{filename:rel});
const A=window.CEDIAL_ANTECEDENTS,E=window.CEDIAL_EXPEDIENT;
const input=JSON.parse(fs.readFileSync(0,'utf8'));
const magatzem=()=>{const dades=new Map();return {dades,getItem:k=>dades.has(k)?dades.get(k):null,
  setItem:(k,v)=>{dades.set(k,String(v))},removeItem:k=>{dades.delete(k)}}};
const intenta=fn=>{try{return {valor:fn()}}catch(error){return {error:error.message}}};
const estats=estat=>Object.fromEntries(Object.entries(E.vigencia(estat)).map(([m,v])=>[m,v.estat]));
const pas=modul=>input.passos.find(p=>p.modul===modul);
const tick=()=>new Promise(resol=>setImmediate(resol));
const out={};

(async()=>{
  // --- L’expedient, mòdul a mòdul: cada entrada rep els antecedents que hi ha a la sessió -------------------
  const caixa=magatzem(),sessio=E.obre(caixa);
  out.inicial=estats(sessio.estat());
  out.cadena=[];
  for(const p of input.passos){
    const abans=E.vigencia(sessio.estat())[p.modul].estat;
    const {text,incorporats}=E.incorpora(p.modul,input.pelades[p.modul],sessio.estat());
    sessio.anota(p.modul,{entrada:text,resultat:p.resultat,informe:p.informe,resum:'resum '+p.modul});
    out.cadena.push({modul:p.modul,abans,incorporats,igual:A.digest(text)===A.digest(p.entrada),intacte:text===input.pelades[p.modul]});
  }
  out.complet=estats(sessio.estat());
  out.identitat=E.identitats(sessio.estat());
  const plena=caixa.dades.get(E.CLAU);
  const copia=()=>{const nova=magatzem();nova.dades.set(E.CLAU,plena);return {caixa:nova,sessio:E.obre(nova)}};

  // --- Un antecedent que canvia o que es treu deixa desfasat el que en depèn ---------------------------------
  const canvi=copia().sessio;
  canvi.anota('M05',{...input.altre,resum:'un altre M05'});
  out.canviat=E.vigencia(canvi.estat());
  out.barrejat=E.identitats(canvi.estat());
  canvi.treu('M07');
  out.senseM07=E.vigencia(canvi.estat()).M07;
  const tret=copia().sessio;
  tret.treu('M09');
  out.senseM09=E.vigencia(tret.estat());

  // --- Només entra a la sessió el resultat del mòdul i de l’entrada que s’ha avaluat --------------------------
  const estricta=copia(),m05=pas('M05'),m06=pas('M06');
  const posa=(modul,valors)=>intenta(()=>estricta.sessio.anota(modul,{resum:'',...valors})).error||'acceptat';
  out.rebutjats={
    resultatDunaAltraEntrada:posa('M05',{...m05,resultat:input.altre.resultat}),
    resultatDunAltreModul:posa('M05',{...m05,resultat:m06.resultat}),
    entradaDunAltreModul:posa('M06',m05),
    senseInforme:posa('M05',{entrada:m05.entrada,resultat:m05.resultat}),
    resultatIllegible:posa('M05',{...m05,resultat:'{'}),
    modulDesconegut:posa('M99',m05),
    correcte:posa('M05',m05),
  };
  out.sessioIntacta=JSON.stringify(E.vigencia(estricta.sessio.estat()))===JSON.stringify(E.vigencia(JSON.parse(plena)));

  // --- Incorporar antecedents: només amb tot el que cal, i sense alterar l’entrada ----------------------------
  const buida=E.obre(magatzem()),completa=copia().sessio.estat();
  out.incorpora={
    falten:intenta(()=>E.incorpora('M11',input.pelades.M11,buida.estat())).error,
    noObjecte:intenta(()=>E.incorpora('M06','[1, 2]',completa)).error,
    noJson:intenta(()=>E.incorpora('M06','{"a":',completa)).error,
    decimal:intenta(()=>E.incorpora('M06',input.pelades.M06.replace('{','{"pes": 1.0,'),completa)).error,
    senseAntecedents:E.incorpora('M05','això no és JSON',buida.estat()),
    substitueix:(()=>{const vella=JSON.parse(input.pelades.M06);vella.entrada_m05={x:1};vella.resultat_m05_sha256='0'.repeat(64);
      return A.digest(E.incorpora('M06',JSON.stringify(vella),completa).text)===A.digest(m06.entrada)})(),
  };

  // --- Desar en un fitxer: hi van les entrades; en carregar-lo, els resultats es tornen a calcular ------------
  const desat=E.exporta(completa),llegit=E.llegeixDesat(desat),format=JSON.parse(desat).format;
  const refusa=valor=>intenta(()=>E.llegeixDesat(typeof valor==='string'?valor:JSON.stringify(valor))).error||'acceptat';
  out.desat={moduls:llegit.map(p=>p.modul),format,claus:[...new Set(Object.values(JSON.parse(desat).moduls).flatMap(Object.keys))].sort(),
    iguals:llegit.every(p=>p.entrada===completa.moduls[p.modul].entrada&&p.resultat===completa.moduls[p.modul].resultat),
    desordenat:E.llegeixDesat(JSON.stringify({format,moduls:{M06:{entrada:'{}'},M05:{entrada:'{}'}}})).map(p=>p.modul),
    rebutjats:{noJson:refusa('{'),altreFormat:refusa({format:'una-altra-cosa',moduls:{M05:{entrada:'{}'}}}),sessio:refusa(plena),
      buit:refusa({format,moduls:{}}),senseEntrada:refusa({format,moduls:{M05:{resultat:'{}'}}}),llista:refusa([1])}};

  // --- El que hi ha desat al navegador pot ser qualsevol cosa: només se’n conserva el que té la forma ---------
  const bruta=magatzem(),llegeix=text=>{bruta.dades.set(E.CLAU,text);return E.obre(bruta).estat()};
  const bo={entrada:'{}',resultat:'{}',informe:'',resum:''};
  out.brut={noJson:llegeix('{'),altreFormat:llegeix(JSON.stringify({format:'x',moduls:{M05:bo}})),nul:llegeix('null'),
    parcial:llegeix('{"format":"cedial-expedient-sessio-1.0","formulari":7,"formulari_nou":true,"revisio":"{}","moduls":{"M05":{"entrada":1},"M06":'
      +JSON.stringify(bo)+',"M99":'+JSON.stringify(bo)+',"__proto__":{"M07":'+JSON.stringify(bo)+'}}}')};
  out.prototip=({}).M07===undefined;

  // --- Formulari i revisió -------------------------------------------------------------------------------------
  const marques=E.obre(magatzem()),marca=()=>{const e=marques.estat();return [e.formulari,e.formulari_nou,e.revisio]};
  out.marques=[marca()];
  marques.posaFormulari('{"a":1}');out.marques.push(marca());
  marques.formulariCarregat();marques.posaRevisio('{"b":2}');out.marques.push(marca());
  marques.posaFormulari('{"a":3}');out.marques.push(marca());
  marques.posaRevisio(null);marques.buida();out.marques.push(marca());

  // --- Sense sessionStorage, la sessió es queda a la memòria de la pàgina ---------------------------------------
  Object.defineProperty(window,'sessionStorage',{get(){throw Error('desactivat')},configurable:true});
  const memoria=E.sessio();memoria.posaFormulari('{"a":1}');
  out.senseMagatzem={persistent:memoria.persistent,formulari:memoria.estat().formulari};
  out.llocs=[memoria.lloc];
  const real=magatzem();
  Object.defineProperty(window,'sessionStorage',{value:real,configurable:true});
  const persistent=E.sessio();persistent.posaFormulari('{"a":1}');
  out.ambMagatzem={persistent:persistent.persistent,claus:[...real.dades.keys()],altra:E.sessio().estat().formulari};
  out.llocs.push(persistent.lloc,await persistent.desat().then(()=>'desat'),typeof persistent.escolta(()=>{}));
  const ple={getItem:()=>null,setItem:(clau)=>{if(clau===E.CLAU)throw Error('QuotaExceededError')},removeItem:()=>{}};
  out.ple=intenta(()=>E.obre(ple).posaFormulari('x')).error;

  // --- L’entrada desada d’un mòdul espera l’avaluació; avaluar-lo o treure’l la treu de pendents -----------------
  const pend=E.obre(magatzem()),vist=()=>{const e=pend.estat();return [Object.keys(e.moduls),Object.keys(e.pendents)]};
  out.pendents=[vist()];
  pend.posaEntrada('M05',m05.entrada);
  out.pendents.push(vist(),pend.estat().pendents.M05===m05.entrada,[E.vigencia(pend.estat()).M05.estat,E.vigencia(pend.estat()).M06.estat]);
  pend.anota('M05',{...m05,resum:'r'});out.pendents.push(vist());
  pend.posaEntrada('M05','{"una":"altra"}');out.pendents.push(vist());
  pend.treu('M05');out.pendents.push(vist());
  out.pendentDesconegut=intenta(()=>pend.posaEntrada('M99','{}')).error;
  out.brutPendents=llegeix(JSON.stringify({format:'cedial-expedient-sessio-1.0',moduls:{M06:bo},pendents:{M05:'{}',M06:'x',M07:7,M99:'{}'}})).pendents;

  // --- Les carpetes del servidor: l’estat és el que hi ha a les carpetes, i cada canvi s’hi envia fitxer a fitxer -
  const carpetaDe=p=>({'entrada.json':p.entrada,'resultat.json':p.resultat,'informe.md':p.informe,'resum.txt':'resum '+p.modul});
  const m07=pas('M07'),m08=pas('M08');
  const carpetes={formulari:{'formulari.json':'{"f":1}','pendent-de-revisio.txt':'avís'},revisio:{'revisio.json':'{"r":1}'},
    M05:carpetaDe(m05),M06:{'entrada.json':m06.entrada},M07:{...carpetaDe(m07),'resultat.json':m08.resultat},
    M08:{'resultat.json':m08.resultat},M09:{'entrada.json':7},M99:carpetaDe(m05)};
  const enviats=[];let noDesa='cap';
  const envia=async(ruta,text)=>{enviats.push(text===null?'treu '+ruta:'desa '+ruta);if(ruta===noDesa)throw Error('no s’ha desat '+ruta)};
  const servidor=E.compartit({carpetes},envia),comu=E.obre(servidor.magatzem);
  const fets=async canvi=>{const des=enviats.length;canvi();const fi=await servidor.desat().then(()=>'desat',e=>e.message);return [...enviats.slice(des),fi]};
  const rebut=comu.estat();
  out.carpetes={rebut:{formulari:rebut.formulari,nou:rebut.formulari_nou,revisio:rebut.revisio,moduls:Object.keys(rebut.moduls),pendents:Object.keys(rebut.pendents),
      resum:rebut.moduls.M05.resum,m07:rebut.pendents.M07===m07.entrada}};
  out.carpetes.igual=await fets(()=>comu.posaFormulari('{"f":1}'));
  out.carpetes.carregat=await fets(()=>comu.formulariCarregat());
  out.carpetes.revisio=await fets(()=>comu.posaRevisio('{"r":2}'));
  out.carpetes.avaluat=await fets(()=>comu.anota('M06',{...m06,resum:'resum M06'}));
  out.carpetes.pujada=await fets(()=>comu.posaEntrada('M05','{"nova":1}'));
  out.carpetes.tret=await fets(()=>comu.treu('M07'));
  out.carpetes.sobrer=await fets(()=>comu.posaEntrada('M08','{}'));
  noDesa='M10/entrada.json';
  const avisats=[];servidor.escolta(e=>avisats.push(e.message));
  out.carpetes.fallada=await fets(()=>{comu.posaEntrada('M10','{}');comu.posaEntrada('M11','{}')});
  out.carpetes.despres=[avisats,Object.keys(comu.estat().pendents),await servidor.desat().then(()=>'desat',e=>e.message)];
  out.carpetes.ultim=await (async()=>{const un=E.compartit({carpetes:{revisio:{'revisio.json':'{"r":1}'}}},envia),des=enviats.length;
    E.obre(un.magatzem).posaRevisio(null);await un.desat();return enviats.slice(des)})();
  out.carpetes.buidat=await fets(()=>servidor.buida());
  out.carpetes.buit=[Object.keys(comu.estat().pendents),comu.estat().formulari,await fets(()=>servidor.buida())];
  // La pàgina del formulari no carrega les empremtes: no pot comprovar cap resultat, i tampoc no en fa servir cap.
  const empremtes=window.CEDIAL_ANTECEDENTS;delete window.CEDIAL_ANTECEDENTS;
  const senseEmpremtes=E.compartit({carpetes},envia);
  out.carpetes.senseEmpremtes=Object.keys(JSON.parse(senseEmpremtes.magatzem.getItem(E.CLAU)).moduls);
  out.carpetes.noToca=await (async()=>{const des=enviats.length;E.obre(senseEmpremtes.magatzem).posaFormulari('{"f":9}');await senseEmpremtes.desat();return enviats.slice(des)})();
  window.CEDIAL_ANTECEDENTS=empremtes;

  // --- Amb les carpetes rebudes, la sessió és al servidor: hi desa amb PUT i en treu amb DELETE ------------------
  const peticions=[],sortides={};let resposta={ok:true,status:200,text:async()=>'desat\n'};
  window.fetch=async(adreca,opcions)=>{peticions.push([opcions.method,adreca,typeof opcions.body==='string'?opcions.body.length:null,opcions.keepalive,opcions.credentials]);
    if(resposta instanceof Error)throw resposta;return resposta};
  window.addEventListener=(tipus,oient)=>{sortides[tipus]=oient};
  window.CEDIAL_DADES={format:'cedial-carpetes-1.0',limit:1048576,carpetes:{formulari:{'formulari.json':'{"a":0}'},revisio:{}}};
  const remota=E.sessio(),motiu=()=>remota.desat().then(()=>'desat',e=>e.message);
  out.servidor={lloc:remota.lloc,persistent:remota.persistent,limit:remota.limit,rebut:remota.estat().formulari,adreca:E.adreca('M05','informe')};
  remota.posaRevisio('{"r":1}');await remota.desat();
  // En sortir de la pàgina, el navegador ha d’acabar d’enviar el que és petit; una revisió llarga no ho admet.
  sortides.pagehide();remota.posaRevisio('x'.repeat(30000));remota.posaRevisio('curta');await remota.desat();
  sortides.pageshow();remota.buida();await remota.desat();
  out.servidor.peticions=[...peticions];
  resposta={ok:false,status:413,text:async()=>'El fitxer és massa gran: el límit és de 1024 kB.\n'};
  remota.posaRevisio('{"r":2}');out.servidor.refusat=await motiu();
  resposta={ok:false,status:500,text:async()=>''};
  remota.posaRevisio('{"r":3}');out.servidor.senseMotiu=await motiu();
  resposta=Error('xarxa');
  remota.posaRevisio(null);out.servidor.tret=await motiu();
  remota.posaFormulari('{"a":1}');await motiu();remota.buida();out.servidor.caigut=await motiu();
  out.servidor.continua=[remota.estat().formulari,await motiu()];
  window.CEDIAL_DADES={format:'una-altra-cosa',carpetes:{}};
  out.servidor.altreFormat=E.sessio().lloc;
  delete window.CEDIAL_DADES;
  out.servidor.sense=E.sessio().lloc;
  delete window.fetch;delete window.addEventListener;

  // --- El client del motor: un fil, una avaluació cada vegada, i un fil nou després d’un error ----------------
  const fils=[],avisos=[];
  const crea=url=>{const fil={url,rebuts:[],acabat:false,postMessage(m){this.rebuts.push(m)},terminate(){this.acabat=true}};fils.push(fil);return fil};
  const motor=E.client('treballador.mjs',crea);
  motor.escolta(m=>avisos.push(m.tipus));
  const entrada=E.bytes('{"a": 1}');
  const primera=motor.avalua('M05',entrada);await tick();
  fils[0].onmessage({data:{tipus:'progres',fase:'interpret'}});
  fils[0].onmessage({data:{tipus:'a_punt',python:'3.14.2'}});await tick();
  const enviat=fils[0].rebuts.map(m=>[m.tipus,m.id,m.modul,m.refresca]);
  const segonaAlhora=await motor.avalua('M06',entrada).then(()=>'acceptada',error=>error.message);
  fils[0].onmessage({data:{tipus:'resultat',id:99,codi:0}});
  fils[0].onmessage({data:{tipus:'resultat',id:1,codi:2,stdout:'',stderr:'No s’ha completat l’avaluació: prova.\n',fitxers:{}}});
  const rebuig=await E.avalua({avalua:async()=>primera},'M05',entrada);
  const aturada=motor.avalua('M05',entrada);await tick();
  fils[0].onmessage({data:{tipus:'error',missatge:'pum'}});
  const error=await aturada.then(()=>'acceptada',e=>e.message);
  const tercera=motor.avalua('M05',entrada);await tick();
  fils[1].onmessage({data:{tipus:'a_punt'}});await tick();
  fils[1].onmessage({data:{tipus:'resultat',id:fils[1].rebuts[1].id,codi:0,stdout:'resolt: a / b. Prototip no aprovat.\nEmpremta del resultat (sha256): abc\n',stderr:'',
    fitxers:{'resultat.json':new Uint8Array(E.bytes('{"r": "é"}')),'informe.md':new Uint8Array(E.bytes('# Informe\n')),'entrada.json':new Uint8Array(entrada)}}});
  const acceptat=await E.avalua({avalua:async()=>tercera},'M05',entrada);
  const recarrega=motor.prepara(true);await tick();
  fils[2].onerror({message:'no es pot llegir'});
  out.client={url:fils[0].url,enviat,segonaAlhora,rebuig:{acceptat:rebuig.acceptat,pas:rebuig.pas,missatge:rebuig.missatge},error,
    primerFilAcabat:fils[0].acabat,segonFil:fils[1].rebuts.map(m=>m.tipus),acceptat:{acceptat:acceptat.acceptat,pas:acceptat.pas,empremta:acceptat.empremta},
    recarrega:await recarrega.then(()=>'a punt',e=>e.message),segonFilAcabat:fils[1].acabat,tercerFil:fils[2].rebuts.map(m=>[m.tipus,m.refresca]),avisos};

  // --- Sense servidor (file://) el motor no es pot carregar: el missatge diu què cal fer -------------------------
  const falla=()=>{throw Error('SecurityError')},prova=async crea=>E.client('treballador.mjs',crea).prepara(false).then(()=>'a punt',e=>e.message);
  const servit=await prova(falla);
  window.location={protocol:'file:'};
  const fitxer=await prova(falla),filMut=[];
  const tard=E.client('treballador.mjs',url=>{const fil={postMessage(){},terminate(){}};filMut.push(fil);return fil}).prepara(false);
  filMut[0].onerror({message:'Script error.'});
  out.senseServidor={servit,fitxer,tard:await tard.then(()=>'a punt',e=>e.message)};
  delete window.location;
})().then(()=>process.stdout.write(JSON.stringify(out)),error=>{console.error(error);process.exit(1)});
'''


class ExpedientSessioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.passos, cls.pelades, cls.taula = demo()
        cls.out = node(SESSIO, {'passos': cls.passos, 'pelades': cls.pelades, 'altre': altre_m05()})

    def test_each_entry_gets_the_antecedents_evaluated_in_the_session(self):
        self.assertEqual(
            self.out['inicial'],
            {**{modul: 'falten' if modul in self.taula else 'a_punt' for modul in MODULS}, **FORA_DEL_SINTETIC},
        )
        self.assertEqual([pas['modul'] for pas in self.out['cadena']], MODULS)
        for pas in self.out['cadena']:
            with self.subTest(modul=pas['modul']):
                # En arribar-hi ja no li falta res, i el que la pàgina munta és l’entrada de l’expedient.
                self.assertEqual(pas['abans'], 'a_punt')
                self.assertEqual(pas['incorporats'], list(self.taula.get(pas['modul'], {})))
                self.assertTrue(pas['igual'])
                self.assertEqual(pas['intacte'], pas['modul'] not in self.taula)
        self.assertEqual(self.out['complet'], {**dict.fromkeys(MODULS, 'avaluat'), **FORA_DEL_SINTETIC})
        self.assertEqual(
            self.out['identitat'], {'expedients': [expedient_demo.EXPEDIENT], 'unitats': [expedient_demo.UNITAT['id']]}
        )

    def test_what_was_evaluated_with_another_antecedent_is_marked_out_of_date(self):
        canviat = {modul: valor for modul, valor in self.out['canviat'].items() if valor['estat'] != 'avaluat'}
        self.assertEqual(
            canviat,
            {
                'M06': {'estat': 'desfasat', 'motius': [DIFERENT % 'M05']},
                'M07': {'estat': 'desfasat', 'motius': ['M06 està desfasat']},
                'M11': {'estat': 'desfasat', 'motius': ['M07 està desfasat']},
                'M19': {'estat': 'a_punt'},
            },
        )
        self.assertEqual(len(self.out['barrejat']['unitats']), 2)
        # Un mòdul que no hi és i té l’antecedent desfasat no es pot avaluar encara.
        self.assertEqual(self.out['senseM07'], {'estat': 'falten', 'antecedents': ['M06']})
        sense_m09 = {modul: valor for modul, valor in self.out['senseM09'].items() if valor['estat'] != 'avaluat'}
        self.assertEqual(
            sense_m09,
            {
                'M09': {'estat': 'a_punt'},
                'M10': {'estat': 'desfasat', 'motius': ['M09 no és a l’expedient']},
                'M11': {'estat': 'desfasat', 'motius': ['M09 no és a l’expedient', 'M10 està desfasat']},
                'M12': {'estat': 'desfasat', 'motius': ['M09 no és a l’expedient', 'M10 està desfasat']},
                'M13': {'estat': 'desfasat', 'motius': ['M09 no és a l’expedient', 'M10 està desfasat']},
                'M19': {'estat': 'a_punt'},
            },
        )

    def test_only_the_result_of_the_evaluated_entry_enters_the_session(self):
        rebutjats = self.out['rebutjats']
        self.assertEqual(rebutjats.pop('correcte'), 'acceptat')
        for cas in ['resultatDunaAltraEntrada', 'resultatDunAltreModul', 'entradaDunAltreModul']:
            self.assertIn('no correspon a l’entrada', rebutjats.pop(cas), cas)
        self.assertIn('Falten', rebutjats.pop('senseInforme'))
        self.assertIn('no es poden llegir', rebutjats.pop('resultatIllegible'))
        self.assertEqual(rebutjats, {'modulDesconegut': 'Mòdul desconegut: M99.'})
        self.assertTrue(self.out['sessioIntacta'])

    def test_antecedents_are_embedded_only_when_complete_and_without_altering_the_entry(self):
        incorpora = self.out['incorpora']
        self.assertEqual(
            incorpora['falten'], 'A l’expedient de la sessió hi falta M07, M09 i M10: cal avaluar-lo abans que M11.'
        )
        self.assertEqual(incorpora['noObjecte'], 'L’entrada de M06 no conté un objecte JSON.')
        self.assertTrue(incorpora['noJson'].startswith('L’entrada de M06 no és un JSON vàlid'), incorpora['noJson'])
        self.assertIn('nombres que el navegador no pot tornar a escriure', incorpora['decimal'])
        # Un mòdul sense antecedents rep el fitxer tal com és, fins i tot si el motor l’ha de rebutjar.
        self.assertEqual(incorpora['senseAntecedents'], {'text': 'això no és JSON', 'incorporats': []})
        # Els antecedents que portés el fitxer se substitueixen pels de la sessió.
        self.assertTrue(incorpora['substitueix'])

    def test_a_saved_file_carries_the_entries_and_no_result_is_taken_from_it(self):
        desat = self.out['desat']
        self.assertEqual(
            (desat['moduls'], desat['format'], desat['claus']),
            (MODULS, 'cedial-expedient-desat-1.0', ['entrada', 'resultat']),
        )
        self.assertTrue(desat['iguals'])
        self.assertEqual(desat['desordenat'], ['M05', 'M06'])
        self.assertNotIn('acceptat', desat['rebutjats'].values())
        # Qui carrega el fitxer torna a avaluar cada entrada: la pàgina no té cap altra manera d’anotar un mòdul.
        pagina = text('motor/index.html')
        self.assertEqual(len(re.findall(r'sessio\.anota\(', pagina + text('motor/pont.js'))), 3)
        for crida in re.findall(r'sessio\.anota\(([^)]*)\)', pagina + text('motor/pont.js')):
            self.assertRegex(crida, r'^\w+(?:\.modul)?, avaluacio\.pas$')

    def test_whatever_is_stored_in_the_browser_only_well_formed_parts_are_kept(self):
        buit = {
            'format': 'cedial-expedient-sessio-1.0',
            'formulari': None,
            'formulari_nou': False,
            'revisio': None,
            'moduls': {},
            'pendents': {},
        }
        brut = self.out['brut']
        self.assertEqual((brut['noJson'], brut['altreFormat'], brut['nul']), (buit, buit, buit))
        self.assertEqual(
            brut['parcial'],
            {
                **buit,
                'revisio': '{}',
                'moduls': {'M06': {'entrada': '{}', 'resultat': '{}', 'informe': '', 'resum': ''}},
            },
        )
        self.assertTrue(self.out['prototip'])

    def test_a_stored_entry_waits_to_be_evaluated(self):
        buit, pendent, avaluat = [[], []], [[], ['M05']], [['M05'], []]
        # Desada, encara no és avaluada: el mòdul es pot avaluar i el que en depèn encara no.
        self.assertEqual(self.out['pendents'], [buit, pendent, True, ['a_punt', 'falten'], avaluat, pendent, buit])
        self.assertEqual(self.out['pendentDesconegut'], 'Mòdul desconegut: M99.')
        # Del que hi ha desat, una entrada pendent només es conserva si és text i el mòdul no està avaluat.
        self.assertEqual(self.out['brutPendents'], {'M05': '{}'})

    def test_the_server_folders_give_the_state_and_get_every_change_file_by_file(self):
        carpetes = self.out['carpetes']
        # Avaluat: tots els fitxers i el resultat de la seva entrada. Amb un resultat d’una altra entrada (M07),
        # la carpeta només aporta l’entrada. Sense entrada (M08), amb un fitxer que no és text (M09) o fora de la
        # llista (M99), res.
        self.assertEqual(
            carpetes['rebut'],
            {
                'formulari': '{"f":1}',
                'nou': True,
                'revisio': '{"r":1}',
                'moduls': ['M05'],
                'pendents': ['M06', 'M07'],
                'resum': 'resum M05',
                'm07': True,
            },
        )
        # Només s’envia el que canvia.
        self.assertEqual(carpetes['igual'], ['desat'])
        self.assertEqual(carpetes['carregat'], ['treu formulari/pendent-de-revisio.txt', 'desat'])
        self.assertEqual(carpetes['revisio'], ['desa revisio/revisio.json', 'desat'])
        # L’entrada de M06 ja hi era: en avaluar-lo s’hi afegeix el que ha escrit el motor.
        self.assertEqual(
            carpetes['avaluat'], ['desa M06/resultat.json', 'desa M06/informe.md', 'desa M06/resum.txt', 'desat']
        )
        # Una entrada nova en un mòdul avaluat en treu el resultat: era d’una altra entrada.
        self.assertEqual(
            carpetes['pujada'],
            ['treu M05/resultat.json', 'treu M05/informe.md', 'treu M05/resum.txt', 'desa M05/entrada.json', 'desat'],
        )
        # El que sobrava en una carpeta es treu quan la pàgina hi canvia alguna cosa, i no abans.
        self.assertEqual(
            carpetes['tret'],
            ['treu M07/entrada.json', 'treu M07/resultat.json', 'treu M07/informe.md', 'treu M07/resum.txt', 'desat'],
        )
        self.assertEqual(carpetes['sobrer'], ['treu M08/resultat.json', 'desa M08/entrada.json', 'desat'])
        # Un fitxer que no es desa no atura els següents; la pàgina se n’assabenta, un sol cop.
        self.assertEqual(
            carpetes['fallada'], ['desa M10/entrada.json', 'desa M11/entrada.json', 'no s’ha desat M10/entrada.json']
        )
        self.assertEqual(
            carpetes['despres'], [['no s’ha desat M10/entrada.json'], ['M05', 'M08', 'M10', 'M11'], 'desat']
        )
        # Treure l’últim que té la pàgina només en treu el fitxer: el que una altra pàgina hagi desat mentrestant
        # es queda. Buidar les carpetes és una sola petició, i es fa encara que aquesta pàgina no hi vegi res.
        self.assertEqual(carpetes['ultim'], ['treu revisio/revisio.json'])
        self.assertEqual((carpetes['buidat'], carpetes['buit']), (['treu ', 'desat'], [[], None, ['treu ', 'desat']]))
        # Sense les empremtes (la pàgina del formulari) els mòduls complets compten com a avaluats, i desar el
        # formulari no toca cap carpeta de mòdul.
        self.assertEqual(carpetes['senseEmpremtes'], ['M05', 'M07'])
        self.assertEqual(carpetes['noToca'], ['desa formulari/formulari.json'])

    def test_with_the_folders_the_session_is_on_the_server(self):
        servidor = self.out['servidor']
        self.assertEqual(
            {clau: servidor[clau] for clau in ['lloc', 'persistent', 'limit', 'rebut', 'adreca']},
            {
                'lloc': 'servidor',
                'persistent': True,
                'limit': 1048576,
                'rebut': '{"a":0}',
                'adreca': '../dades/M05/informe.md',
            },
        )
        revisio = '../dades/revisio/revisio.json'
        self.assertEqual(
            servidor['peticions'],
            [
                ['PUT', revisio, 7, False, 'same-origin'],
                # Mentre la pàgina es tanca: el que és petit ha d’arribar encara que el navegador la descarti.
                ['PUT', revisio, 30000, False, 'same-origin'],
                ['PUT', revisio, 5, True, 'same-origin'],
                ['DELETE', '../dades/', None, False, 'same-origin'],
            ],
        )
        self.assertEqual(
            servidor['refusat'],
            'No s’ha pogut desar revisio/revisio.json a les carpetes de l’expedient: '
            'El fitxer és massa gran: el límit és de 1024 kB.',
        )
        self.assertEqual(
            servidor['senseMotiu'],
            'No s’ha pogut desar revisio/revisio.json a les carpetes de l’expedient: el servidor ha respost 500.',
        )
        self.assertEqual(
            servidor['tret'],
            'No s’ha pogut treure revisio/revisio.json de les carpetes de l’expedient: el servidor no respon.',
        )
        self.assertEqual(
            servidor['caigut'], 'No s’han pogut buidar les carpetes de l’expedient: el servidor no respon.'
        )
        self.assertEqual(servidor['continua'], [None, 'desat'])
        # Sense el que escriu el servidor de l’aplicació, o amb una altra cosa, l’expedient es queda a la pestanya.
        self.assertEqual((servidor['altreFormat'], servidor['sense']), ('pestanya', 'pestanya'))
        self.assertEqual(self.out['llocs'], ['memoria', 'pestanya', 'desat', 'function'])
        # Les adreces i els noms de fitxer són els del servidor.
        client = text('motor/expedient.js')
        self.assertIn("const DADES = '../dades/';", client)
        self.assertIn("const CARPETES = '%s';" % serveix.FORMAT_CARPETES, client)
        self.assertEqual(serveix.ESTAT, '/' + construeix.CARPETES)
        for nom in {nom for noms in serveix.CARPETES.values() for nom in noms}:
            with self.subTest(fitxer=nom):
                self.assertIn("'%s'" % nom, client)
        self.assertEqual(serveix.MODULS, [*MODULS, 'M19'])

    def test_form_and_review_in_progress_travel_with_the_session(self):
        self.assertEqual(
            self.out['marques'],
            [
                [None, False, None],
                ['{"a":1}', True, None],
                ['{"a":1}', False, '{"b":2}'],
                ['{"a":3}', True, '{"b":2}'],
                [None, False, None],
            ],
        )
        self.assertEqual(self.out['senseMagatzem'], {'persistent': False, 'formulari': '{"a":1}'})
        self.assertEqual(
            self.out['ambMagatzem'], {'persistent': True, 'claus': ['cedial-expedient-sessio'], 'altra': '{"a":1}'}
        )
        self.assertTrue(self.out['ple'].startswith('El navegador no ha pogut desar la sessió'), self.out['ple'])

    def test_engine_client_runs_one_evaluation_at_a_time_and_replaces_a_failed_worker(self):
        client = self.out['client']
        self.assertEqual(client['url'], 'treballador.mjs')
        self.assertEqual(client['enviat'], [['prepara', None, None, False], ['avalua', 1, 'M05', None]])
        self.assertEqual(client['segonaAlhora'], 'Ja hi ha una avaluació en curs.')
        # Un rebuig del motor no és un error: no escriu res i el missatge és el de la línia d’ordres.
        self.assertEqual(
            client['rebuig'], {'acceptat': False, 'pas': None, 'missatge': 'No s’ha completat l’avaluació: prova.'}
        )
        self.assertEqual((client['error'], client['primerFilAcabat']), ('El motor s’ha aturat: pum', True))
        self.assertEqual(client['segonFil'], ['prepara', 'avalua'])
        self.assertEqual(
            client['acceptat'],
            {
                'acceptat': True,
                'empremta': 'abc',
                'pas': {
                    'entrada': '{"a": 1}',
                    'resultat': '{"r": "é"}',
                    'informe': '# Informe\n',
                    'resum': 'resolt: a / b. Prototip no aprovat.',
                },
            },
        )
        self.assertEqual(
            (client['recarrega'], client['segonFilAcabat']), ('El motor no s’ha pogut carregar: no es pot llegir', True)
        )
        self.assertEqual(client['tercerFil'], [['prepara', True]])
        # Obert amb doble clic, el missatge no és l’error del navegador sinó què cal fer.
        sense = self.out['senseServidor']
        self.assertEqual(sense['servit'], 'Aquest navegador no pot executar el motor: SecurityError')
        self.assertEqual(sense['fitxer'], sense['tard'])
        self.assertRegex(
            sense['fitxer'],
            r'^Aquesta pàgina s’ha obert com a fitxer.*python -m http\.server.*adreça del servidor \(localhost\)\.$',
        )
        self.assertEqual(
            client['avisos'],
            ['iniciant', 'progres', 'a_punt', 'aturat', 'iniciant', 'a_punt', 'aturat', 'iniciant', 'aturat'],
        )


# El revisor amb el DOM mínim de tests/test_revisor_antecedents.py; l’escenari que hi posava aquell test se substitueix.
ARNES, _, _ = REVISOR.partition('\nconst out={};\n')
ENTRADES = (
    ARNES
    + r'''
vm.runInThisContext(fs.readFileSync('motor/expedient.js','utf8'));
const E=window.CEDIAL_EXPEDIENT;
const out={};
// El que avaluaria el pont i el que descarrega el botó de la pàgina.
const pont=fn=>{try{return {text:E.fitxer(fn())}}catch(error){return {error:error.message}}};
const m05=()=>pont(()=>E.entradaM05(c)),m04=()=>pont(()=>E.entradaM04(c,window.CEDIAL_ACTORS));
(async()=>{
  c.load(read('exemples/formulari-peticionari-complet-sintetic.json'));header('REVISOR-PROVA','2026-12-04');
  out.senseRevisar={pont:m05(),falten:c.missingM05ExportFields(),pagina:press('exportM05')};
  evidence(E01);Object.entries(M05).forEach(([key,value])=>verify(key,value));
  out.m05={pont:m05(),pagina:press('exportM05')};
  out.m04={pont:m04(),pagina:press('exportM04')};
  verify('es_software',true,{evidencies:['E99']});
  out.evidencia={pont:m05(),pagina:press('exportM05')};
  verify('es_software',true);
  // La revisió que el pont desa a la sessió, tornada a carregar.
  const revisio=JSON.stringify(c.build());
  c.load(JSON.parse(revisio));
  out.recuperada={igual:JSON.stringify(c.build())===revisio,m05:m05().text===out.m05.pont.text};
  if(input.resultat){
    // El pont munta M06 amb l’entrada i el resultat de la sessió: la mateixa funció que el botó, sense fitxers.
    out.muntat=c.attachM05(out.m05.pont.text,input.resultat,elements.m06Expedient.value);
    identity(true);reviewM06();
    out.m06={pont:pont(()=>c.buildM06()),pagina:press('exportM06')};
    const ambM06=JSON.stringify(c.build());
    c.load(JSON.parse(ambM06));
    out.recuperadaM06={igual:JSON.stringify(c.build())===ambM06,m06:pont(()=>c.buildM06()).text===out.m06.pont.text};
  }
})().then(()=>process.stdout.write(JSON.stringify(out)),error=>{console.error(error);process.exit(1)});
'''
)


class RevisorEntradesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        primer = node(ENTRADES, {})
        resultat, _ = evaluate_module('M05', json.loads(primer['m05']['pont']['text']))
        cls.out = node(ENTRADES, {'resultat': serialize(resultat)})

    def test_the_harness_scenario_was_replaced(self):
        self.assertIn('const c=window.CEDIAL_REVISOR_CONTRACT;', ARNES)
        self.assertNotIn('process.stdout.write', ARNES)

    def test_the_entries_evaluated_from_the_reviewer_are_the_ones_it_would_export(self):
        for modul in ['m05', 'm04', 'm06']:
            with self.subTest(modul=modul):
                self.assertIn('text', self.out[modul]['pagina'], self.out[modul]['pagina'].get('message'))
                self.assertEqual(self.out[modul]['pont'], {'text': self.out[modul]['pagina']['text']})
        self.assertEqual(json.loads(self.out['m05']['pont']['text'])['schema_version'], '2.0')
        self.assertEqual(json.loads(self.out['m04']['pont']['text'])['schema_version'], 'M04-1.0')
        self.assertEqual(json.loads(self.out['m06']['pont']['text'])['schema_version'], 'M06-2.0')
        self.assertTrue(self.out['muntat'].startswith('Entrada M06 preparada per a l’expedient'), self.out['muntat'])

    def test_a_review_with_pending_facts_is_evaluated_as_the_reviewer_exports_it(self):
        # Com a la branca de l’equip, el revisor exporta l’entrada M05 amb els fets que encara no ha verificat
        # (declarats o desconeguts) i n’enumera els pendents; el motor els conserva. El lloc avalua aquesta entrada.
        sense = self.out['senseRevisar']
        self.assertGreater(len(sense['falten']), 5)
        self.assertIn('text', sense['pagina'], sense['pagina'].get('message'))
        self.assertEqual(sense['pont'], {'text': sense['pagina']['text']})
        fets = json.loads(sense['pont']['text'])['fets']
        self.assertNotIn('verificat', {fet['estat'] for fet in fets.values()})
        # Una evidència que no existeix: el revisor no exporta i el lloc no avalua, amb el mateix missatge.
        evidencia = self.out['evidencia']
        self.assertIn('evidència absent o inexistent', evidencia['pont']['error'])
        self.assertEqual(evidencia['pagina'], {'message': 'No es pot exportar: ' + evidencia['pont']['error']})

    def test_the_review_saved_in_the_session_comes_back_the_same(self):
        self.assertEqual(self.out['recuperada'], {'igual': True, 'm05': True})
        self.assertEqual(self.out['recuperadaM06'], {'igual': True, 'm06': True})


# El pont amb un DOM mínim: prou per comprovar què carrega, què desa i què no fa.
PONT = r'''
const fs=require('fs'),vm=require('vm');
const input=JSON.parse(fs.readFileSync(0,'utf8'));
const tick=()=>new Promise(resol=>setImmediate(resol));
let perId,fils,escoltes,resposta,peticions,baixades;
let desa=()=>({ok:true,status:200,text:async()=>'desat',json:async()=>JSON.parse(formulari)});
function element(tag){
  return {tag,children:[],attrs:{},parentNode:null,hidden:false,disabled:false,className:'',textContent:'',value:'',
    setAttribute(clau,valor){this.attrs[clau]=String(valor);if(clau==='id')perId[valor]=this},
    append(...nodes){for(const node of nodes){node.parentNode=this;this.children.push(node)}},
    appendChild(node){this.append(node);return node},
    insertBefore(node,ref){node.parentNode=this;const lloc=ref?this.children.indexOf(ref):-1;if(lloc<0)this.children.push(node);else this.children.splice(lloc,0,node);return node},
    replaceChildren(...nodes){this.children=[];this.append(...nodes)},
    get firstChild(){return this.children[0]||null},
    get nextSibling(){const germans=this.parentNode.children;return germans[germans.indexOf(this)+1]||null},
    focus(){this.enfocat=true}};
}
const tots=(node,condicio,trobats=[])=>{if(condicio(node))trobats.push(node);node.children.forEach(fill=>tots(fill,condicio,trobats));return trobats};
const posa=(pare,tag,id)=>{const node=element(tag);if(id)node.setAttribute('id',id);pare.append(node);return node};
class Fil{
  constructor(url,opcions){this.url=url;this.opcions=opcions;this.rebuts=[];fils.push(this)}
  postMessage(m){this.rebuts.push(m);setImmediate(()=>{
    if(m.tipus==='prepara')this.onmessage({data:{tipus:'a_punt',python:'3.14.2',pyodide:'prova',fitxers:1,bytes:1}});
    else this.onmessage({data:{tipus:'resultat',id:m.id,...resposta(m)}})})}
  terminate(){}
}
global.Worker=Fil;
// Una pàgina nova: el DOM de l’eina, el que hi ha a la sessió i el contracte que exposa.
// «carpetes»: el que el servidor de l’aplicació hauria escrit a window.CEDIAL_DADES abans de carregar la pàgina.
function pagina({sessio,magatzem=true,revisor,formulari,pipeline,confirma=true,carpetes}){
  perId={};fils=[];escoltes={};peticions=[];baixades=[];
  const document={head:element('head'),body:element('body'),createElement:element,getElementById:id=>perId[id]||null};
  const dades=new Map(sessio?[['cedial-expedient-sessio',JSON.stringify({format:'cedial-expedient-sessio-1.0',moduls:{},...sessio})]]:[]);
  const window={CEDIAL_REVISOR_CONTRACT:revisor,CEDIAL_FORMULARI_CONTRACT:formulari,location:{href:'aquí'},confirm:()=>confirma,
    addEventListener:(tipus,fn)=>{escoltes[tipus]=fn}};
  Object.defineProperty(window,'sessionStorage',magatzem?{value:{getItem:k=>dades.has(k)?dades.get(k):null,setItem:(k,v)=>{dades.set(k,String(v))},removeItem:k=>{dades.delete(k)}}}
    :{get(){throw Error('desactivat')}});
  if(carpetes){
    window.CEDIAL_DADES={format:'cedial-carpetes-1.0',limit:1048576,carpetes};
    window.fetch=async(adreca,opcions={})=>{peticions.push((opcions.method||'GET')+' '+adreca);return desa()};
    document.addEventListener=(tipus,fn)=>{escoltes['document.'+tipus]=fn};
  }
  global.window=window;global.document=document;
  const main=posa(document.body,'main');
  // El revisor, amb el botó «Desa supervisió» de la pàgina: baixa el registre i ho diu a «out».
  if(revisor){const eines=posa(main,'div'),desaPagina=posa(eines,'button','save');desaPagina.textContent='Desa supervisió';
    desaPagina.onclick=()=>{baixades.push('registre-supervisio.json');perId.out.textContent='Registre de supervisió desat.'};posa(eines,'div','out');
    posa(main,'p','status');posa(main,'section','antecedents');posa(main,'div','antecedentStatus');posa(main,'input','m06Expedient').value='EXP-1'}
  // El pipeline: la pàgina de veritat (el seu script), amb els elements que fa servir.
  else if(pipeline){const cap=posa(main,'section');posa(cap,'input','file');posa(cap,'button','clear');posa(cap,'p','status').textContent='Encara no hi ha cap expedient carregat.';
    posa(main,'section','summary');posa(posa(main,'section'),'div','pipeline');const ordres=posa(posa(main,'section'),'details','ordres');ordres.open=true;
    posa(ordres,'p','next');posa(ordres,'pre','command');vm.runInThisContext(pipeline,{filename:'pipeline/index.html'})}
  else{posa(posa(main,'div'),'span','save-status');posa(posa(main,'div'),'div','summary')}
  for(const rel of ['revisor/antecedents.js','motor/expedient.js','motor/pont.js'])vm.runInThisContext(fs.readFileSync(rel,'utf8'),{filename:rel});
  const desat=()=>JSON.parse(dades.get('cedial-expedient-sessio')||'null');
  return {document,window,desat,id:nom=>perId[nom],text:nom=>perId[nom].textContent};
}
// El contracte del revisor, reduït al que el pont en fa servir.
function revisor(opcions={}){
  return {fets:opcions.fets||{},unitat:opcions.unitat||{id:'U-1',versio:'1'},carregats:[],muntats:[],falten:opcions.falten||[],rebutja:opcions.rebutja||null,
    snapshot(){return this.fets},
    build(){return this.comercial&&this.m19?JSON.parse(JSON.stringify(this.m19)):{unitat:{...this.unitat},fets:this.fets}},
    load(valor){if(valor.peta)throw Error('fitxer estrany');this.carregats.push(valor);this.fets=valor.fets||{Q01:{}};if(valor.unitat)this.unitat=valor.unitat},
    missingM05ExportFields(){return this.falten},validateReviewed(){return this.errors||[]},isCommercial(){return Boolean(this.comercial)},
    exportableM05(){if(this.rebutja)throw Error(this.rebutja);return {entry:this.buildM05(),downgraded:[]}},
    loaded(){return Boolean(this.comercial)||Object.keys(this.fets).length>0},
    buildM05(){return this.m05||JSON.parse(input.m05.entrada)},buildM06(){if(!this.m06)throw Error('munta primer l’entrada');return this.m06},
    attachM05(entrada,resultat,expedient){this.muntats.push([entrada===JSON.stringify(JSON.parse(input.m05.entrada),null,2),resultat===input.m05.resultat,expedient]);return 'Entrada M06 preparada.'}};
}
const bytes=text=>new TextEncoder().encode(text);
const acceptat=()=>({codi:0,stderr:'',stdout:'resolt: mdsw_propi / MDR. Prototip no aprovat.\nEmpremta del resultat (sha256): abc\n',
  fitxers:{'resultat.json':bytes(input.m05.resultat),'informe.md':bytes(input.m05.informe),'entrada.json':bytes(input.m05.entrada)}});
const formulari=JSON.stringify({format:'cedial-formulari-preparacio-1.0',respostes:{Q01:{declaracio:'si'}}});
const out={};

(async()=>{
  // --- Formulari: la barra del circuit i el botó que passa les respostes al revisor ---------------------------
  let p=pagina({formulari:{data:()=>JSON.parse(formulari)}});
  const barra=p.document.body.firstChild;
  const botons=()=>tots(p.document.body,node=>node.tag==='button'&&node.textContent.startsWith('Continua al revisor'));
  out.formulari={barra:barra.className,passos:tots(barra,node=>node.tag==='a').map(a=>[a.textContent,a.attrs.href,a.attrs['aria-current']||'']),
    nota:tots(barra,node=>node.className==='pont-nota')[0].textContent,estils:p.document.head.children.map(node=>node.tag),botons:botons().length,abans:p.desat()};
  botons()[1].onclick();
  out.formulari.despres={formulari:p.desat().formulari===JSON.stringify(JSON.parse(formulari),null,2),nou:p.desat().formulari_nou,on:p.window.location.href};
  p=pagina({formulari:{data:()=>JSON.parse(formulari)},magatzem:false});
  botons()[0].onclick();
  out.senseMagatzem={on:p.window.location.href,avis:p.text('save-status'),nota:tots(p.document.body.firstChild,node=>node.className==='pont-nota')[0].textContent};

  // --- Revisor: en arribar carrega la revisió en curs o, si no n’hi ha, el formulari enviat -------------------
  let c=revisor();
  p=pagina({revisor:c});
  out.buit={carregats:c.carregats.length,status:p.text('status'),munta:p.id('pontMunta').disabled,avis:p.id('pontAvisFormulari').hidden,fils:fils.length,
    barra:p.document.body.firstChild.className,tauler:p.id('pontMotor').parentNode.children.indexOf(p.id('pontMotor'))<p.id('antecedents').parentNode.children.indexOf(p.id('antecedents'))};
  c=revisor();
  p=pagina({revisor:c,sessio:{formulari,formulari_nou:true}});
  out.ambFormulari={carregats:c.carregats.map(valor=>valor.format),status:p.text('status'),nou:p.desat().formulari_nou,avis:p.id('pontAvisFormulari').hidden};
  c=revisor();
  const revisio=JSON.stringify({unitat:{id:'U-9',versio:'2'},fets:{Q01:{estat:'verificat'},Q02:{}}});
  p=pagina({revisor:c,sessio:{formulari,formulari_nou:true,revisio},confirma:false});
  out.ambRevisio={carregats:c.carregats.map(valor=>valor.unitat&&valor.unitat.id),status:p.text('status'),avisVisible:!p.id('pontAvisFormulari').hidden};
  p.id('pontFormulariNou').onclick();
  out.ambRevisio.senseConfirmar={carregats:c.carregats.length,revisio:p.desat().revisio===revisio};
  p.window.confirm=()=>true;
  p.id('pontFormulariNou').onclick();
  out.ambRevisio.confirmat={carregats:c.carregats.map(valor=>valor.format||''),revisio:p.desat().revisio,nou:p.desat().formulari_nou,avisVisible:!p.id('pontAvisFormulari').hidden,status:p.text('status')};
  c=revisor();
  p=pagina({revisor:c,sessio:{formulari,revisio:JSON.stringify({peta:true})}});
  out.revisioTrencada={carregats:c.carregats.map(valor=>valor.format),revisio:p.desat().revisio,status:p.text('status')};

  // --- Avaluar M05: només el que el revisor exportaria; el resultat i la revisió queden a la sessió -----------
  c=revisor({fets:{Q01:{}},rebutja:'es_software: revisió verificada incompleta'});
  p=pagina({revisor:c});
  await p.id('pontM05').onclick();
  out.incomplet={estat:p.text('pontEstat'),fils:fils.length,moduls:Object.keys((p.desat()||{moduls:{}}).moduls)};
  c.rebutja=null;
  resposta=()=>({codi:2,stdout:'',stderr:'No s’ha completat l’avaluació: falta el fet «es_software».\n',fitxers:{}});
  await p.id('pontM05').onclick();
  out.rebutjat={estat:p.text('pontEstat'),classe:p.id('pontEstat').className,moduls:Object.keys((p.desat()||{moduls:{}}).moduls),resultat:p.id('pontResultat').hidden};
  resposta=acceptat;
  await p.id('pontM05').onclick();
  const desat=p.desat();
  out.avaluat={estat:p.text('pontEstat'),classe:p.id('pontEstat').className,fil:[fils[0].url,fils[0].opcions,fils.length],
    enviat:fils[0].rebuts.map(m=>m.tipus+(m.modul?' '+m.modul:'')),entradaEnviada:Buffer.from(fils[0].rebuts[2].entrada).toString('utf8')===JSON.stringify(JSON.parse(input.m05.entrada),null,2),
    pas:{entrada:desat.moduls.M05.entrada===JSON.stringify(JSON.parse(input.m05.entrada),null,2),resultat:desat.moduls.M05.resultat===input.m05.resultat,
      informe:desat.moduls.M05.informe===input.m05.informe,resum:desat.moduls.M05.resum},
    revisio:desat.revisio===JSON.stringify(c.build()),resultat:tots(p.id('pontResultat'),node=>node.tag==='p'||node.tag==='a').map(node=>node.textContent).filter(Boolean),
    baixades:tots(p.id('pontResultat'),node=>node.tag==='a'&&node.attrs.download).map(a=>a.attrs.download),munta:p.id('pontMunta').disabled,
    nota:tots(p.document.body.firstChild,node=>node.className==='pont-nota')[0].textContent};

  // --- Muntar M06 amb el M05 de la sessió: mai el d’una altra unitat -------------------------------------------
  c.unitat=JSON.parse(input.m05.entrada).unitat;
  p.id('pontMunta').onclick();
  out.muntat={cridat:[...c.muntats],avis:[p.text('antecedentStatus'),p.id('antecedentStatus').className],estat:p.text('pontEstat')};
  c.unitat={...c.unitat,versio:'una altra versió'};
  p.id('pontMunta').onclick();
  out.altraUnitat={cridat:c.muntats.length,avis:[p.text('antecedentStatus'),p.id('antecedentStatus').className]};
  c.fets={};
  p.id('pontMunta').onclick();
  out.senseSessio={cridat:c.muntats.length};
  // --- …ni el de la mateixa unitat, si després d’avaluar-lo ha canviat algun fet de M05 a la revisió ----------
  const avaluada=()=>JSON.parse(input.m05.entrada);
  const canviada=avaluada(),fet=Object.keys(canviada.fets).sort()[0];
  canviada.fets[fet]={...canviada.fets[fet],justificacio:'Revisat de nou després d’avaluar M05.'};
  c.fets={Q01:{}};c.unitat=avaluada().unitat;c.m05=canviada;
  p.id('pontMunta').onclick();
  out.fetsCanviats={fet,cridat:c.muntats.length,avis:[p.text('antecedentStatus'),p.id('antecedentStatus').className],estat:p.text('pontEstat')};
  // Avaluar M06: el M05 que porta l’entrada ha de ser el de la pestanya, i el dels fets que hi ha ara.
  resposta=()=>({codi:2,stdout:'',stderr:'rebutjat pel motor de prova\n',fitxers:{}});
  const enviats=()=>fils[0].rebuts.filter(m=>m.tipus==='avalua'&&m.modul==='M06').length;
  const m06=m05=>({schema_version:'M06-2.0',entrada_m05:m05});
  const prova=async()=>{const abans=enviats();await p.id('pontM06').onclick();return {estat:p.text('pontEstat'),enviats:enviats()-abans}};
  c.m06=m06(avaluada());
  out.m06FetsCanviats=await prova();
  c.m05=null;c.m06=m06(canviada);
  out.m06AltreM05=await prova();
  c.m06=m06(avaluada());
  out.m06Coherent=await prova();
  // Una entrada M06 d’una altra unitat, o una pestanya sense cap M05 avaluat, no es comparen amb res.
  c.m06=m06({...canviada,unitat:{...canviada.unitat,id:'UNA-ALTRA'}});
  out.m06AltraUnitat=await prova();
  // --- En sortir de la pàgina es desa la revisió, si n’hi ha ---------------------------------------------------
  c.fets={Q01:{estat:'verificat'}};c.unitat={id:'U-7'};
  escoltes.pagehide();
  out.sortida={revisio:p.desat().revisio===JSON.stringify(c.build())};
  c=revisor();
  p=pagina({revisor:c});
  escoltes.pagehide();
  out.sortidaBuida={desat:p.desat()};
  c=revisor();c.comercial=true;
  p=pagina({revisor:c});
  escoltes.pagehide();
  out.sortidaComercial={revisio:(p.desat()||{}).revisio===JSON.stringify(c.build())};
  // --- Revisió comercial: «Avalua M19» avalua el que el revisor exportaria i en desa l’entrada a la carpeta M19 --
  c=revisor({fets:{Q01:{}}});
  p=pagina({revisor:c});
  await p.id('pontM19').onclick();
  out.m19General={estat:p.text('pontEstat'),fils:fils.length};
  c.comercial=true;c.m19=JSON.parse(input.m19.entrada);c.errors=['Per exportar una revisió comercial completa, informa el revisor i la data de revisió.'];
  await p.id('pontM19').onclick();
  out.m19Incomplet={estat:p.text('pontEstat'),fils:fils.length};
  c.errors=[];
  const ambM19=resposta;
  resposta=m=>m.modul==='M19'?{codi:0,stderr:'',stdout:input.m19.stdout,
    fitxers:{'resultat.json':bytes(input.m19.resultat),'dictamen.md':bytes(input.m19.dictamen),'entrada.json':bytes(Buffer.from(m.entrada).toString('utf8'))}}:ambM19(m);
  await p.id('pontM19').onclick();
  let d=p.desat();
  out.m19={estat:p.text('pontEstat'),enviada:Buffer.from(fils[0].rebuts.find(m=>m.modul==='M19').entrada).toString('utf8')===JSON.stringify(c.build(),null,2),
    pas:{entrada:d.moduls.M19.entrada===JSON.stringify(c.build(),null,2),informe:d.moduls.M19.informe===input.m19.dictamen,resum:d.moduls.M19.resum},
    revisio:d.revisio===JSON.stringify(c.build()),document:tots(p.id('pontResultat'),node=>node.tag==='summary').map(node=>node.textContent),
    baixades:tots(p.id('pontResultat'),node=>node.tag==='a'&&node.attrs.download).map(a=>a.attrs.download)};
  // Un dictamen M19 signat no es perd sense preguntar-ho: tornar a avaluar M19 treu la firma.
  const signat={entrada:'{}',resultat:'{"modul": "M19", "artefacte_sortida": "dictamen.md"}',informe:'esborrany',resum:'r',signat:'signat',signatura:'{}'};
  p=pagina({revisor:c,sessio:{moduls:{M19:signat}},confirma:false});
  await p.id('pontM19').onclick();
  out.m19Signat={estat:p.text('pontEstat'),signat:p.desat().moduls.M19.signat};

  // --- Amb les carpetes del servidor: cada pàgina hi recull el que li cal i hi desa el que produeix ------------
  const espera=async()=>{for(let i=0;i<12;i++)await tick()};
  const notes=()=>tots(p.document.body.firstChild,node=>node.className.startsWith('pont-nota'))[0];
  const tots_botons=()=>tots(p.document.body,node=>node.tag==='button').map(b=>b.textContent);
  const botoDe=text=>tots(p.document.body,node=>node.tag==='button'&&node.textContent===text)[0];
  const fc={carregats:[],respostes:0,data:()=>JSON.parse(formulari),load(valor){this.carregats.push(valor.format);this.respostes=3;return ['Q99']},answered(){return this.respostes}};
  p=pagina({formulari:fc,carpetes:{formulari:{'formulari.json':formulari},revisio:{}}});
  out.carpetes={nota:notes().textContent,recuperat:[...fc.carregats],avis:p.text('save-status'),botons:tots_botons(),
    text:tots(p.document.body,node=>node.className==='pont-continua')[0].children[1].textContent,peticions:[...peticions],desat:p.desat()};
  p.window.confirm=()=>false;
  await botoDe('Carrega el formulari sintètic').onclick();botoDe('Recupera el formulari de l’expedient').onclick();
  out.carpetes.senseConfirmar=fc.carregats.length;
  p.window.confirm=()=>true;
  await botoDe('Carrega el formulari sintètic').onclick();
  out.carpetes.sintetic={carregats:fc.carregats.length,peticions:[...peticions],avis:p.text('save-status')};
  botoDe('Recupera el formulari de l’expedient').onclick();
  out.carpetes.ambBoto=[fc.carregats.length,p.text('save-status')];
  botons()[0].onclick();
  out.carpetes.continua={abans:[p.window.location.href,p.text('save-status')]};
  await espera();
  out.carpetes.continua.despres=[p.window.location.href,peticions.slice(1)];
  // Si el servidor no desa el formulari, la pàgina no es mou i ho diu. Un formulari amb respostes no se substitueix.
  const ple={...fc,carregats:[],respostes:5};
  p=pagina({formulari:ple,carpetes:{formulari:{'formulari.json':formulari},revisio:{}}});
  desa=()=>({ok:false,status:500,text:async()=>''});
  botons()[0].onclick();await espera();
  out.carpetes.noDesat={on:p.window.location.href,avis:p.text('save-status'),nota:[notes().textContent,notes().className],carregats:ple.carregats.length};
  desa=()=>({ok:true,status:200,text:async()=>'desat',json:async()=>JSON.parse(formulari)});
  // Sense cap formulari a l’expedient no hi ha res a recuperar; el sintètic sí que es pot carregar.
  p=pagina({formulari:{...fc,carregats:[],respostes:0},carpetes:{formulari:{},revisio:{}}});
  out.carpetes.senseFormulari=tots_botons();

  c=revisor();
  p=pagina({revisor:c,carpetes:{formulari:{'formulari.json':formulari,'pendent-de-revisio.txt':'x'},revisio:{}}});
  await espera();
  out.carpetesRevisor={status:p.text('status'),peticions:[...peticions],canvis:typeof escoltes['document.change'],
    text:tots(p.id('pontMotor'),node=>node.className==='muted')[0].textContent.split('. ').pop()};
  resposta=acceptat;
  await p.id('pontM05').onclick();await espera();
  const enllacos=tots(p.id('pontResultat'),node=>node.tag==='a');
  out.carpetesRevisor.avaluat={estat:p.text('pontEstat'),peticions:peticions.slice(1),nota:notes().textContent,
    enllacos:enllacos.map(a=>[a.textContent,a.attrs.href,a.attrs.download||'',a.attrs.target||''])};
  // L’enllaç cap a l’expedient desa la revisió i espera que el servidor la tingui.
  c.fets={Q01:{estat:'verificat'}};
  let aturat=false;
  enllacos[enllacos.length-1].onclick({preventDefault(){aturat=true}});
  out.carpetesRevisor.sortida={aturat,abans:p.window.location.href};
  await espera();
  out.carpetesRevisor.sortida.despres=[p.window.location.href,peticions[peticions.length-1]];
  // Amb la revisió a la carpeta, es recupera; i a la pestanya, el mateix enllaç no espera res.
  c=revisor();
  p=pagina({revisor:c,carpetes:{formulari:{'formulari.json':formulari},revisio:{'revisio.json':revisio}}});
  out.carpetesRevisor.recuperada=[p.text('status'),c.carregats.map(valor=>valor.unitat&&valor.unitat.id),peticions.length];
  p=pagina({revisor:revisor({fets:{Q01:{}}})});
  let aturatPestanya=false;
  tots(p.document.body.firstChild,node=>node.tag==='a')[2].onclick({preventDefault(){aturatPestanya=true}});
  out.pestanya={aturat:aturatPestanya,revisio:typeof p.desat().revisio,primer:typeof tots(p.document.body.firstChild,node=>node.tag==='a')[1].onclick};

  // --- «Desa supervisió»: amb les carpetes desa la revisió al servidor; baixar el registre és un botó a part ---
  const pulsa=async text=>{const boto=tots(p.document.body,node=>node.tag==='button'&&node.textContent===text)[0];if(!boto)return 'sense botó';await boto.onclick();return 'premut'};
  const pregunta=()=>{let feta='';p.window.confirm=missatge=>{feta=missatge;return false};p.id('pontFormulariNou').onclick();return feta};
  c=revisor();
  p=pagina({revisor:c,carpetes:{formulari:{'formulari.json':formulari},revisio:{'revisio.json':revisio}}});
  c.fets={Q01:{estat:'verificat'},Q02:{estat:'verificat'}};
  const desant=pulsa('Desa supervisió');
  out.desaCarpetes={mentre:p.text('out')};
  await desant;await espera();
  out.desaCarpetes.desat={out:p.text('out'),peticions:[...peticions],baixades:[...baixades],
    botons:tots(p.document.body,node=>node.tag==='button').map(boto=>boto.textContent).slice(0,2)};
  out.desaCarpetes.exporta=[await pulsa('Exporta el registre de supervisió'),[...baixades]];
  out.desaCarpetes.pregunta=pregunta();
  desa=()=>({ok:false,status:500,text:async()=>''});
  c.fets={Q01:{}};
  await pulsa('Desa supervisió');await espera();
  out.desaCarpetes.noDesat=p.text('out');
  desa=()=>({ok:true,status:200,text:async()=>'desat',json:async()=>JSON.parse(formulari)});
  // Sense cap revisió carregada no hi ha res a desar.
  p=pagina({revisor:revisor(),carpetes:{formulari:{},revisio:{}}});
  await pulsa('Desa supervisió');await espera();
  out.desaBuida={out:p.text('out'),peticions:[...peticions],baixades:[...baixades]};
  // A la pestanya, el botó continua baixant el registre: és l’única manera de conservar la revisió.
  p=pagina({revisor:revisor({fets:{Q01:{}}})});
  await pulsa('Desa supervisió');
  out.desaPestanya={baixades:[...baixades],exporta:await pulsa('Exporta el registre de supervisió'),pregunta:pregunta()};

  // --- Pipeline: el recorregut de l’expedient de les carpetes, i on s’avaluen els mòduls següents ---------------
  const recorregut=()=>{const continua=p.id('pontContinua');return {status:p.text('status'),ruta:p.id('pipeline').innerHTML,resum:p.id('summary').innerHTML,
    obert:p.id('ordres').open,continua:continua?continua.children.map(node=>node.tag==='a'?[node.textContent,node.attrs.href,typeof node.onclick]:node.textContent):null,
    davant:continua?continua.parentNode.children.indexOf(continua)<continua.parentNode.children.indexOf(p.id('ordres')):null}};
  p=pagina({pipeline:input.pipeline,carpetes:input.carpetes});
  out.pipeline={carpetes:recorregut(),barra:tots(p.document.body.firstChild,node=>node.tag==='a').map(a=>a.attrs['aria-current']||'')};
  // Un fitxer carregat ocupa el recorregut; «Neteja» hi torna l’expedient.
  p.window.CEDIAL_PIPELINE.render({modul:'M08',estat:'sistema_ia',seguent_modul:['M09']},'resultat.json');
  out.pipeline.fitxer=p.id('pipeline').innerHTML.includes('<strong>M09</strong>');
  p.id('clear').onclick();
  out.pipeline.neteja=recorregut();
  p=pagina({pipeline:input.pipeline,carpetes:{formulari:{},revisio:{}}});
  out.pipeline.buit=recorregut();
  p=pagina({pipeline:input.pipeline});
  out.pipeline.pestanya=recorregut().status;
})().then(()=>process.stdout.write(JSON.stringify(out)),error=>{console.error(error);process.exit(1)});
'''


M19 = r'''
const fs=require('fs'),vm=require('vm');
global.window={};
for(const rel of ['revisor/antecedents.js','motor/expedient.js'])vm.runInThisContext(fs.readFileSync(rel,'utf8'),{filename:rel});
const E=window.CEDIAL_EXPEDIENT;
const input=JSON.parse(fs.readFileSync(0,'utf8'));
const intenta=fn=>{try{return {valor:fn()}}catch(error){return {error:error.message}}};
const bytes=text=>new TextEncoder().encode(text);
const tick=()=>new Promise(resol=>setImmediate(resol));
const out={};
(async()=>{
  // El motor escriu el dictamen en lloc de l’informe: la sessió el desa com el document del mòdul.
  const motor={avalua:async()=>({codi:0,stdout:input.stdout,stderr:'',
    fitxers:{'entrada.json':bytes(input.entrada),'resultat.json':bytes(input.resultat),'dictamen.md':bytes(input.dictamen)}})};
  const avaluacio=await E.avalua(motor,'M19',E.bytes(input.entrada)),pas=avaluacio.pas;
  out.avaluat={acceptat:avaluacio.acceptat,informe:pas.informe===input.dictamen,resum:pas.resum,document:E.document('M19',input.resultat),altres:E.document('M05','{}')};
  out.traca=E.traca(input.resultat);
  out.tracaM05=E.traca('{"modul": "M05", "estat": "qualificat"}');
  // A les carpetes: el document amb el seu nom, i la firma només si correspon al resultat i al dictamen.
  const enviats=[];
  const carpetes=E.compartit({carpetes:{}},async(ruta,text)=>{enviats.push((text===null?'treu ':'desa ')+ruta)});
  const sessio=E.obre(carpetes.magatzem);
  sessio.anota('M19',pas);await carpetes.desat();
  out.anotat=enviats.splice(0);
  out.adreces=[E.adreca('M19','informe',sessio.estat().moduls.M19),E.adreca('M19','signat'),E.adreca('M19','signatura'),E.adreca('M05','informe')];
  out.signaAltre=intenta(()=>sessio.signa('M19',{signat:input.signat.replace('Persona','Altra'),signatura:input.signatura}));
  out.signaM05=intenta(()=>sessio.signa('M05',{signat:input.signat,signatura:input.signatura}));
  await carpetes.desat();
  out.senseCanvis=enviats.splice(0);
  sessio.signa('M19',{signat:input.signat,signatura:input.signatura});await carpetes.desat();
  out.signat=enviats.splice(0);
  out.pasSignat=[sessio.estat().moduls.M19.signat===input.signat,sessio.estat().moduls.M19.signatura===input.signatura];
  // El fitxer desat porta la firma: torna si el motor torna a escriure el mateix resultat i el mateix dictamen.
  out.desat=E.llegeixDesat(E.exporta(sessio.estat())).map(desat=>[desat.modul,desat.signat===input.signat,desat.signatura===input.signatura]);
  // Una entrada nova treu el que el motor havia escrit, i la firma.
  sessio.posaEntrada('M19','{"altre": true}');await carpetes.desat();
  out.novaEntrada=enviats.splice(0);
  const de=fitxers=>{const estat=E.obre(E.compartit({carpetes:{M19:fitxers}},async()=>{}).magatzem).estat(),pas=estat.moduls.M19;
    return pas?{avaluat:true,document:pas.informe===input.dictamen,signat:typeof pas.signat,signatura:typeof pas.signatura}:{avaluat:false,pendent:typeof estat.pendents.M19}};
  const tots={'entrada.json':input.entrada,'resultat.json':input.resultat,'dictamen.md':input.dictamen,'resum.txt':pas.resum,
    'dictamen-signat.md':input.signat,'signatura.json':input.signatura};
  const sense=nom=>Object.fromEntries(Object.entries(tots).filter(([clau])=>clau!==nom));
  out.carpetes={tots:de(tots),alterat:de({...tots,'dictamen-signat.md':input.signat+'\n'}),senseRegistre:de(sense('signatura.json')),
    comAInforme:de({...sense('dictamen.md'),'informe.md':input.dictamen})};
  // El client del motor: la firma passa pel mateix fil, una petició a la vegada.
  const fils=[];
  const client=E.client('treballador.mjs',url=>{const fil={rebuts:[],postMessage(m){this.rebuts.push(m)},terminate(){}};fils.push(fil);return fil});
  const signant={nom:'N',carrec:'C',data_firma:'2026-12-17',firma:'F'};
  const promesa=E.signa(client,pas,signant);
  await tick();fils[0].onmessage({data:{tipus:'a_punt'}});await tick();
  const missatge=fils[0].rebuts[1];
  out.missatge={tipus:missatge.tipus,id:missatge.id,signant:missatge.signant,
    resultat:Buffer.from(missatge.resultat).toString('utf8')===input.resultat,dictamen:Buffer.from(missatge.dictamen).toString('utf8')===input.dictamen};
  fils[0].onmessage({data:{tipus:'resultat',id:missatge.id,codi:0,stdout:'Firma M19 registrada: /feina/1/dictamen-signat.md\n',stderr:'',
    fitxers:{'dictamen-signat.md':bytes(input.signat),'signatura.json':bytes(input.signatura)}}});
  const signada=await promesa;
  out.signa={acceptat:signada.acceptat,signat:signada.signatura.signat===input.signat,signatura:signada.signatura.signatura===input.signatura};
  const rebuig=E.signa(client,pas,{...signant,carrec:''});await tick();
  const segon=fils[0].rebuts[2];
  fils[0].onmessage({data:{tipus:'resultat',id:segon.id,codi:2,stdout:'',fitxers:{},
    stderr:'No s’ha completat l’avaluació: M19: cal informar nom, càrrec, data de firma i confirmació interna.\n'}});
  const rebutjada=await rebuig;
  out.rebuig={acceptat:rebutjada.acceptat,signatura:rebutjada.signatura,missatge:rebutjada.missatge};
})().then(()=>process.stdout.write(JSON.stringify(out)),error=>{console.error(error);process.exit(1)});
'''


class M19ExpedientTests(unittest.TestCase):
    """M19 a l’expedient (T-032): el dictamen o l’orientació en lloc de l’informe, la traça i la firma interna."""

    @classmethod
    def setUpClass(cls):
        cls.m19 = m19_natiu()
        cls.resultat = json.loads(cls.m19['resultat'])
        cls.out = node(M19, cls.m19)

    def test_the_engine_output_keeps_its_document_and_its_name(self):
        self.assertEqual(
            self.out['avaluat'],
            {
                'acceptat': True,
                'informe': True,
                'resum': self.m19['stdout'].splitlines()[0],
                'document': 'dictamen.md',
                'altres': 'informe.md',
            },
        )
        self.assertEqual(self.resultat['artefacte_sortida'], 'dictamen.md')

    def test_the_trace_is_what_the_result_declares(self):
        self.assertEqual(
            self.out['traca'],
            {
                'estat': self.resultat['estat'],
                'document': 'dictamen.md',
                'signable': True,
                'regles': self.resultat['traca'],
                'condicions': self.resultat['condicions_implementacio'],
                'pendents': self.resultat['pendents'],
                'revisio_manual': self.resultat['revisio_manual'],
            },
        )
        self.assertEqual(
            self.out['tracaM05'],
            {
                'estat': 'qualificat',
                'document': 'informe.md',
                'signable': False,
                'regles': [],
                'condicions': [],
                'pendents': [],
                'revisio_manual': [],
            },
        )

    def test_the_folder_m19_gets_the_document_and_only_a_signature_that_matches(self):
        self.assertEqual(
            self.out['anotat'],
            ['desa M19/entrada.json', 'desa M19/resultat.json', 'desa M19/dictamen.md', 'desa M19/resum.txt'],
        )
        self.assertEqual(
            self.out['adreces'],
            [
                '../dades/M19/dictamen.md',
                '../dades/M19/dictamen-signat.md',
                '../dades/M19/signatura.json',
                '../dades/M05/informe.md',
            ],
        )
        self.assertEqual(
            self.out['signaAltre'],
            {'error': 'La firma no correspon al resultat i al dictamen de M19 que hi ha a l’expedient.'},
        )
        self.assertEqual(self.out['signaM05'], {'error': 'M05 no té cap dictamen per signar a l’expedient.'})
        self.assertEqual(self.out['senseCanvis'], [])
        self.assertEqual(self.out['signat'], ['desa M19/dictamen-signat.md', 'desa M19/signatura.json'])
        self.assertEqual(self.out['pasSignat'], [True, True])
        self.assertEqual(self.out['desat'], [['M19', True, True]])
        self.assertEqual(
            self.out['novaEntrada'],
            [
                'treu M19/resultat.json',
                'treu M19/dictamen.md',
                'treu M19/resum.txt',
                'treu M19/dictamen-signat.md',
                'treu M19/signatura.json',
                'desa M19/entrada.json',
            ],
        )

    def test_from_the_folders_a_signature_counts_only_if_it_is_of_that_result_and_that_dictamen(self):
        signat = {'avaluat': True, 'document': True, 'signat': 'string', 'signatura': 'string'}
        sense = {'avaluat': True, 'document': True, 'signat': 'undefined', 'signatura': 'undefined'}
        self.assertEqual(
            self.out['carpetes'],
            {
                'tots': signat,
                'alterat': sense,
                'senseRegistre': sense,
                'comAInforme': {'avaluat': False, 'pendent': 'string'},
            },
        )

    def test_the_signature_goes_through_the_engine_thread(self):
        self.assertEqual(
            self.out['missatge'],
            {
                'tipus': 'signa',
                'id': 1,
                'signant': {'nom': 'N', 'carrec': 'C', 'data_firma': '2026-12-17', 'firma': 'F'},
                'resultat': True,
                'dictamen': True,
            },
        )
        self.assertEqual(self.out['signa'], {'acceptat': True, 'signat': True, 'signatura': True})
        self.assertEqual(
            self.out['rebuig'],
            {
                'acceptat': False,
                'signatura': None,
                'missatge': 'No s’ha completat l’avaluació: M19: cal informar nom, càrrec, data de firma i confirmació interna.',
            },
        )

    def test_the_page_shows_the_trace_and_asks_who_signs(self):
        pagina = text('motor/index.html')
        for etiqueta in (
            'Nom i cognoms de la persona signant',
            'Càrrec',
            'Data de firma',
            'Confirmació o identificador intern de firma',
        ):
            self.assertIn(etiqueta, pagina)
        for crida in ('E.traca(', 'E.signa(motor', 'sessio.signa(', 'E.document('):
            self.assertIn(crida, pagina)
        self.assertIn('<button id="signa" type="button" class="primary">Signa el dictamen</button>', pagina)


class PontTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        passos = {pas['modul']: pas for pas in demo()[0]}
        m05 = passos['M05']
        # El pipeline amb un expedient a les carpetes: M00 i M01 vigents, i M06 sense el M05 amb què es va avaluar.
        carpetes = {
            modul: {
                'entrada.json': passos[modul]['entrada'],
                'resultat.json': passos[modul]['resultat'],
                'informe.md': passos[modul]['informe'],
                'resum.txt': 'resum',
            }
            for modul in ['M00', 'M01', 'M06']
        }
        pipeline = re.search(r'<script>\n(.*?)</script>', text('pipeline/index.html'), re.S).group(1)
        cls.m19 = m19_natiu()
        cls.out = node(PONT, {'m05': m05, 'pipeline': pipeline, 'carpetes': carpetes, 'm19': cls.m19})
        cls.unitat = json.loads(m05['entrada'])['unitat']['id']

    def test_the_form_shows_the_circuit_and_hands_its_answers_to_the_reviewer(self):
        formulari = self.out['formulari']
        self.assertEqual(
            formulari['passos'],
            [
                ['1 · Formulari', '../formulari/index.html', 'step'],
                ['2 · Revisió', '../revisor/index.html', ''],
                ['3 · Expedient i avaluació', '../motor/index.html', ''],
            ],
        )
        self.assertEqual((formulari['barra'], formulari['estils'], formulari['botons']), ('pont-barra', ['style'], 2))
        self.assertEqual(formulari['nota'], 'Cap mòdul avaluat en aquesta pestanya.')
        # Res no es desa fins que es prem el botó.
        self.assertIsNone(formulari['abans'])
        self.assertEqual(formulari['despres'], {'formulari': True, 'nou': True, 'on': '../revisor/index.html'})
        # Sense emmagatzematge no es pot passar res: la pàgina no es mou i ho diu.
        sense = self.out['senseMagatzem']
        self.assertEqual(sense['on'], 'aquí')
        self.assertIn('Descarrega l’expedient i carrega’l al revisor', sense['avis'])
        self.assertIn('no deixa desar la sessió', sense['nota'])

    def test_the_reviewer_recovers_the_review_in_progress_or_else_the_form_sent(self):
        buit = self.out['buit']
        self.assertEqual((buit['carregats'], buit['status'], buit['fils']), (0, '', 0))
        self.assertEqual((buit['munta'], buit['avis'], buit['tauler'], buit['barra']), (True, True, True, 'pont-barra'))
        amb_formulari = self.out['ambFormulari']
        self.assertEqual(amb_formulari['carregats'], ['cedial-formulari-preparacio-1.0'])
        self.assertEqual((amb_formulari['nou'], amb_formulari['avis']), (False, True))
        self.assertTrue(amb_formulari['status'].startswith('S’ha carregat el formulari enviat des d’aquesta pestanya'))
        # Amb una revisió en curs, un formulari tornat a enviar no la substitueix sense confirmació.
        amb_revisio = self.out['ambRevisio']
        self.assertEqual(amb_revisio['carregats'], ['U-9'])
        self.assertTrue(amb_revisio['avisVisible'])
        self.assertTrue(
            amb_revisio['status'].startswith('S’ha recuperat la revisió en curs d’aquesta pestanya · 2 fets')
        )
        self.assertEqual(amb_revisio['senseConfirmar'], {'carregats': 1, 'revisio': True})
        confirmat = amb_revisio['confirmat']
        self.assertEqual(confirmat['carregats'], ['', 'cedial-formulari-preparacio-1.0'])
        self.assertEqual((confirmat['revisio'], confirmat['nou'], confirmat['avisVisible']), (None, False, False))
        # Una revisió desada que no es pot carregar es descarta i es carrega el formulari.
        trencada = self.out['revisioTrencada']
        self.assertEqual((trencada['carregats'], trencada['revisio']), (['cedial-formulari-preparacio-1.0'], None))

    def test_evaluating_from_the_reviewer_stores_the_engine_output_and_the_review(self):
        incomplet = self.out['incomplet']
        self.assertEqual(
            incomplet,
            {
                'estat': 'No es pot avaluar M05: es_software: revisió verificada incompleta',
                'fils': 0,
                'moduls': [],
            },
        )
        rebutjat = self.out['rebutjat']
        self.assertEqual(
            rebutjat,
            {
                'estat': 'M05: No s’ha completat l’avaluació: falta el fet «es_software».',
                'classe': 'notice',
                'moduls': [],
                'resultat': True,
            },
        )
        avaluat = self.out['avaluat']
        self.assertEqual(avaluat['fil'], ['../motor/treballador.mjs', {'type': 'module'}, 1])
        self.assertEqual(avaluat['enviat'], ['prepara', 'avalua M05', 'avalua M05'])
        self.assertTrue(avaluat['entradaEnviada'])
        self.assertEqual(
            avaluat['pas'],
            {
                'entrada': True,
                'resultat': True,
                'informe': True,
                'resum': 'resolt: mdsw_propi / MDR. Prototip no aprovat.',
            },
        )
        self.assertTrue(avaluat['revisio'])
        self.assertEqual(avaluat['classe'], 'success')
        self.assertTrue(avaluat['estat'].startswith('M05 avaluat i desat a l’expedient d’aquesta pestanya.'))
        self.assertEqual(
            avaluat['resultat'][:2],
            ['M05 · resolt: mdsw_propi / MDR. Prototip no aprovat.', 'Empremta del resultat (sha256): abc'],
        )
        self.assertEqual(avaluat['baixades'], ['M05-resultat.json', 'M05-informe.md', 'M05-entrada.json'])
        self.assertEqual((avaluat['munta'], avaluat['nota']), (False, 'Un mòdul avaluat en aquesta pestanya.'))

    def test_m06_is_mounted_with_the_m05_of_the_session_and_never_with_another_unit(self):
        muntat = self.out['muntat']
        self.assertEqual(muntat['cridat'], [[True, True, 'EXP-1']])
        self.assertEqual(muntat['avis'], ['Entrada M06 preparada.', 'success fingerprint'])
        altra = self.out['altraUnitat']
        self.assertEqual(altra['cridat'], 1)
        self.assertEqual(
            altra['avis'],
            [
                'No s’ha muntat l’entrada M06: el M05 avaluat en aquesta pestanya és d’una altra unitat (%s). '
                'Avalua primer el M05 d’aquesta revisió.' % self.unitat,
                'notice fingerprint',
            ],
        )
        # Sense cap revisió carregada no hi ha res a substituir: es munta la sessió de M06.
        self.assertEqual(self.out['senseSessio'], {'cridat': 2})

    def test_m06_is_not_mounted_or_evaluated_with_an_m05_evaluated_before_the_facts_changed(self):
        canviats = self.out['fetsCanviats']
        missatge = (
            'els fets de M05 de la revisió ja no són els que es van avaluar en aquesta pestanya (%s). '
            % canviats['fet']
        )
        self.assertEqual(canviats['cridat'], 2)
        self.assertEqual(
            canviats['avis'],
            [
                'No s’ha muntat l’entrada M06: '
                + missatge
                + 'Torna a prémer «Avalua M05» abans de muntar l’entrada M06.',
                'notice fingerprint',
            ],
        )
        self.assertEqual(canviats['estat'], canviats['avis'][0])
        # Muntada abans del canvi, tampoc no s’avalua: no arriba al motor.
        self.assertEqual(
            self.out['m06FetsCanviats'],
            {
                'estat': 'No es pot avaluar M06: '
                + missatge
                + 'Torna a prémer «Avalua M05» i després «Munta l’entrada M06 amb aquest M05».',
                'enviats': 0,
            },
        )
        altre = self.out['m06AltreM05']
        self.assertEqual(altre['enviats'], 0)
        self.assertTrue(
            altre['estat'].startswith(
                'No es pot avaluar M06: l’entrada M06 porta un M05 que no és el que hi ha ara a l’expedient'
            ),
            altre['estat'],
        )
        # Amb el M05 de la pestanya i els mateixos fets, l’entrada arriba al motor.
        self.assertEqual(self.out['m06Coherent'], {'estat': 'M06: rebutjat pel motor de prova', 'enviats': 1})
        self.assertEqual(self.out['m06AltraUnitat'], {'estat': 'M06: rebutjat pel motor de prova', 'enviats': 1})

    def test_the_reviewer_evaluates_m19_with_the_commercial_review_it_would_export(self):
        # Només la ruta de software comercial, i només el que el revisor exportaria.
        self.assertEqual(
            self.out['m19General'],
            {
                'estat': 'No es pot avaluar M19: M19 revisa software comercialitzat o codi obert, i la revisió carregada és d’una altra ruta.',
                'fils': 0,
            },
        )
        self.assertEqual(
            self.out['m19Incomplet'],
            {
                'estat': 'No es pot avaluar M19: Per exportar una revisió comercial completa, informa el revisor i la data de revisió.',
                'fils': 0,
            },
        )
        m19 = self.out['m19']
        self.assertEqual(
            m19['estat'],
            'M19 avaluat i desat a l’expedient d’aquesta pestanya. El dictamen o l’orientació, la traça i la firma són a la pàgina de l’expedient.',
        )
        self.assertTrue(m19['enviada'])
        self.assertEqual(m19['pas'], {'entrada': True, 'informe': True, 'resum': self.m19['stdout'].splitlines()[0]})
        self.assertTrue(m19['revisio'])
        # El document que escriu el motor és el dictamen, i es baixa amb el seu nom.
        self.assertEqual(m19['document'], ['Dictamen (esborrany pendent de firma)'])
        self.assertEqual(m19['baixades'], ['M19-resultat.json', 'M19-dictamen.md', 'M19-entrada.json'])
        self.assertEqual(
            self.out['m19Signat'],
            {
                'estat': 'No s’ha avaluat M19: l’expedient en té un dictamen signat, i tornar-lo a avaluar en treu la firma.',
                'signat': 'signat',
            },
        )

    def test_leaving_the_page_saves_the_review_only_if_there_is_one(self):
        self.assertEqual(self.out['sortida'], {'revisio': True})
        self.assertEqual(self.out['sortidaBuida'], {'desat': None})
        # Una revisió de software comercial no té files de fets, però també és una revisió en curs.
        self.assertEqual(self.out['sortidaComercial'], {'revisio': True})
        # Els enllaços de la barra també la desen; a la pestanya no han d’esperar res, i el pas actual no en té.
        self.assertEqual(self.out['pestanya'], {'aturat': False, 'revisio': 'string', 'primer': 'undefined'})

    def test_with_the_folders_the_form_recovers_what_is_stored_and_waits_for_the_server(self):
        carpetes, a_les_carpetes = self.out['carpetes'], 'a les carpetes de l’expedient'
        sobrants = (
            ' 1 respostes no corresponen a cap pregunta o opció d’aquest formulari i han quedat sense resposta: Q99.'
        )
        recuperat = 'S’ha recuperat el formulari desat ' + a_les_carpetes + '.' + sobrants
        self.assertEqual(carpetes['nota'], 'Cap mòdul avaluat ' + a_les_carpetes + '.')
        # Qui obre el formulari buit hi troba el que hi ha a la carpeta, sense demanar res al servidor ni tocar
        # la pestanya.
        self.assertEqual((carpetes['recuperat'], carpetes['avis']), (['cedial-formulari-preparacio-1.0'], recuperat))
        self.assertEqual((carpetes['peticions'], carpetes['desat']), ([], None))
        self.assertEqual(
            carpetes['botons'],
            [
                'Continua al revisor →',
                'Carrega el formulari sintètic',
                'Recupera el formulari de l’expedient',
                'Continua al revisor →',
            ],
        )
        self.assertIn('es desen a la carpeta «formulari» de l’expedient, al servidor', carpetes['text'])
        # El que substitueix respostes es pregunta abans.
        self.assertEqual(carpetes['senseConfirmar'], 1)
        sintetic = '../exemples/formulari-peticionari-complet-sintetic.json'
        self.assertEqual(
            (carpetes['sintetic']['carregats'], carpetes['sintetic']['peticions']), (2, ['GET ' + sintetic])
        )
        self.assertEqual(
            carpetes['sintetic']['avis'],
            'S’ha carregat el formulari sintètic: és un cas fictici, per provar el circuit sense omplir-lo.' + sobrants,
        )
        self.assertEqual(carpetes['ambBoto'], [3, recuperat])
        # «Continua al revisor» no surt de la pàgina fins que el formulari és a la carpeta.
        self.assertEqual(carpetes['continua']['abans'], ['aquí', 'Desant el formulari a l’expedient…'])
        self.assertEqual(
            carpetes['continua']['despres'],
            [
                '../revisor/index.html',
                ['PUT ../dades/formulari/formulari.json', 'PUT ../dades/formulari/pendent-de-revisio.txt'],
            ],
        )
        no_desat, motiu = carpetes['noDesat'], 'a les carpetes de l’expedient: el servidor ha respost 500.'
        self.assertEqual((no_desat['on'], no_desat['carregats']), ('aquí', 0))
        self.assertEqual(no_desat['avis'], 'No s’ha pogut desar formulari/pendent-de-revisio.txt ' + motiu)
        self.assertEqual(
            no_desat['nota'],
            [no_desat['avis'] + ' Torna a carregar la pàgina per veure què hi ha desat.', 'pont-nota pont-error'],
        )
        self.assertEqual(
            carpetes['senseFormulari'],
            ['Continua al revisor →', 'Carrega el formulari sintètic', 'Continua al revisor →'],
        )

    def test_with_the_folders_the_reviewer_stores_each_module_and_the_review(self):
        revisor, a_les_carpetes = self.out['carpetesRevisor'], 'a les carpetes de l’expedient'
        self.assertEqual(
            revisor['status'], 'S’ha carregat el formulari enviat ' + a_les_carpetes + ' · 1 fets detectats.'
        )
        # El formulari ja és a la revisió: se’n treu la marca. I la revisió es desa poc després de cada canvi.
        self.assertEqual(
            (revisor['peticions'], revisor['canvis']),
            (['DELETE ../dades/formulari/pendent-de-revisio.txt'], 'function'),
        )
        self.assertEqual(
            revisor['text'],
            'L’entrada, el resultat i l’informe es desen a la carpeta del mòdul, i la revisió en curs, a la carpeta «revisio».',
        )
        avaluat = revisor['avaluat']
        self.assertTrue(
            avaluat['estat'].startswith('M05 avaluat i desat a les carpetes de l’expedient.'), avaluat['estat']
        )
        self.assertEqual(
            avaluat['peticions'],
            ['PUT ../dades/M05/' + nom for nom in ['entrada.json', 'resultat.json', 'informe.md', 'resum.txt']]
            + ['PUT ../dades/revisio/revisio.json'],
        )
        self.assertEqual(avaluat['nota'], 'Un mòdul avaluat ' + a_les_carpetes + '.')
        # No es baixa res: els fitxers s’obren de la carpeta del mòdul.
        self.assertEqual(
            avaluat['enllacos'],
            [
                ['Obre %s' % nom, '../dades/M05/' + nom, '', '_blank']
                for nom in ['resultat.json', 'informe.md', 'entrada.json']
            ]
            + [['Continua a l’expedient: mòduls següents →', '../motor/index.html', '', '']],
        )
        self.assertEqual(
            revisor['sortida'],
            {'aturat': True, 'abans': 'aquí', 'despres': ['../motor/index.html', 'PUT ../dades/revisio/revisio.json']},
        )
        self.assertEqual(
            revisor['recuperada'],
            ['S’ha recuperat la revisió en curs de les carpetes de l’expedient · 2 fets.', ['U-9'], 0],
        )

    def test_with_the_folders_save_review_stores_it_on_the_server_and_export_downloads_it(self):
        # T-019 (RF-027): «Desa supervisió» desa la revisió a la carpeta «revisio» i no baixa res.
        desa = self.out['desaCarpetes']
        self.assertEqual(desa['mentre'], 'Desant la supervisió a les carpetes de l’expedient…')
        self.assertEqual(
            desa['desat'],
            {
                'out': 'Supervisió desada a la carpeta «revisio» de l’expedient, al servidor.',
                'peticions': ['PUT ../dades/revisio/revisio.json'],
                'baixades': [],
                'botons': ['Desa supervisió', 'Exporta el registre de supervisió'],
            },
        )
        # Baixar el registre, el que feia el botó, és ara un botó d’exportació (RF-022).
        self.assertEqual(desa['exporta'], ['premut', ['registre-supervisio.json']])
        # Abans de substituir la revisió, el pont diu quin botó en conserva una còpia.
        self.assertIn('Fes servir abans «Exporta el registre de supervisió» si la vols conservar.', desa['pregunta'])
        self.assertEqual(
            desa['noDesat'],
            'No s’ha pogut desar revisio/revisio.json a les carpetes de l’expedient: el servidor ha respost 500.',
        )
        self.assertEqual(
            self.out['desaBuida'], {'out': 'No hi ha cap revisió carregada per desar.', 'peticions': [], 'baixades': []}
        )

    def test_the_pipeline_shows_the_route_of_the_folders_and_where_to_evaluate_next(self):
        # T-020 (RF-023, RF-027): el pipeline llegeix l’expedient de les carpetes en obrir-se.
        pipeline = self.out['pipeline']
        carpetes = pipeline['carpetes']
        self.assertEqual(
            carpetes['status'], 'Recorregut de les carpetes de l’expedient: 3 mòduls avaluats, un desfasat.'
        )
        self.assertEqual(
            re.findall(r'<div class="module( \w+)?"><strong>(M\d\d)</strong>', carpetes['ruta']),
            [(' ready', 'M00'), (' ready', 'M01'), (' stop', 'M06'), ('', 'M02')],
        )
        self.assertIn('M05 no és a l’expedient', carpetes['ruta'])
        self.assertIn('3 de 20', carpetes['resum'])
        self.assertIn('EXP-DEMO-2026-001', carpetes['resum'])
        # Com continuar: a la pàgina de l’expedient, al navegador (RF-026). L’ordre de terminal queda plegada.
        self.assertEqual(
            carpetes['continua'],
            [
                'Avalua M02 a la ',
                ['pàgina de l’expedient', '../motor/index.html', 'function'],
                ', aquí al navegador, sense línia d’ordres.',
            ],
        )
        self.assertEqual((carpetes['obert'], carpetes['davant']), (False, True))
        # Cap pas del circuit no és el pipeline.
        self.assertEqual(pipeline['barra'], ['', '', ''])
        # Un fitxer carregat es mostra com abans, i «Neteja» torna al recorregut de l’expedient.
        self.assertTrue(pipeline['fitxer'])
        self.assertEqual(pipeline['neteja'], carpetes)

    def test_the_pipeline_without_evaluated_modules_says_where_to_start(self):
        buit = self.out['pipeline']['buit']
        self.assertEqual(buit['status'], 'Cap mòdul avaluat a les carpetes de l’expedient.')
        self.assertIn('encara no té cap mòdul avaluat', buit['ruta'])
        self.assertEqual(
            buit['continua'],
            [
                'Comença pel ',
                ['formulari', '../formulari/index.html', 'function'],
                ', o posa l’expedient sintètic a la ',
                ['pàgina de l’expedient', '../motor/index.html', 'function'],
                ' i avalua’l, aquí al navegador.',
            ],
        )
        self.assertEqual(self.out['pipeline']['pestanya'], 'Cap mòdul avaluat en aquesta pestanya.')

    def test_in_the_tab_save_review_keeps_downloading_the_record(self):
        # T-019: sense les carpetes, baixar el registre és l’única manera de conservar la revisió.
        pestanya = self.out['desaPestanya']
        self.assertEqual((pestanya['baixades'], pestanya['exporta']), (['registre-supervisio.json'], 'sense botó'))
        self.assertIn('Fes servir abans «Desa supervisió» si la vols conservar.', pestanya['pregunta'])


if __name__ == '__main__':
    unittest.main()
