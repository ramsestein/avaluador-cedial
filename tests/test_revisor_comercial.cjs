// Executar amb: node tests/test_revisor_comercial.cjs
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const root = path.resolve(__dirname, '..');

function reviewer(sessionStorage) {
  const elements = {}, downloads = [], events = {};
  function element() {
    const controls = {};
    let markup = '';
    return {
      value:'', textContent:'', style:{}, dataset:{}, children:[], listeners:{},
      get innerHTML(){ return markup; },
      set innerHTML(value){ markup = value; for (const key of Object.keys(controls)) delete controls[key]; },
      append(child){ this.children.push(child); },
      remove(){ for (const node of Object.values(elements)) node.children = node.children.filter(child => child !== this); },
      findControl(selector){
        if (controls[selector]) return controls[selector];
        for (const child of Object.values(controls)) {
          const found = child.findControl(selector);
          if (found) return found;
        }
        return null;
      },
      querySelector(selector){
        const found = this.findControl(selector);
        if (found) return found;
        const control = element();
        const match = this.innerHTML.match(new RegExp('class="'+selector.slice(1)+'" value="([^"]*)"'));
        if (match) control.value = match[1];
        controls[selector] = control;
        return control;
      },
      querySelectorAll(selector){
        if (selector === '.m19-ai-actor') return [...this.innerHTML.matchAll(/<article class="m19-ai-actor">([\s\S]*?)<\/article>/g)].map(([,markup]) => {
          const row = element(); row.innerHTML = markup; return row;
        });
        if (selector === '[data-m19-ai-actor]') {
          const inputs = [...this.innerHTML.matchAll(/<input\b[^>]*data-m19-ai-actor="([^"]+)"[^>]*value="([^"]*)"/g)].map(([,key,value]) => ({dataset:{m19AiActor:key},value}));
          const selectedRole = this.innerHTML.match(/<option value="([^"]+)" selected>/);
          if (selectedRole) inputs.push({dataset:{m19AiActor:'rol_declarat'},value:selectedRole[1]});
          return inputs;
        }
        return [];
      }, addEventListener(type,handler){ this.listeners[type]=handler; }, insertBefore(){},
      click(){ downloads.push({name:this.download, blob:blobs.get(this.href)}); }
    };
  }
  const blobs = new Map();
  const sandbox = {
    window:{sessionStorage,addEventListener:(type,handler) => { events[type] = handler; }}, Blob,
    atob:require('node:buffer').atob,
    document:{
      body:{appendChild(){}},
      getElementById:id => elements[id] ||= element(),
      createElement:() => element(),
      querySelectorAll:selector => selector === '.evidence' ? elements.evidences?.children || [] : [],
      addEventListener:(type,handler) => { events[type] = handler; }
    },
    URL:{createObjectURL(blob){ const id = 'blob:'+blobs.size; blobs.set(id, blob); return id; }, revokeObjectURL(){}},
    setTimeout:callback => callback(),
    clearTimeout(){},
    FileReader:class {
      readAsText(file){ this.result = file.content; this.onload(); }
      readAsDataURL(file){ this.result = file.dataUrl; this.onload(); }
    }
  };
  vm.createContext(sandbox);
  for (const name of ['cataleg-fets.js','m06-cribratge.js','criteris-rols.js','actors-rols.js','guia-extraccio.js']) {
    vm.runInContext(fs.readFileSync(path.join(root, 'revisor', name), 'utf8'), sandbox);
  }
  const html = fs.readFileSync(path.join(root, 'revisor/index.html'), 'utf8');
  vm.runInContext(html.match(/<script>\r?\n([\s\S]*?)\r?\n<\/script>/)[1], sandbox);
  vm.runInContext(fs.readFileSync(path.join(root, 'revisor/identitat-m06.js'), 'utf8'), sandbox);
  vm.runInContext(fs.readFileSync(path.join(root, 'revisor/esborrany-sessio.js'), 'utf8'), sandbox);
  return {contract:sandbox.window.CEDIAL_REVISOR_CONTRACT, elements, downloads, events};
}
const plain = value => JSON.parse(JSON.stringify(value));
const classificationCodes = [
  'alt_risc_annex_i', 'alt_risc_annex_iii',
  'baix_risc_annex_iii_exclos_proveidor', 'baix_risc_mdr_ivdr_classe_i_a',
  'baix_risc', 'no_es_pot_determinar'
];
function assertAllClassificationsAvailable(questions) {
  const options = questions.querySelector('.ai-regulatory-classification').innerHTML;
  assert.match(options,/<option value="">Pendent de revisar<\/option>/);
  for (const code of classificationCodes) assert.ok(options.includes(`<option value="${code}">`), code);
}
const document = {nom:'conformitat.pdf',tipus:'application/pdf',mida_bytes:1234,modificat:'2026-11-18T08:00:00Z'};
const preparation = {
  format:'cedial-formulari-preparacio-1.0',estat:'declaracions_pendents_de_revisio',
  identitat:{expedient:'F-COM01',unitat_id:'Institut de prova',tipus_software:'software_comercialitzat_codi_obert',
    tipus_peticio_comercial:'avaluacio_solucio_comercial_previa_compra_contractacio',
    solucio:'Software de prova',versio:'1.2',funcio:null,nom_fabricant:'Fabricant de prova',
    finalitat:'Suport assistencial',context_us:'Ús professional',annex_i_ai_act:true,
    annex_iii_ai_act:null,url_oficial_producte:'https://example.org/producte',udi_di_producte:'UDI-TEST-01',enllac_eudamed:'https://example.org/eudamed/device'},
  contactes_empresa:[{nom_cognoms:'Contacte de prova',correu_electronic:'contacte@example.org',posicio:'Suport'}],
  agents_economics:[
    {actor_id_srn:'ES-MF-000000001',enllac_eudamed:'https://example.org/actor',rol:'fabricant'},
    {actor_id_srn:'ES-MF-000046245',enllac_eudamed:'https://example.org/representant',rol:'representant_autoritzat'}
  ],
  documents:{declaracio_conformitat:document,instruccions_us:{...document,nom:'instruccions.pdf'},
    altres_documents:[{nom_document:'Fitxa tècnica',fitxer:{...document,nom:'fitxa.pdf'}}]},
  annex_iii:null,mes_informacio_software:null,respostes:{},notes:'Nota original',
  revisio_comercial:{actors_ia:{versio:'2.2',actors:[{
    identificador_agent_economic:'Q0802070C',enllac:'https://www.clinicbarcelona.org/',
    nom:'Consorci Hospital Clínic de Barcelona',rol_declarat:'desplegador'
  }]}},
  revisio:{revisor:'',data:'',estat:'no_validada'},camp_futur:{conservar:true}
};

