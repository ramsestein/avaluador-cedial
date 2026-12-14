"""El que el revisor exporta ha de ser acceptat pel motor, i una revisió no pot perdre ni inventar dades.

Carrega el revisor real (amb `identitat-m06.js`, com la pàgina) sobre un DOM fals i passa les entrades exportades
pels validadors del motor. El DOM fals no té files de fets: les edicions es fan sobre l’estat (`snapshot`).
"""

import json
import subprocess
import unittest
from pathlib import Path

from motor_cedial import m04, m05, m06

ROOT = Path(__file__).resolve().parents[1]

NODE = r'''
const fs=require('fs'),vm=require('vm');
const element=()=>({value:'',textContent:'',innerHTML:'',className:'',style:{},dataset:{},querySelector:()=>element(),
  querySelectorAll:()=>[],append:()=>{},remove:()=>{},addEventListener:()=>{},click:()=>{}});
const elements={};let evidences=[];
const evidenceRow=e=>({remove:()=>{},querySelector:s=>({value:e[{'.eid':'id','.eref':'referencia','.eloc':'localitzador'}[s]]||''})});
global.window={};
global.document={getElementById:id=>elements[id]||(elements[id]=element()),createElement:()=>element(),
  querySelectorAll:s=>s==='.evidence'?evidences.map(evidenceRow):[]};
for(const file of ['cataleg-fets.js','m06-cribratge.js','criteris-rols.js','actors-rols.js','guia-extraccio.js'])
  vm.runInThisContext(fs.readFileSync('revisor/'+file,'utf8'));
vm.runInThisContext(fs.readFileSync('revisor/index.html','utf8').match(/<script>\r?\n([\s\S]*?)\r?\n<\/script>/)[1]);
vm.runInThisContext(fs.readFileSync('revisor/identitat-m06.js','utf8'));
const c=window.CEDIAL_REVISOR_CONTRACT;
const read=file=>JSON.parse(fs.readFileSync(file,'utf8'));
const copy=value=>JSON.parse(JSON.stringify(value));
// Carrega un fitxer com ho fa la pàgina; les evidències i la capçalera es llegeixen dels controls.
function open(value,reviewer,date,list){c.load(value);evidences=list||value.evidencies||[];
  if(reviewer!==undefined){elements.reviewer.value=reviewer;elements.reviewDate.value=date}}
const verify=(key,value)=>{const facts=c.snapshot();facts[key]={...facts[key],valor:value,estat:'verificat',evidencies:['E01'],justificacio:'Contrastat amb la documentació.'}};
const E01=[{id:'E01',referencia:'Memòria funcional sintètica',localitzador:'§3'}];
const out={};

// --- Formulari → M05 -------------------------------------------------------------------------------------
open(read('exemples/formulari-peticionari-complet-sintetic.json'),'REVISOR-PROVA','2026-12-04',E01);
out.structuredErrors=c.validateReviewed(c.build()).filter(error=>/cal un objecte JSON|cal una llista/.test(error));
out.missingBefore=c.missingM05ExportFields().length;
const standalone={unitat_delimitada:true,finalitat_coherent:true,es_software:true,cas_especial:false,finalitat_medica_propia:true,
  accessori:false,control_dispositiu:false,accio_mes_enlla:true,benefici_individual:true,finalitat_mdr:true};
Object.entries(standalone).forEach(([key,value])=>verify(key,value));
out.requiredStandalone=c.m05RequiredFacts();
out.missingStandalone=c.missingM05ExportFields();
out.m05Standalone=c.buildM05();
verify('control_dispositiu',true);
out.requiredControl=c.m05RequiredFacts();
out.missingControl=c.missingM05ExportFields();
verify('regim_combinacio_clar',true);
out.m05Control=c.buildM05();
verify('finalitat_medica_propia',false);verify('control_dispositiu',false);verify('accessori',true);verify('finalitat_mdr',false);
out.requiredAccessory=c.m05RequiredFacts();
verify('regim_dispositiu','MDR');verify('relacio_dispositiu','accessori');
out.m05Accessory=c.buildM05();

// --- Preguntes que el peticionari ha deixat en blanc ------------------------------------------------------
open({format:'cedial-formulari-preparacio-1.0',identitat:{expedient:'EXP-V',unitat_id:'U-V'},respostes:{Q03:{declaracio:'si'}}});
out.seeded=Object.fromEntries(Object.entries(c.snapshot()).map(([key,fact])=>[key,fact.estat]));

// --- M06: registre desat i tornat a carregar, i fets pendents ---------------------------------------------
const diagnostic=read('exemples/M06/diagnostic-III.json');
open(diagnostic,'','');
out.m06Direct=c.buildM06();
const registre={tipus:'registre-supervisio-cedial-1.0',font:diagnostic,entrada_revisada:c.build()};
open(copy(registre),undefined,undefined,diagnostic.evidencies);
out.m06AfterReload=c.buildM06();
open(read('exemples/M06/impacte-pendent.json'),'R-PROVA','2026-12-05');
out.m06Pending=c.buildM06();

// --- M06: el cribratge segueix els fets, i una derivació automàtica no es torna excepció ------------------
const stale=copy(diagnostic);stale.cribratge={MDR:{}};stale.fets.decisio_diagnostic_terapia={valor:null,estat:'desconegut'};
open(stale,'','');
out.screenBefore=c.snapshot().cribratge_mdr.valor['11a'].estat;
c.snapshot().decisio_diagnostic_terapia=copy(diagnostic.fets.decisio_diagnostic_terapia);
out.screenAfter=c.build().fets.cribratge_mdr.valor['11a'];
const contradictory=copy(diagnostic);
contradictory.cribratge.MDR['15']={valor:null,estat:'contradictori',evidencies:[],justificacio:'La derivació depèn de fets contradictoris.'};
open(contradictory,'','');
out.reloadedAutomaticRow=c.snapshot().cribratge_mdr.valor['15'];

// --- M06: una fila que el revisor deixa «Pendent» sobreviu a exportar l’entrada i tornar-la a carregar ------
// L’entrada del motor no pot portar «manual_override»: la fila s’ha de reconèixer pel que conté.
const derivedOnly=copy(diagnostic);derivedOnly.cribratge={MDR:{}};
const evidenceId=diagnostic.evidencies[0].id;
const pendingRows={
  '15':{valor:null,estat:'desconegut',evidencies:[evidenceId],revisor:'R-PROVA',data_revisio:'2026-12-05',
    justificacio:'Cal el manual d’ús per descartar la finalitat anticonceptiva.',manual_override:true},
  '22':{valor:null,estat:'desconegut',evidencies:[],revisor:'',data_revisio:'',justificacio:'',manual_override:true},
  // Amb la nota que hi escriu la derivació: en una entrada exportada només la distingeix la signatura del revisor.
  '13':{valor:null,estat:'desconegut',evidencies:[],revisor:'',data_revisio:'',
    justificacio:'Pendent de revisar els fets necessaris per derivar aquesta regla.',manual_override:true}};
open(derivedOnly,'R-PROVA','2026-12-05');
out.pendingBase=c.buildM06();
Object.assign(c.snapshot().cribratge_mdr.valor,copy(pendingRows));
out.pendingExported=c.buildM06();
open(copy(out.pendingExported),'R-PROVA','2026-12-05');
out.pendingReloadedRows=copy(c.snapshot().cribratge_mdr.valor);
out.pendingReexported=c.buildM06();
// …i una fila pendent que ha escrit la derivació continua seguint els fets després de la mateixa anada i tornada.
const waiting=copy(derivedOnly);waiting.fets.decisio_diagnostic_terapia={valor:null,estat:'desconegut'};
open(waiting,'R-PROVA','2026-12-05');
out.automaticPendingExported=c.buildM06().cribratge.MDR['11a'];
open(copy(c.buildM06()),'R-PROVA','2026-12-05');
c.snapshot().decisio_diagnostic_terapia=copy(diagnostic.fets.decisio_diagnostic_terapia);
out.automaticPendingAfterFact=c.build().fets.cribratge_mdr.valor['11a'];

// --- Metadades de revisió, data d’avaluació i context d’una entrada M05 carregada -------------------------
const m05Entry=read('exemples/M05/diagnostic-sintetic.json');
const withContext={...copy(m05Entry),context:{fase:'pilot',us_intern:true}};
open(withContext,'R-NOU','2026-12-05');
out.original={revisor:m05Entry.fets.es_software.revisor,data_revisio:m05Entry.fets.es_software.data_revisio,data_avaluacio:m05Entry.data_avaluacio};
out.m05Untouched=c.buildM05();
c.snapshot().es_software.justificacio+=' Revisat de nou.';
out.m05Edited=c.buildM05();

// --- Resultats del motor i fitxers defectuosos ------------------------------------------------------------
open({modul:'M06',estat:'pendent_informacio',preguntes_pendents:[{fet:'impacte_mort_irreversible',preguntes:['M06-Q06'],tipus:'pendent'}]});
out.resultFacts=Object.keys(c.snapshot());
open(diagnostic,'','');
const before=Object.keys(c.snapshot()).join();
out.nonObjects=[[1,2],'text',null,7].map(value=>{try{c.load(value);return 'acceptat'}catch(error){return 'rebutjat'}});
out.sessionKept=Object.keys(c.snapshot()).join()===before;
try{c.load({format:'cedial-formulari-preparacio-1.0',identitat:{unitat_id:'U-B'},respostes:{Q04:null,Q05:'text'},fets:{x:null},evidencies:'cap'});out.tolerant=true}
catch(error){out.tolerant=error.message}

// --- M04: la llista d’evidències també es valida abans d’exportar -----------------------------------------
const actors=read('exemples/M04/formulari-revisat-actors.json');
open(actors,undefined,undefined,[...actors.evidencies,{id:'E-NOVA',referencia:'',localitzador:''}]);
elements.exportM04.onclick();
out.m04BadEvidence=elements.out.textContent;
evidences=actors.evidencies;
out.m04=c.buildM04();
process.stdout.write(JSON.stringify(out));
'''