async function run() {
  const {contract:c, elements:e, downloads} = reviewer();
  // Es prova el mateix lector de fitxers que utilitza la pàgina, amb el pegat M06 actiu.
  e.file.onchange({target:{files:[{name:'comercial.json',content:JSON.stringify(preparation)}]}});
  assert.match(e.status.textContent,/Software comercialitzat o codi obert/);
  assert.equal(e['commercial-review'].hidden,false);
  assert.equal(e['commercial-assessment'].hidden,false);
  assert.equal(e['commercial-actor-role-assignment'].hidden,false);
  assert.match(e['commercial-actor-role-assignment'].innerHTML,/Actors de la Llei d’IA/);
  assert.match(e['commercial-actor-role-assignment'].innerHTML,/m19-ai-actors-list/);
  assert.match(e['commercial-actor-role-assignment'].innerHTML,/m19-ai-actor-title/);
  assert.match(e['commercial-actor-role-assignment'].innerHTML,/m19-ai-actor-role-chip/);
  assert.match(e['commercial-actor-role-assignment'].innerHTML,/data-m19-ai-actor-remove/);
  assert.match(e['commercial-actor-role-assignment'].innerHTML,/data-m19-ai-actor-add/);
  assert.match(e['commercial-actor-role-assignment'].innerHTML,/Afegeix un actor/);
  assert.match(e['commercial-actor-role-assignment'].innerHTML,/Com l’he d’emplenar\?/);
  assert.match(e['commercial-actor-role-assignment'].innerHTML,/Annex I o de l’Annex III/);
  assert.match(e['commercial-actor-role-assignment'].innerHTML,/exactament un/);
  assert.match(e['commercial-actor-role-assignment'].innerHTML,/proveïdor/);
  assert.match(e['commercial-actor-role-assignment'].innerHTML,/representant_autoritzat/);
  assert.match(e['commercial-actor-role-assignment'].innerHTML,/Importador/);
  assert.match(e['commercial-actor-role-assignment'].innerHTML,/Distribuïdor/);
  assert.match(e['commercial-actor-role-assignment'].innerHTML,/Fabricant/);
  assert.doesNotMatch(e['commercial-actor-role-assignment'].innerHTML,/select disabled data-m19-ai-actor="rol_declarat"/);
  assert.match(e['commercial-actor-role-assignment'].innerHTML,/ES-MF-000000001/);
  assert.match(e['commercial-actor-role-assignment'].innerHTML,/https:\/\/example.org\/actor/);
  assert.match(e['commercial-actor-role-assignment'].innerHTML,/ES-MF-000046245/);
  assert.match(e['commercial-actor-role-assignment'].innerHTML,/https:\/\/example.org\/representant/);
  assert.match(e['commercial-actor-role-assignment'].innerHTML,/<option value="representant_autoritzat" selected>Representant autoritzat<\/option>/);
  assert.match(e['commercial-actor-role-assignment'].innerHTML,/<option value="proveidor" selected>Proveïdor<\/option>/);
  assert.match(e['commercial-actor-role-assignment'].innerHTML,/Consorci Hospital Clínic de Barcelona/);
  assert.match(e['commercial-actor-role-assignment'].innerHTML,/Q0802070C/);
  assert.match(e['commercial-actor-role-assignment'].innerHTML,/https:\/\/www\.clinicbarcelona\.org\//);
  assert.match(e['commercial-actor-role-assignment'].innerHTML,/<option value="desplegador" selected>Desplegador<\/option>/);
  assert.equal(e.factCount.hidden,true);
  assert.match(e['commercial-review-case'].textContent,/Annex I/);
  assert.match(e['commercial-questions'].innerHTML,/Declaració UE de conformitat/);
  assert.match(e['commercial-questions'].innerHTML,/Fabricant \(agent econòmic\)/);
  assert.match(e['commercial-questions'].innerHTML,/ES-MF-000000001/);
  assert.match(e['commercial-questions'].innerHTML,/Què has de determinar\?/);
  assert.match(e['commercial-questions'].innerHTML,/Basic UDI-DI/i);
  assert.match(e['commercial-questions'].innerHTML,/Instruccions d’ús/);
  assert.match(e['commercial-questions'].innerHTML,/E02 · INSTRUCCIONS D’ÚS/);
  assert.match(e['commercial-questions'].innerHTML,/El nom de l’organització/);
  assert.match(e['commercial-questions'].innerHTML,/Informació del producte a EUDAMED/);
  assert.match(e['commercial-questions'].innerHTML,/Reglament \(UE\) 2017\/745/);
  assert.match(e['commercial-questions'].innerHTML,/Reglament \(UE\) 2017\/746/);
  assert.match(e['commercial-questions'].innerHTML,/Classificació reguladora d’IA/);
  assert.match(e['commercial-questions'].innerHTML,/<option value="alt_risc_annex_i">Alt risc \(Annex I\)<\/option>/);
  assertAllClassificationsAvailable(e['commercial-questions']);
  assert.ok(e['commercial-questions'].innerHTML.indexOf('Revisió de la classificació declarada') <
    e['commercial-questions'].innerHTML.indexOf('Classificació reguladora d’IA'));
  assert.equal((e['commercial-questions'].innerHTML.match(/<select/g)||[]).length,6);
  assert.equal((e['commercial-questions'].innerHTML.match(/<input/g)||[]).length,2);
  assert.ok(!e['commercial-questions'].innerHTML.includes('<textarea'));
  assert.equal(e['general-facts'].hidden,true);
  assert.equal(e['unit-identity'].hidden,true);
  assert.deepEqual(Object.keys(c.snapshot()),[]);
  assert.match(e['commercial-summary'].innerHTML,/Fabricant de prova/);
  assert.match(e['commercial-summary'].innerHTML,/contacte@example.org/);
  assert.doesNotMatch(e['commercial-summary'].innerHTML,/conformitat.pdf|instruccions.pdf|Fitxa tècnica|fitxa.pdf|Mida en bytes/);
  assert.match(e.evidences.children[0].innerHTML,/conformitat.pdf/);
  assert.match(e.evidences.children[1].innerHTML,/instruccions.pdf/);
  assert.equal(e['u-id'].value,'F-COM01');
  for (const id of ['exportM04','exportM05','exportM06']) {
    assert.equal(e[id].hidden,true);
    assert.equal(e[id].disabled,true);
    if (e[id].onclick) e[id].onclick();
    else e[id].listeners.click({preventDefault(){}});
    assert.match(e.out.textContent,/ruta de software comercialitzat/);
  }
  for (const builder of ['buildM04','buildM05','buildM06']) assert.throws(() => c[builder](),/ruta de software comercialitzat/);
  const output = plain(c.build());
  for (const key of ['identitat','contactes_empresa','agents_economics','documents','respostes','camp_futur']) {
    assert.deepEqual(output[key],preparation[key]);
  }
  assert.deepEqual(output.ruta_revisio,{id:'software_comercialitzat_codi_obert',versio:'1.0'});
  assert.deepEqual(output.revisio_comercial.entrades,{});
  assert.equal(output.revisio_comercial.actors_ia.versio,'2.2');
  assert.deepEqual(output.revisio_comercial.actors_ia.actors.map(actor=>actor.rol_declarat),['proveidor','desplegador','representant_autoritzat']);
  assert.equal(output.revisio_comercial.actors_ia.actors[1].identificador_agent_economic,'Q0802070C');
  assert.equal(output.revisio_comercial.actors_ia.actors[2].identificador_agent_economic,'ES-MF-000046245');
  assert.equal(output.revisio.estat,'pendent');
  assert.equal(output.fets,undefined);
  assert.deepEqual(plain(c.validateReviewed(output)),[]);
  assert.equal(preparation.ruta_revisio,undefined);

  // La validació documental conserva els valors extrets i la seva evidència.
  const questions=e['commercial-questions'];
  questions.querySelector('.dc-document-match').value='si';
  questions.querySelector('.ifu-document-match').value='si';
  questions.querySelector('.hospital-use-alignment').value='si';
  questions.querySelector('.eudamed-legislation').value='mdr';
  questions.querySelector('.eudamed-risk-class').value='IIa';
  questions.querySelector('.eudamed-basic-udi-di').value='BASIC-UDI-TEST-01';
  questions.querySelector('.eudamed-emdn-code').value='Z120402';
  questions.querySelector('.ai-regulatory-classification').value='alt_risc_annex_i';
  const withoutReviewer=plain(c.build());
  assert.match(c.validateReviewed(withoutReviewer).join(' '),/revisor i la data de revisió/);
  const downloadsBeforeIncompleteExport=downloads.length;
  e.export.onclick();
  assert.equal(downloads.length,downloadsBeforeIncompleteExport);
  assert.match(e.out.textContent,/No es pot exportar/);
  e.reviewer.value='Revisor documental';
  e.reviewDate.value='2026-11-19';
  const assessed=plain(c.build());
  const declarationAssessment=assessed.revisio_comercial.entrades.validacio_declaracio_conformitat;
  assert.equal(declarationAssessment.evidencia_id,'E01');
  assert.equal(declarationAssessment.estat,'complet');
  assert.deepEqual(declarationAssessment.evidencies,['E01']);
  assert.equal(declarationAssessment.document_correspon_producte,'si');
  assert.deepEqual(declarationAssessment.criteris_contrast,['producte','fabricant','classificacio_risc','codi_emdn','eudamed']);
  assert.equal(declarationAssessment.referencia_producte.producte,'Software de prova');
  const instructionsAssessment=assessed.revisio_comercial.entrades.validacio_instruccions_us;
  assert.equal(instructionsAssessment.evidencia_id,'E02');
  assert.equal(instructionsAssessment.document_correspon_producte,'si');
  assert.equal(instructionsAssessment.estat,'complet');
  assert.deepEqual(instructionsAssessment.criteris_contrast,['etiqueta_producte','udi_di','versio','fabricant']);
  assert.deepEqual(instructionsAssessment.evidencies,['E02']);
  const hospitalUseAssessment=assessed.revisio_comercial.entrades.validacio_adequacio_us_hospitalari;
  assert.equal(hospitalUseAssessment.evidencia_id,'E02');
  assert.equal(hospitalUseAssessment.context_i_finalitat_alineats,'si');
  assert.equal(hospitalUseAssessment.estat,'complet');
  assert.deepEqual(hospitalUseAssessment.context_hospitalari,{finalitat:'Suport assistencial',context_us:'Ús professional'});
  const eudamedAssessment=assessed.revisio_comercial.entrades.informacio_eudamed_producte;
  assert.equal(eudamedAssessment.udi_di,'UDI-TEST-01');
  assert.equal(eudamedAssessment.legislacio_aplicable,'mdr');
  assert.equal(eudamedAssessment.classe_risc,'IIa');
  assert.equal(eudamedAssessment.basic_udi_di,'BASIC-UDI-TEST-01');
  assert.equal(eudamedAssessment.codi_emdn,'Z120402');
  assert.equal(eudamedAssessment.estat,'complet');
  const routeClassification=assessed.revisio_comercial.entrades.classificacio_via_reguladora_ia;
  assert.equal(routeClassification.classificacio,'alt_risc_annex_i');
  assert.equal(routeClassification.via,'annex_i');
  assert.equal(routeClassification.via_declarada,'annex_i');
  assert.equal(routeClassification.estat,'complet');
  assert.deepEqual(routeClassification.criteris_contrast,['declaracio_conformitat','certificat_organisme_notificat','instruccions_us','marcatge_ce','eudamed']);
  c.load(assessed);
  assert.equal(e['commercial-questions'].querySelector('.dc-document-match').value,'si');
  assert.equal(e['commercial-questions'].querySelector('.ifu-document-match').value,'si');
  assert.equal(e['commercial-questions'].querySelector('.hospital-use-alignment').value,'si');
  assert.equal(e['commercial-questions'].querySelector('.eudamed-legislation').value,'mdr');
  assert.equal(e['commercial-questions'].querySelector('.eudamed-risk-class').value,'IIa');
  assert.equal(e['commercial-questions'].querySelector('.eudamed-basic-udi-di').value,'BASIC-UDI-TEST-01');
  assert.equal(e['commercial-questions'].querySelector('.eudamed-emdn-code').value,'Z120402');
  assert.equal(e['commercial-questions'].querySelector('.ai-regulatory-classification').value,'alt_risc_annex_i');
  c.load({...assessed,revisio_comercial:{...assessed.revisio_comercial,entrades:{...assessed.revisio_comercial.entrades,
    classificacio_via_reguladora_ia:{...routeClassification,classificacio:'alt_risc_annex_iii'}}}});
  assert.equal(e['commercial-questions'].querySelector('.ai-regulatory-classification').value,'alt_risc_annex_iii');
  assert.equal(c.build().revisio_comercial.entrades.classificacio_via_reguladora_ia.classificacio,'alt_risc_annex_iii');
  c.load(assessed);
  e['commercial-questions'].querySelector('.eudamed-risk-class').value='I';
  e['commercial-questions'].querySelector('.self-classification-review').value='si';
  const classIReviewed=plain(c.build());
  const selfClassificationAssessment=classIReviewed.revisio_comercial.entrades.validacio_classificacio_sense_organisme_notificat;
  assert.equal(selfClassificationAssessment.legislacio_aplicable,'mdr');
  assert.equal(selfClassificationAssessment.classe_risc,'I');
  assert.equal(selfClassificationAssessment.classificacio_correcta,'si');
  assert.equal(selfClassificationAssessment.referencia_classificacio,'regla_11_annex_viii_mdr');
  c.load(classIReviewed);
  assert.equal(e['commercial-questions'].querySelector('.classification-question-card').hidden,false);
  assert.equal(e['commercial-questions'].querySelector('.self-classification-review').value,'si');
  const classIWithThirdParty={...assessed,revisio_comercial:{...assessed.revisio_comercial,entrades:{...assessed.revisio_comercial.entrades,
    informacio_eudamed_producte:{...eudamedAssessment,classe_risc:'I'},
    validacio_classificacio_sense_organisme_notificat:{versio:'1.0',legislacio_aplicable:'mdr',classe_risc:'I',classificacio_correcta:'si',estat:'complet',revisor:'Revisor documental',data_revisio:'2026-11-19'},
    validacio_avaluacio_conformitat_tercer_annex_i:{versio:'1.0',legislacio_aplicable:'mdr',classe_risc:'I',avaluacio_conformitat_tercer_exigida:'si',estat:'complet',revisor:'Revisor documental',data_revisio:'2026-11-19'},
    classificacio_via_reguladora_ia:{...routeClassification,classificacio:'alt_risc_annex_i'}}}};
  c.load(classIWithThirdParty);
  assert.equal(e['commercial-questions'].querySelector('.third-party-conformity-question-card').hidden,false);
  assert.equal(e['commercial-questions'].querySelector('.third-party-conformity-question-card')
    .querySelector('.third-party-conformity-question-control').querySelector('.third-party-conformity-review').value,'si');
  assert.equal(e['commercial-questions'].querySelector('.ai-regulatory-classification').value,'alt_risc_annex_i');
  const thirdPartyAssessment=plain(c.build()).revisio_comercial.entrades.validacio_avaluacio_conformitat_tercer_annex_i;
  assert.equal(thirdPartyAssessment.avaluacio_conformitat_tercer_exigida,'si');
  c.load(output);

  // Els documents declarats es registren amb ID estable i el títol del camp.
  assert.deepEqual(output.evidencies.map(item=>[item.id,item.referencia,item.localitzador]),[
    ['E01','DECLARACIÓ UE DE CONFORMITAT','conformitat.pdf'],
    ['E02','INSTRUCCIONS D’ÚS','instruccions.pdf'],
    ['E03','Fitxa tècnica','fitxa.pdf']
  ]);
  assert.equal(output.documents_evidencies.E01.camp_origen,'documents.declaracio_conformitat');
  // Un certificat addicional manté una evidència i una validació independents.
  const withCertificate={...preparation,documents:{...preparation.documents,
    certificat_ce_organisme_notificat:{...document,nom:'certificat-ce.pdf'}}};
  c.load(withCertificate);
  const certificateDraft=plain(c.build());
  const certificateEvidence=certificateDraft.evidencies.find(item=>item.referencia==='CERTIFICAT DE L’ORGANISME NOTIFICAT');
  assert.ok(certificateEvidence);
  assert.equal(certificateDraft.documents_evidencies[certificateEvidence.id].camp_origen,'documents.certificat_ce_organisme_notificat');
  assert.match(e['commercial-questions'].innerHTML,/Certificat de l’organisme notificat/);
  const classIWithValidCertificate={...withCertificate,revisio_comercial:{versio:'1.0',entrades:{
    informacio_eudamed_producte:{legislacio_aplicable:'mdr',classe_risc:'I'},
    validacio_certificat_ce_organisme_notificat:{document_correspon_producte:'si'}
  }}};
  c.load(classIWithValidCertificate);
  assert.equal(e['commercial-questions'].querySelector('.classification-question-card').hidden,false);
  c.load(withCertificate);
  e['commercial-questions'].querySelector('.cert-document-match').value='no';
  const certificateReviewed=plain(c.build());
  assert.equal(certificateReviewed.revisio_comercial.entrades.validacio_certificat_ce_organisme_notificat.evidencia_id,certificateEvidence.id);
  assert.equal(certificateReviewed.revisio_comercial.entrades.validacio_certificat_ce_organisme_notificat.document_correspon_producte,'no');
  c.load(certificateReviewed);
  assert.equal(e['commercial-questions'].querySelector('.cert-document-match').value,'no');
  c.load(output);
  assert.ok(!e['commercial-questions'].innerHTML.includes('certificate-validation-title'));
  const legacy=plain(c.prepareEvidenceEntry({...preparation,evidencies:[
    {id:'E01',referencia:'DECLARATION OF CONFORMITY',localitzador:'conformitat.pdf'}]}));
  assert.equal(legacy.evidencies.filter(item=>item.localitzador==='conformitat.pdf').length,1);
  assert.equal(legacy.documents_evidencies.E01.camp_origen,'documents.declaracio_conformitat');
  const duplicatedEvidence=plain(c.prepareEvidenceEntry({
    identitat:{tipus_software:'software_comercialitzat_codi_obert'},
    evidencies:[
      {id:'E01',referencia:'PRUEBA DOCUMENTO',localitzador:'prueba.docx'},
      {id:'E04',referencia:'PRUEBA DOCUMENTO',localitzador:'prueba.docx'}
    ],
    documents_evidencies:{
      E01:{origen:'sollicitant',camp_origen:'documents.altres_documents.0',fitxer:{...document,nom:'prueba.docx'}},
      E04:{origen:'sollicitant',camp_origen:'annex_iii.documents.altres_documents.0',fitxer:{...document,nom:'prueba.docx'}}
    },
    revisio_comercial:{entrades:{validacio_document:{evidencies:['E04']}}}
  }));
  assert.deepEqual(duplicatedEvidence.evidencies,[{id:'E01',referencia:'PRUEBA DOCUMENTO',localitzador:'prueba.docx'}]);
  assert.deepEqual(Object.keys(duplicatedEvidence.documents_evidencies),['E01']);
  assert.deepEqual(duplicatedEvidence.revisio_comercial.entrades.validacio_document.evidencies,['E01']);
  const duplicatedSources=plain(c.prepareEvidenceEntry({
    identitat:{tipus_software:'software_comercialitzat_codi_obert'},
    documents:{altres_documents:[{nom_document:'PRUEBA DOCUMENTO',fitxer:{...document,nom:'prueba.docx'}}]},
    annex_iii:{documents:{altres_documents:[{nom_document:'PRUEBA DOCUMENTO',fitxer:{...document,nom:'prueba.docx'}}]}}
  }));
  assert.deepEqual(duplicatedSources.evidencies,[{id:'E01',referencia:'PRUEBA DOCUMENTO',localitzador:'prueba.docx'}]);
  assert.equal(duplicatedSources.documents_evidencies.E01.camp_origen,'documents.altres_documents.0');
  const primaryDocumentsFirst=plain(c.prepareEvidenceEntry({
    identitat:{tipus_software:'software_comercialitzat_codi_obert'},
    documents:{altres_documents:[{nom_document:'PRUEBA DOCUMENTO',fitxer:{...document,nom:'prueba.docx'}}]},
    annex_iii:{documents:{
      declaracio_conformitat:{...document,nom:'conformitat.pdf'},
      instruccions_us:{...document,nom:'instruccions.pdf'}
    }}
  }));
  assert.deepEqual(primaryDocumentsFirst.evidencies.map(item=>item.id),['E01','E02','E03']);
  assert.deepEqual(primaryDocumentsFirst.evidencies.map(item=>item.referencia),['DECLARACIÓ UE DE CONFORMITAT','INSTRUCCIONS D’ÚS','PRUEBA DOCUMENTO']);
  assert.equal(primaryDocumentsFirst.documents_evidencies.E01.camp_origen,'annex_iii.documents.declaracio_conformitat');
  assert.equal(primaryDocumentsFirst.documents_evidencies.E03.camp_origen,'documents.altres_documents.0');
  const allCommercialDocuments=plain(c.prepareEvidenceEntry({
    identitat:{tipus_software:'software_comercialitzat_codi_obert'},
    evidencies:[
      {id:'E01',referencia:'PRUEBA DOCUMENTO',localitzador:'altre.pdf'},
      {id:'E02',referencia:'DECLARACIÓ UE DE CONFORMITAT',localitzador:'declaracio.pdf'},
      {id:'E03',referencia:'INSTRUCCIONS D’ÚS',localitzador:'instruccions.pdf'},
      {id:'E04',referencia:'CERTIFICAT DE L’ORGANISME NOTIFICAT',localitzador:'certificat.pdf'},
      {id:'E05',referencia:'PROTOCOL DEL CEIm',localitzador:'protocol.pdf'},
      {id:'E06',referencia:'DICTAMEN DEL CEIm',localitzador:'dictamen.pdf'}
    ],
    documents_evidencies:{
      E01:{origen:'sollicitant',camp_origen:'documents.altres_documents.0'},
      E02:{origen:'sollicitant',camp_origen:'annex_iii.documents.declaracio_conformitat'},
      E03:{origen:'sollicitant',camp_origen:'annex_iii.documents.instruccions_us'},
      E04:{origen:'sollicitant',camp_origen:'annex_iii.documents.certificat_ce_organisme_notificat'},
      E05:{origen:'sollicitant',camp_origen:'annex_iii.documents.protocol_ceim'},
      E06:{origen:'sollicitant',camp_origen:'annex_iii.documents.dictamen_ceim'}
    },
    revisio_comercial:{entrades:{validacio_document:{evidencia_id:'E04',evidencies:['E02','E01']}}}
  }));
  assert.deepEqual(allCommercialDocuments.evidencies.map(item=>[item.id,item.referencia]),[
    ['E01','DECLARACIÓ UE DE CONFORMITAT'],['E02','CERTIFICAT DE L’ORGANISME NOTIFICAT'],
    ['E03','INSTRUCCIONS D’ÚS'],['E04','PROTOCOL DEL CEIm'],['E05','DICTAMEN DEL CEIm'],['E06','PRUEBA DOCUMENTO']
  ]);
  assert.equal(allCommercialDocuments.documents_evidencies.E02.camp_origen,'annex_iii.documents.certificat_ce_organisme_notificat');
  assert.equal(allCommercialDocuments.revisio_comercial.entrades.validacio_document.evidencia_id,'E02');
  assert.deepEqual(allCommercialDocuments.revisio_comercial.entrades.validacio_document.evidencies,['E01','E06']);
  const excludedDocument=plain(c.prepareEvidenceEntry({
    identitat:{tipus_software:'software_comercialitzat_codi_obert'},
    evidencies:[{id:'E02',referencia:'DECLARACIÓ UE DE CONFORMITAT',localitzador:'declaracio.pdf'}],
    documents_evidencies:{E01:{origen:'revisor',exclos:true},E02:{origen:'sollicitant',camp_origen:'documents.declaracio_conformitat'}}
  }));
  assert.deepEqual(excludedDocument.evidencies.map(item=>item.id),['E01']);
  assert.equal(excludedDocument.documents_evidencies.E01.camp_origen,'documents.declaracio_conformitat');
  assert.equal(excludedDocument.documents_evidencies.E02.exclos,true);
  assert.deepEqual(plain(c.build().evidencies),output.evidencies);
  assert.equal(e.evidences.children.length,3);
  const importedCard=e.evidences.children[0];
  assert.match(importedCard.className,/evidence-imported/);
  assert.ok(!importedCard.innerHTML.includes('<input'));
  assert.ok(!importedCard.innerHTML.includes('class="remove"'));
  assert.ok(!importedCard.innerHTML.includes('class="efile"'));
  assert.equal(importedCard.querySelector('.remove').onclick,undefined);
  assert.equal(importedCard.querySelector('.efile').onchange,undefined);
  importedCard.querySelector('.eref').value='Canvi que no s’ha d’aplicar';
  importedCard.querySelector('.eloc').value='Un altre localitzador';
  assert.deepEqual(plain(c.build().evidencies),output.evidencies);
  // El revisor adjunta un document i el contingut viatja en el JSON complet.
  e.addEvidence.onclick();
  const added=e.evidences.children.at(-1);
  added.querySelector('.eref').value='Informe de revisió';
  added.querySelector('.efile').onchange({target:{files:[{name:'informe.pdf',type:'application/pdf',size:5,lastModified:0,dataUrl:'data:application/pdf;base64,cHJvdmE='}]}});
  const withAttachment=plain(c.build());
  assert.equal(withAttachment.evidencies.at(-1).id,'E04');
  assert.equal(withAttachment.evidencies.at(-1).referencia,'Informe de revisió');
  assert.equal(withAttachment.evidencies.at(-1).localitzador,'informe.pdf');
  assert.equal(withAttachment.documents_evidencies.E04.origen,'revisor');
  assert.equal(withAttachment.documents_evidencies.E04.fitxer.contingut_base64,'cHJvdmE=');
  assert.equal(added.querySelector('.evidence-download').disabled,false);
  added.querySelector('.evidence-download').onclick();
  assert.equal(downloads.at(-1).name,'informe.pdf');
  assert.equal(await downloads.at(-1).blob.text(),'prova');
  c.load(withAttachment);
  assert.deepEqual(plain(c.build().documents_evidencies),withAttachment.documents_evidencies);
  assert.ok(!e.evidences.children.at(-1).className.includes('evidence-imported'));
  assert.match(e.evidences.children.at(-1).innerHTML,/class="efile"/);
  // Només les evidències del revisor es poden eliminar, també després de reprendre.
  e.evidences.children.at(-1).querySelector('.remove').onclick();
  const removed=plain(c.build());
  c.load(removed);
  assert.deepEqual(plain(c.build().evidencies).map(item=>item.id),['E01','E02','E03']);
  e.addEvidence.onclick();
  assert.equal(e.evidences.children.at(-1).querySelector('.eid').value,'E05');
  c.load(preparation);

  const collected=plain(c.prepareEvidenceEntry({...preparation,
    evidencies:[{id:'E01',referencia:'Document previ',localitzador:'p. 1'}],
    annex_iii:{documents:{protocol_ceim:{...document,nom:'protocol.pdf'},dictamen_ceim_pendent:true,altres_documents:[{nom_document:'Sense fitxer',fitxer:null}]}},
    mes_informacio_software:{documents:{dictamen_ceim:{...document,nom:'dictamen.pdf'}}}
  }));
  assert.equal(collected.evidencies.length,6);
  assert.equal(new Set(collected.evidencies.map(item=>item.id)).size,6);
  assert.deepEqual(collected.evidencies.map(item=>item.referencia),['DECLARACIÓ UE DE CONFORMITAT','INSTRUCCIONS D’ÚS','PROTOCOL DEL CEIm','DICTAMEN DEL CEIm','Document previ','Fitxa tècnica']);
  assert.deepEqual(collected.evidencies.map(item=>item.id),['E01','E02','E03','E04','E05','E06']);
  assert.equal(collected.documents_evidencies.E03.camp_origen,'annex_iii.documents.protocol_ceim');
  assert.equal(collected.documents_evidencies.E04.camp_origen,'mes_informacio_software.documents.dictamen_ceim');

  // Una evidència antiga importada sense metadades també és de consulta.
  c.load({...preparation,documents:{},evidencies:[{id:'E10',referencia:'Document importat',localitzador:'p. 2'}]});
  assert.match(e.evidences.children[0].className,/evidence-imported/);
  assert.ok(!e.evidences.children[0].innerHTML.includes('<input'));
  // Els documents nous sense fitxer encara es reconeixen com a propis del revisor.
  e.addEvidence.onclick();
  e.evidences.children.at(-1).querySelector('.eref').value='Referència del revisor';
  e.evidences.children.at(-1).querySelector('.eloc').value='p. 3';
  const draft=plain(c.build());
  c.load(draft);
  assert.ok(!e.evidences.children.at(-1).className.includes('evidence-imported'));
  c.load(preparation);

  // Desar, exportar i reprendre conserven tant les declaracions com les noves entrades.
  e.reviewer.value='Revisor de prova';
  e.reviewDate.value='2026-11-18';
  e.notes.value='Nota de revisió';
  e.save.onclick();
  const saved = JSON.parse(await downloads.at(-1).blob.text());
  assert.deepEqual(saved.font,preparation);
  c.load(saved);
  assert.equal(e.reviewer.value,'Revisor de prova');
  assert.equal(e.notes.value,'Nota de revisió');
  const withInputs = {...saved.entrada_revisada,revisio_comercial:{versio:'1.0',cas:'annex_i',entrades:{prova:{valor:false,estat:'declarat'}}}};
  c.load(withInputs);
  e.export.onclick();
  const exported = JSON.parse(await downloads.at(-1).blob.text());
  assert.deepEqual(exported.revisio_comercial.entrades.prova,withInputs.revisio_comercial.entrades.prova);
  assert.deepEqual(exported.documents,preparation.documents);
  assert.equal(exported.revisio.estat,'parcial');

  // Annex III i baix risc continuen en la mateixa ruta comercial.
  for (const branch of [
    {annex_iii:{identificador_producte:'IA-01',agents_economics:[],documents:{instruccions_us:document}}},
    {mes_informacio_software:{documents:{protocol_ceim:document,dictamen_ceim_pendent:true}}}
  ]) {
    const input = {...preparation,...branch};
    c.load(input);
    for (const [key,value] of Object.entries(branch)) assert.deepEqual(plain(c.build())[key],value);
    assert.deepEqual(Object.keys(c.snapshot()),[]);
  }
  // El mòdul segueix les opcions declarades i no inventa un cas si falten respostes.
  for (const [annexI,annex,expected] of [[true,null,'annex_i'],[false,true,'annex_iii'],[null,true,'annex_iii'],[false,false,'altre'],[null,false,'altre'],[false,null,'pendent'],[null,null,'pendent']]) {
    const entry={...preparation,identitat:{...preparation.identitat,annex_i_ai_act:annexI,annex_iii_ai_act:annex}};
    c.load(entry);
    assert.equal(c.commercialReviewCase(entry),expected);
    assert.equal(c.build().revisio_comercial.cas,expected);
    assert.equal(e['commercial-assessment'].hidden,false);
    assert.equal(e['annex-iii-applicability-notice'].hidden,expected!=='annex_iii');
    if (expected==='annex_i' || expected==='annex_iii') {
      assert.ok(e['commercial-questions'].innerHTML.includes('Declaració UE de conformitat'));
      assert.ok(e['commercial-questions'].innerHTML.includes('Classificació reguladora d’IA'));
    } else if(expected==='altre') {
      assert.ok(e['commercial-questions'].innerHTML.includes('Classificació reguladora d’IA'));
      assert.match(e['commercial-questions'].innerHTML,/<option value="baix_risc">Baix risc<\/option>/);
    } else if (annexI === false) {
      assert.ok(e['commercial-questions'].innerHTML.includes('Justificació de l’exclusió del MDR i de l’IVDR'));
    } else assert.ok(e['commercial-questions'].innerHTML.includes('Encara no hi ha validacions documentals'));
  }
  assert.match(fs.readFileSync(path.join(root,'revisor/index.html'),'utf8'),/id="annex-iii-applicability-notice"[^>]*hidden>[^<]*<a[^>]*#annex-3[^>]*>Annex III<\/a> \(<a[^>]*#p-article-6-2[^>]*>Article 6\(2\)<\/a>\) són aplicables a partir del 2 de desembre de 2027\.<\/aside>/);
  const {contract:annexReviewer,elements:annexElements}=reviewer();
  const annexCase={...preparation,
    identitat:{...preparation.identitat,annex_i_ai_act:false,annex_iii_ai_act:true,ambit_principal_utilitzacio:'assistencia'},
    agents_economics:[{rol:'proveidor',actor_id_srn:'PROVIDER-01',enllac_plataforma_ia_alt_risc:'https://example.org/provider'}],
    annex_iii:{identificador_producte:'AI-TEST-01',enllac_plataforma_ia_alt_risc:'https://example.org/ai-register',
      agents_economics:[{rol:'proveidor',actor_id_srn:'PROVIDER-01'}],documents:{
        declaracio_conformitat:{...document,nom:'annex-declaracio.pdf'},
        certificat_ce_organisme_notificat:{...document,nom:'annex-certificat.pdf'},
        instruccions_us:{...document,nom:'annex-instruccions.pdf'}}}
  };
  annexReviewer.load(annexCase);
  const annexQuestions=annexElements['commercial-questions'];
  const annexSummary=annexElements['commercial-summary'].innerHTML;
  const annexActorRoles=annexElements['commercial-actor-role-assignment'].innerHTML;
  assert.match(annexActorRoles,/Identificador de l’agent econòmic/);
  assert.match(annexActorRoles,/Nom/);
  assert.match(annexActorRoles,/PROVIDER-01/);
  assert.match(annexActorRoles,/https:\/\/example.org\/provider/);
  assert.match(annexActorRoles,/<option value="proveidor" selected>Proveïdor<\/option>/);
  assert.doesNotMatch(annexActorRoles,/ES-MF-000000001/);
  assert.doesNotMatch(annexSummary,/annex-declaracio.pdf|annex-certificat.pdf|annex-instruccions.pdf|Fitxa tècnica|Mida en bytes/);
  assert.match(annexSummary,/<h3 class="commercial-subtitle">Productes i agents econòmics declarats<\/h3><div class="declared-products-agents">[\s\S]*?<div class="registered-product-card"><dl><div><dt>Identificador del producte<\/dt><dd>[\s\S]*?AI-TEST-01[\s\S]*?https:\/\/example.org\/ai-register/);
  assert.match(annexSummary,/<div class="economic-agent-card"><dl>[\s\S]*?PROVIDER-01/);
  assert.equal((annexSummary.match(/PROVIDER-01/g)||[]).length,1);
  assert.doesNotMatch(annexSummary,/Informació declarada de l’Annex III/);
  assert.match(annexQuestions.innerHTML,/AI-TEST-01/);
  assert.match(annexQuestions.innerHTML,/PROVIDER-01/);
  assert.match(annexQuestions.innerHTML,/Obre el registre d’IA d’alt risc/);
  assert.match(annexQuestions.innerHTML,/<article class="review-question-card" aria-labelledby="annex-iii-registry-title">\s*<div class="eudamed-product-head">[\s\S]*?Obre el registre d’IA d’alt risc/);
  assert.doesNotMatch(annexQuestions.innerHTML,/Dades declarades per consultar el registre|annex-iii-registry-link/);
  assert.match(annexQuestions.innerHTML,/El sistema d’IA d’alt risc que es vol desplegar correspon al registre aportat pel sol·licitant\?/);
  assert.match(annexQuestions.innerHTML,/Classificació reguladora d’IA/);
  assert.match(annexQuestions.innerHTML,/<option value="alt_risc_annex_iii">Alt risc \(Annex III\)<\/option>/);
  assertAllClassificationsAvailable(annexQuestions);
  assert.match(annexQuestions.innerHTML,/<article class="review-question-card" aria-labelledby="hospital-use-title">[\s\S]*?Adequació de l’ús hospitalari[\s\S]*?Declaració del sol·licitant[\s\S]*?Suport assistencial[\s\S]*?Ús professional[\s\S]*?hospital-use-alignment/);
  assert.match(annexQuestions.innerHTML,/alineats amb l’ús previst i les condicions d’ús descrits a les instruccions d’ús\?/);
  assert.match(annexQuestions.innerHTML,/Justificació de l’exclusió del MDR i de l’IVDR[\s\S]*?AEMPS a una consulta de qualificació[\s\S]*?mdr-ivdr-exclusion-review/);
  assert.match(annexQuestions.innerHTML,/La documentació justifica que el programari queda fora de l’àmbit del MDR i de l’IVDR\?/);
  assert.match(annexQuestions.innerHTML,/article-26|article-49/);
  assert.match(annexQuestions.innerHTML,/certificate-validation-title/);
  assert.ok(annexElements.evidences.children.some(item=>item.innerHTML.includes('annex-certificat.pdf')));
  assert.doesNotMatch(annexQuestions.innerHTML,/class="eudamed-product-card"|class="eudamed-risk-class"|Basic UDI-DI/);
  const annexDraft=plain(annexReviewer.build());
  const annexDocumentId=field=>annexDraft.evidencies.find(item=>annexDraft.documents_evidencies[item.id]?.camp_origen===`annex_iii.documents.${field}`)?.id;
  annexQuestions.querySelector('.dc-document-match').value='si';
  annexQuestions.querySelector('.cert-document-match').value='no';
  annexQuestions.querySelector('.ifu-document-match').value='no_es_pot_determinar';
  annexQuestions.querySelector('.hospital-use-alignment').value='si';
  annexQuestions.querySelector('.mdr-ivdr-exclusion-review').value='no_es_pot_determinar';
  annexQuestions.querySelector('.annex-iii-registry-match').value='si';
  annexQuestions.querySelector('.ai-regulatory-classification').value='alt_risc_annex_iii';
  const annexReviewed=plain(annexReviewer.build());
  const annexEntries=annexReviewed.revisio_comercial.entrades;
  assert.equal(annexEntries.validacio_declaracio_conformitat.evidencia_id,annexDocumentId('declaracio_conformitat'));
  assert.equal(annexEntries.validacio_certificat_ce_organisme_notificat.evidencia_id,annexDocumentId('certificat_ce_organisme_notificat'));
  assert.equal(annexEntries.validacio_instruccions_us.evidencia_id,annexDocumentId('instruccions_us'));
  assert.equal(annexEntries.validacio_declaracio_conformitat.referencia_producte.identificador_producte,'AI-TEST-01');
  assert.equal(annexEntries.validacio_declaracio_conformitat.referencia_producte.proveidor,'PROVIDER-01');
  assert.ok(!('enllac_eudamed' in annexEntries.validacio_declaracio_conformitat.referencia_producte));
  assert.ok(!('informacio_eudamed_producte' in annexEntries));
  assert.equal(annexEntries.validacio_registre_ia_alt_risc.registre_correspon_producte,'si');
  assert.equal(annexEntries.validacio_registre_ia_alt_risc.identificador_producte,'AI-TEST-01');
  assert.equal(annexEntries.validacio_registre_ia_alt_risc.font_url,'https://example.org/ai-register');
  assert.equal(annexEntries.classificacio_via_reguladora_ia.classificacio,'alt_risc_annex_iii');
  assert.equal(annexEntries.classificacio_via_reguladora_ia.via,'annex_iii');
  assert.equal(annexEntries.classificacio_via_reguladora_ia.via_declarada,'annex_iii');
  assert.equal(annexEntries.validacio_adequacio_us_hospitalari.context_i_finalitat_alineats,'si');
  assert.equal(annexEntries.validacio_adequacio_us_hospitalari.evidencia_id,annexDocumentId('instruccions_us'));
  assert.deepEqual(annexEntries.validacio_adequacio_us_hospitalari.criteris_contrast,['producte','identificador_producte','versio','proveidor','finalitat','context_us','us_previst','condicions_us']);
  assert.equal(annexEntries.validacio_exclusio_mdr_ivdr.exclusio_justificada,'no_es_pot_determinar');
  assert.equal(annexEntries.validacio_exclusio_mdr_ivdr.ambit_declarat,'assistencia');
  annexReviewer.load(annexReviewed);
  assert.equal(annexElements['commercial-questions'].querySelector('.ifu-document-match').value,'no_es_pot_determinar');
  assert.equal(annexElements['commercial-questions'].querySelector('.hospital-use-alignment').value,'si');
  assert.equal(annexElements['commercial-questions'].querySelector('.mdr-ivdr-exclusion-review').value,'no_es_pot_determinar');
  assert.equal(annexElements['commercial-questions'].querySelector('.annex-iii-registry-match').value,'si');
  assert.equal(annexElements['commercial-questions'].querySelector('.ai-regulatory-classification').value,'alt_risc_annex_iii');
  assert.ok(annexElements['commercial-questions'].innerHTML.indexOf('Comprovació del registre d’IA d’alt risc') <
    annexElements['commercial-questions'].innerHTML.indexOf('Classificació reguladora d’IA'));
  annexReviewer.load({...annexCase,annex_iii:{...annexCase.annex_iii,documents:{...annexCase.annex_iii.documents,certificat_ce_organisme_notificat:null}}});
  assert.ok(!annexElements['commercial-questions'].innerHTML.includes('certificate-validation-title'));
  assert.doesNotMatch(annexElements['commercial-summary'].innerHTML,/Informació declarada de l’Annex III|<dt>Documents<\/dt>/);
  assert.ok(annexElements.evidences.children.some(item=>item.innerHTML.includes('annex-declaracio.pdf')));
  annexReviewer.load({...annexCase,annex_iii:{...annexCase.annex_iii,documents:{}}});
  assert.equal(annexElements['commercial-questions'].querySelector('.dc-document-match').disabled,true);
  assert.equal(annexElements['commercial-questions'].querySelector('.ifu-document-match').disabled,true);
  assert.ok(!('validacio_declaracio_conformitat' in annexReviewer.build().revisio_comercial.entrades));
  const {contract:ceReviewer,elements:ceElements}=reviewer();
  for(const ambit of ['assistencia','gestio_sanitaria','salut_publica','recerca']){
    ceReviewer.load({...preparation,identitat:{...preparation.identitat,annex_i_ai_act:false,annex_iii_ai_act:false,ambit_principal_utilitzacio:ambit}});
    assert.match(ceElements['commercial-questions'].innerHTML,/mdr-ivdr-exclusion-card/);
    assert.match(ceElements['commercial-questions'].innerHTML,/annex-iii-exclusion-question-card/);
    assert.match(ceElements['commercial-questions'].innerHTML,/annex-iii-formal-scope-review/);
    assert.match(ceElements['commercial-questions'].innerHTML,/annex-iii-provider-high-risk/);
    assert.match(ceElements['commercial-questions'].innerHTML,/annex-iii-provider-product-id/);
    assert.match(ceElements['commercial-questions'].innerHTML,/annex-iii-provider-registry-url/);
    assert.match(ceElements['commercial-questions'].innerHTML,/annex-iii-provider-agents/);
    assert.match(ceElements['commercial-questions'].innerHTML,/per via contractual/);
    assert.doesNotMatch(ceElements['commercial-questions'].innerHTML,/annex-iii-registry-title/);
  }
  ceElements['commercial-questions'].querySelector('.mdr-ivdr-exclusion-review').value='no';
  ceElements['commercial-questions'].querySelector('.annex-iii-formal-scope-review').value='si';
  ceElements['commercial-questions'].querySelector('.annex-iii-provider-high-risk').value='no';
  ceElements['commercial-questions'].querySelector('.annex-iii-provider-product-id').value='AI-EXCLUSION-01';
  ceElements['commercial-questions'].querySelector('.annex-iii-provider-registry-url').value='https://example.org/ai-register';
  ceElements['commercial-questions'].querySelector('.ai-regulatory-classification').value='baix_risc_annex_iii_exclos_proveidor';
  const ceReviewed=plain(ceReviewer.build());
  assert.equal(ceReviewed.revisio_comercial.entrades.validacio_exclusio_mdr_ivdr.exclusio_justificada,'no');
  const annexIIIExclusion=ceReviewed.revisio_comercial.entrades.validacio_exclusio_annex_iii;
  assert.equal(annexIIIExclusion.encaixa_formalment_annex_iii,'si');
  assert.equal(annexIIIExclusion.proveidor_comercialitza_alt_risc,'no');
  assert.equal(annexIIIExclusion.dades_declarades.identificador_producte,'AI-EXCLUSION-01');
  assert.equal(annexIIIExclusion.dades_declarades.enllac_plataforma_ia_alt_risc,'https://example.org/ai-register');
  assert.equal('exclusio_justificada' in annexIIIExclusion,false);
  assert.equal(ceReviewed.revisio_comercial.entrades.classificacio_via_reguladora_ia.classificacio,'baix_risc_annex_iii_exclos_proveidor');
  assert.equal(ceReviewed.revisio_comercial.entrades.classificacio_via_reguladora_ia.via,'baix_risc');
  assert.equal(ceReviewed.revisio_comercial.entrades.classificacio_via_reguladora_ia.via_declarada,'baix_risc');
  ceReviewer.load(ceReviewed);
  assertAllClassificationsAvailable(ceElements['commercial-questions']);
  assert.equal(ceElements['commercial-questions'].querySelector('.mdr-ivdr-exclusion-review').value,'no');
  assert.equal(ceElements['commercial-questions'].querySelector('.annex-iii-formal-scope-review').value,'si');
  assert.equal(ceElements['commercial-questions'].querySelector('.annex-iii-provider-high-risk').value,'no');
  assert.equal(ceElements['commercial-questions'].querySelector('.annex-iii-provider-product-id').value,'AI-EXCLUSION-01');
  assert.equal(ceElements['commercial-questions'].querySelector('.annex-iii-provider-registry-url').value,'https://example.org/ai-register');
  assert.equal(ceElements['commercial-questions'].querySelector('.ai-regulatory-classification').value,'baix_risc_annex_iii_exclos_proveidor');
  for(const [annexI,ambit] of [[false,'gestio_administrativa'],[true,'assistencia'],[null,'assistencia']]){
    ceReviewer.load({...preparation,identitat:{...preparation.identitat,annex_i_ai_act:annexI,annex_iii_ai_act:false,ambit_principal_utilitzacio:ambit}});
    assert.equal(/mdr-ivdr-exclusion-card/.test(ceElements['commercial-questions'].innerHTML),annexI===false);
    assert.equal(/annex-iii-exclusion-question-card/.test(ceElements['commercial-questions'].innerHTML),annexI===false);
    assert.equal('validacio_exclusio_mdr_ivdr' in ceReviewer.build().revisio_comercial.entrades,false);
  }
  const {contract:summaryReviewer,elements:summaryElements}=reviewer();
  summaryReviewer.load({...preparation,documents:{...preparation.documents,
    certificat_ce_organisme_notificat:null,protocol_ceim:null,
    dictamen_ceim:{...document,nom:'dictamen.pdf'},dictamen_ceim_pendent:false}});
  const summaryHtml=summaryElements['commercial-summary'].innerHTML;
  assert.match(summaryHtml,/<dt>Certificat de l’organisme notificat<\/dt><dd><span class="muted">No informat<\/span>/);
  assert.match(summaryHtml,/<dt>Protocol del CEIm<\/dt><dd><span class="muted">No informat<\/span>/);
  assert.doesNotMatch(summaryHtml,/Fitxa tècnica|fitxa.pdf|dictamen.pdf|Mida en bytes|Tipus de fitxer/);
  assert.ok(summaryElements.evidences.children.some(item=>item.innerHTML.includes('dictamen.pdf')));
  for (const type of ['software_ja_comercialitzat','solucio_comercialitzada']) {
    assert.equal(c.isCommercial({identitat:{tipus_software:type}}),true);
  }
  assert.equal(c.isCommercial({identitat:{tipus_solucio:'solucio_comercialitzada'}}),true);
  assert.equal(c.isCommercial({ruta_revisio:{id:'software_comercialitzat_codi_obert'}}),true);
  assert.equal(c.isCommercial({identitat:{tipus_software:'software_desenvolupat_internament'},ruta_revisio:output.ruta_revisio}),false);

  // Tornar a la ruta existent restaura els controls i el cribratge habituals.
  c.load({format:preparation.format,identitat:{tipus_software:'software_desenvolupat_internament'},respostes:{}});
  assert.equal(e['commercial-review'].hidden,true);
  assert.equal(e['commercial-assessment'].hidden,true);
  assert.equal(e.factCount.hidden,false);
  assert.equal(e['commercial-review-case'].textContent,'');
  assert.equal(e['commercial-questions'].innerHTML,'');
  assert.equal(e['general-facts'].hidden,false);
  assert.equal(e.exportM05.hidden,false);
  assert.equal(e.exportM05.disabled,false);
  assert.ok(c.snapshot().cribratge_mdr);

  // Els textos i els enllaços importats no s'interpreten com HTML executable.
  c.load({...preparation,identitat:{...preparation.identitat,nom_fabricant:'<img src=x onerror=alert(1)>',url_oficial_producte:'javascript:alert(1)'}});
  assert.ok(!e['commercial-summary'].innerHTML.includes('<img'));
  assert.ok(!e['commercial-summary'].innerHTML.includes('href="javascript:'));
  assert.throws(() => c.load([]),/expedient JSON/);

  // Una recàrrega recupera el JSON i els darrers canvis sense modificar la font.
  const stored = new Map();
  const storage = {getItem:key => stored.get(key) || null,setItem:(key,value) => stored.set(key,value)};
  const first = reviewer(storage);
  first.contract.load(preparation);
  first.elements.reviewer.value='Revisor de sessió';
  first.elements.notes.value='Canvis abans de recarregar';
  first.events.input();
  first.elements.reviewDate.value='2026-11-19';
  first.elements.addEvidence.onclick();
  first.elements.evidences.children.at(-1).querySelector('.efile').onchange({target:{files:[{name:'sessio.pdf',type:'application/pdf',size:5,lastModified:0,dataUrl:'data:application/pdf;base64,cHJvdmE='}]}});
  first.events.beforeunload();
  const refreshed = reviewer(storage);
  assert.equal(refreshed.elements.notes.value,'Canvis abans de recarregar');
  assert.equal(refreshed.elements.reviewer.value,'Revisor de sessió');
  assert.equal(refreshed.elements.reviewDate.value,'2026-11-19');
  assert.equal(refreshed.elements['commercial-review'].hidden,false);
  assert.equal(refreshed.elements['commercial-assessment'].hidden,false);
  assert.equal(refreshed.contract.build().revisio_comercial.cas,'annex_i');
  assert.match(refreshed.elements.status.textContent,/S’ha recuperat l’expedient/);
  assert.deepEqual(plain(refreshed.contract.build().documents),preparation.documents);
  assert.equal(refreshed.contract.build().documents_evidencies.E04.fitxer.contingut_base64,'cHJvdmE=');
  assert.deepEqual(JSON.parse(stored.get('cedial-revisor-esborrany-1.0')).font,preparation);
  const again = reviewer(storage);
  assert.deepEqual(plain(again.contract.build()),plain(refreshed.contract.build()));
  // Canviar d'expedient substitueix l'esborrany; no es barregen revisions.
  again.contract.load({...preparation,identitat:{...preparation.identitat,expedient:'F-COM02'},notes:'Una altra revisió'});
  const second = reviewer(storage);
  assert.equal(second.elements['u-id'].value,'F-COM02');
  assert.equal(second.elements.notes.value,'Una altra revisió');
  // Una sessió malmesa o sense espai continua permetent carregar el JSON.
  const broken = reviewer({getItem:() => '{',setItem(){throw Error('quota');}});
  assert.match(broken.elements.status.textContent,/No s’ha pogut recuperar/);
  broken.contract.load(preparation);
  assert.equal(broken.elements['u-id'].value,'F-COM01');
  assert.match(broken.elements.status.textContent,/Utilitza «Desa supervisió»/);
  console.log('Ruta comercial: càrrega, conservació, exportació, represa i canvi de ruta correctes.');
}
run().catch(error => { console.error(error); process.exitCode=1; });