M05_FACTS = {
    'unitat_delimitada',
    'finalitat_coherent',
    'es_software',
    'cas_especial',
    'finalitat_medica_propia',
    'accessori',
    'control_dispositiu',
    'regim_dispositiu',
    'relacio_dispositiu',
    'regim_combinacio_clar',
    'accio_mes_enlla',
    'benefici_individual',
    'finalitat_mdr',
    'previ_comparable',
}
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


class RevisorExportacionsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        result = subprocess.run(
            ['node', '-e', NODE], cwd=ROOT, capture_output=True, text=True, encoding='utf-8', check=True
        )
        cls.out = json.loads(result.stdout)

    def test_free_text_declarations_do_not_block_the_exports(self):
        self.assertEqual(self.out['structuredErrors'], [])

    def test_m05_checklist_follows_the_route_the_engine_reads(self):
        device = {'regim_dispositiu', 'relacio_dispositiu', 'regim_combinacio_clar', 'previ_comparable'}
        self.assertGreater(self.out['missingBefore'], 0)
        self.assertEqual(set(self.out['requiredStandalone']), M05_FACTS - device)
        self.assertEqual(self.out['missingStandalone'], [])
        self.assertEqual(set(self.out['requiredControl']), M05_FACTS - device | {'regim_combinacio_clar'})
        self.assertTrue(any(item.startswith('regim_combinacio_clar') for item in self.out['missingControl']))
        self.assertEqual(
            set(self.out['requiredAccessory']), M05_FACTS - device | {'regim_dispositiu', 'relacio_dispositiu'}
        )

    def test_m05_exports_are_resolved_by_the_engine(self):
        expected = {
            'm05Standalone': ('mdsw_propi', 'MDR'),
            'm05Control': ('mdsw_propi', 'MDR'),
            'm05Accessory': ('accessori', 'MDR'),
        }
        for name, (qualification, regime) in expected.items():
            with self.subTest(entrada=name):
                result = m05.evaluate(self.out[name])
                self.assertEqual(
                    (result['estat'], result['qualificacio'], result['regim']), ('resolt', qualification, regime)
                )
                self.assertEqual(result['mancances'], [])

    def test_unanswered_questions_still_get_a_review_row(self):
        seeded = self.out['seeded']
        self.assertLessEqual(M05_FACTS | {'Q02'}, set(seeded))
        self.assertEqual(seeded['cas_especial'], 'desconegut')
        self.assertEqual(seeded['accessori'], 'desconegut')

    def test_m06_export_keeps_only_contract_fields_after_a_saved_review(self):
        direct, reloaded = self.out['m06Direct'], self.out['m06AfterReload']
        self.assertLessEqual(M06_KEYS, set(reloaded))
        self.assertLessEqual(set(reloaded), M06_KEYS | {'dispositiu_controlat', 'classe_previa'})
        self.assertEqual(m06.evaluate(reloaded)['classe_proposada'], m06.evaluate(direct)['classe_proposada'])
        self.assertEqual(m06.evaluate(direct)['estat'], 'resolt')

    def test_m06_export_with_pending_facts_is_accepted_by_the_engine(self):
        entry = self.out['m06Pending']
        self.assertNotIn('justificacio', entry['fets']['impacte_mort_irreversible'])
        self.assertEqual(m06.evaluate(entry)['estat'], 'pendent_informacio')

    def test_screening_follows_the_facts_and_automatic_rows_are_not_exceptions(self):
        self.assertEqual(self.out['screenBefore'], 'desconegut')
        self.assertEqual((self.out['screenAfter']['estat'], self.out['screenAfter']['valor']), ('derivat', 'aplicable'))
        row = self.out['reloadedAutomaticRow']
        self.assertEqual(row['estat'], 'derivat')
        self.assertNotIn('manual_override', row)

    def test_a_row_left_pending_by_the_reviewer_survives_export_and_reload(self):
        base, exported, again = self.out['pendingBase'], self.out['pendingExported'], self.out['pendingReexported']
        # Sense l’excepció, el motor resol; amb una regla pendent, no pot resoldre.
        self.assertEqual(m06.evaluate(base)['estat'], 'resolt')
        self.assertEqual(m06.evaluate(exported)['estat'], 'pendent_informacio')
        for rule in ['13', '15', '22']:
            with self.subTest(regla=rule):
                self.assertNotIn('manual_override', exported['cribratge']['MDR'][rule])
                reloaded = self.out['pendingReloadedRows'][rule]
                self.assertEqual(
                    (reloaded['estat'], reloaded['valor'], reloaded.get('manual_override')), ('desconegut', None, True)
                )
                self.assertEqual(again['cribratge']['MDR'][rule], exported['cribratge']['MDR'][rule])
        row = again['cribratge']['MDR']['15']
        self.assertEqual(row['justificacio'], 'Cal el manual d’ús per descartar la finalitat anticonceptiva.')
        self.assertEqual(len(row['evidencies']), 1)
        self.assertEqual(m06.evaluate(again)['estat'], 'pendent_informacio')
        # Les altres files no s’han tornat excepcions.
        others = [rule for rule, item in self.out['pendingReloadedRows'].items() if item.get('manual_override')]
        self.assertEqual(sorted(others), ['13', '15', '22'])

    def test_a_pending_row_written_by_the_derivation_still_follows_the_facts_after_reload(self):
        self.assertEqual(self.out['automaticPendingExported']['estat'], 'desconegut')
        row = self.out['automaticPendingAfterFact']
        self.assertEqual((row['estat'], row['valor']), ('derivat', 'aplicable'))
        self.assertNotIn('manual_override', row)

    def test_loaded_review_metadata_is_kept_until_the_fact_is_edited(self):
        original, untouched, edited = self.out['original'], self.out['m05Untouched'], self.out['m05Edited']
        self.assertEqual(untouched['fets']['es_software']['revisor'], original['revisor'])
        self.assertEqual(untouched['fets']['es_software']['data_revisio'], original['data_revisio'])
        self.assertEqual(untouched['data_avaluacio'], original['data_avaluacio'])
        self.assertEqual(untouched['context'], {'fase': 'pilot', 'us_intern': True})
        self.assertEqual(edited['fets']['es_software']['revisor'], 'R-NOU')
        self.assertEqual(edited['fets']['es_software']['data_revisio'], '2026-12-05')
        # Una revisió posterior mou la data d’avaluació: el motor rebutja revisions datades després de l’avaluació.
        self.assertEqual(edited['data_avaluacio'], '2026-12-05')
        self.assertEqual(edited['fets']['finalitat_mdr']['revisor'], original['revisor'])
        m05.validate(untouched)
        m05.validate(edited)

    def test_engine_results_and_defective_files_do_not_corrupt_the_session(self):
        self.assertIn('impacte_mort_irreversible', self.out['resultFacts'])
        self.assertNotIn('0', self.out['resultFacts'])
        self.assertEqual(self.out['nonObjects'], ['rebutjat'] * 4)
        self.assertTrue(self.out['sessionKept'])
        self.assertIs(self.out['tolerant'], True)

    def test_m04_export_validates_the_evidence_list(self):
        self.assertTrue(
            self.out['m04BadEvidence'].startswith('No es pot exportar M04: Evidència incompleta o duplicada: E-NOVA'),
            self.out['m04BadEvidence'],
        )
        self.assertEqual(m04.evaluate(self.out['m04'])['estat'], 'resolt')


if __name__ == '__main__':
    unittest.main()
