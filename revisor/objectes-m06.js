/* M06-Q03 i M06-Q37: camps per als dos objectes opcionals de l’entrada M06, `dispositiu_controlat` i `classe_previa`
   (motor_cedial/contracte-m06.md). La persona revisora els omple sense escriure JSON. L’estat, les evidències i la
   justificació de la fila són l’observació `revisio` de l’objecte; aquí només se’n desa la resposta (Sí o No). */
(() => {
  const unitFields=[['id','ID'],['solucio','Solució o producte'],['versio','Versió'],['funcio','Funció'],['finalitat','Finalitat prevista'],['context_us','Context d’ús']];
  const unitNames=unitFields.map(([name])=>name);
  const classes=['I','IIa','IIb','III'];
  const spec={
    dispositiu_controlat:{
      question:'M06-Q03',fields:['unitat','regim','classe','revisio'],
      intro:'Identifica el dispositiu MDR que el software controla o en què influeix, amb la classe que consta a la seva documentació. No és la unitat que s’avalua. Si no n’hi ha cap, deixa tots els camps buits.',
      unit:'Identitat del dispositiu controlat',classLabel:'Classe documentada del dispositiu',
      confirm:'La documentació acredita la identitat del dispositiu, la seva classe i la relació funcional amb el software?'
    },
    classe_previa:{
      question:'M06-Q37',fields:['unitat','regim','classe','revisio','autor','data','regles'],
      intro:'Transcriu la classificació anterior tal com consta al document: a quina unitat es referia, quina classe li donava, qui la va fer, quan i amb quines regles. Si la unitat no coincideix exactament amb la que s’avalua, el motor la tracta com a no comparable. Si no hi ha cap classificació anterior, deixa tots els camps buits.',
      unit:'Unitat a què es referia la classificació anterior',classLabel:'Classe que li donava',
      confirm:'La documentació acredita que la classificació anterior correspon a aquesta unitat, versió, finalitat i règim?'
    }
  };
  const keys=Object.keys(spec);
  const questions=Object.fromEntries(keys.map(key=>[key,spec[key].question]));
  const plain=x=>Boolean(x)&&typeof x==='object'&&!Array.isArray(x);
  const escape=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  // A loaded file may hold anything: what is not text is shown as written, never dropped.
  const text=v=>typeof v==='string'?v:v===null||v===undefined?'':typeof v==='object'?JSON.stringify(v):String(v);
  const isoDate=d=>{if(typeof d!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(d))return false;const t=new Date(d+'T00:00:00Z');return !Number.isNaN(t.getTime())&&t.toISOString().slice(0,10)===d};

  // Fields of the loaded object that the contract does not define. The engine rejects them; they are kept and shown.
  function extras(key,value){
    if(!plain(value))return [];
    const found=Object.keys(value).filter(name=>!spec[key].fields.includes(name));
    if(plain(value.unitat))found.push(...Object.keys(value.unitat).filter(name=>!unitNames.includes(name)).map(name=>'unitat.'+name));
    if(plain(value.revisio))found.push(...Object.keys(value.revisio).filter(name=>name!=='valor').map(name=>'revisio.'+name));
    return found;
  }

  // An object written in full (an M06 entry, or JSON typed in an earlier version) carries its own observation:
  // state, evidence, reviewer, date and justification move to the row, where they are reviewed like any other fact.
  function normalize(key,fact){
    const value=fact.valor;
    if(!plain(value)||!plain(value.revisio))return fact;
    const {valor,...rest}=value.revisio,kept={};
    for(const [name,v] of Object.entries(rest)){
      if(name==='estat')fact.estat=text(v);
      else if(name==='evidencies')fact.evidencies=Array.isArray(v)?v.map(text):text(v).split(',').map(x=>x.trim()).filter(Boolean);
      else if(name==='revisor'||name==='data_revisio'||name==='justificacio')fact[name]=text(v);
      else kept[name]=v;
    }
    fact.valor={...value,revisio:{valor:valor===undefined?null:valor,...kept}};
    return fact;
  }

  const input=(name,label,value,attributes='')=>`<label>${label}<input data-key="${name}" value="${escape(value)}"${attributes}></label>`;
  const area=(name,label,value,attributes='')=>`<label>${label}<textarea data-key="${name}"${attributes}>${escape(value)}</textarea></label>`;
  // A value outside the list stays selectable and visible, so that it is the reviewer who replaces it.
  function select(name,label,options,current,empty){
    const foreign=current!==''&&!options.some(([value])=>value===current);
    return `<label>${label}<select data-key="${name}">${empty===undefined?'':`<option value="">${empty}</option>`}${options.map(([value,shown])=>`<option value="${escape(value)}"${value===current?' selected':''}>${escape(shown)}</option>`).join('')}${foreign?`<option value="${escape(current)}" selected>${escape(current)} (no admès pel motor)</option>`:''}</select></label>`;
  }

  function control(key,value){
    const s=spec[key],v=plain(value)?value:{},unit=plain(v.unitat)?v.unitat:{};
    const unstructured=value!==null&&value!==undefined&&!plain(value);
    const unknown=extras(key,value);
    const confirmed=plain(v.revisio)?v.revisio.valor:null;
    const date=text(v.data);
    return `<input class="fval" type="hidden"><div class="object-editor" data-object="${key}"><p class="muted object-intro">${s.intro}</p>`+
      (unstructured?`<p class="notice">Valor anterior sense estructura, que es conserva fins que omplis o buidis els camps: <code>${escape(text(value))}</code></p><input type="hidden" data-key="anterior" value="1">`:'')+
      (unknown.length?`<p class="notice">Aquest objecte porta camps que el motor no admet: ${unknown.map(name=>`<code>${escape(name)}</code>`).join(', ')}. Es conserven tal com són; mentre hi siguin, el motor rebutjarà l’entrada. <label class="object-inline"><input type="checkbox" data-key="treu_extres"> Treu-los</label></p>`:'')+
      `<div class="object-part"><strong>${s.unit}</strong>${key==='classe_previa'?' <button type="button" class="copy-unit">Copia la identitat de la unitat avaluada</button>':''}<div class="grid">`+
      unitFields.map(([name,label])=>name==='funcio'||name==='finalitat'||name==='context_us'?area(name,label,text(unit[name])):input(name,label,text(unit[name]))).join('')+
      `</div></div><div class="object-part"><div class="grid">`+
      select('regim','Règim',[['MDR','MDR']],text(v.regim)||'MDR')+
      select('classe',s.classLabel,classes.map(c=>[c,c]),text(v.classe),'Sense classe')+
      (key==='classe_previa'?input('autor','Autor de la classificació',text(v.autor))+
        input('data','Data de la classificació',date,` type="${date===''||isoDate(date)?'date':'text'}" placeholder="AAAA-MM-DD"`)+
        area('regles','Regles aplicades (una per línia)',Array.isArray(v.regles)?v.regles.map(text).join('\n'):text(v.regles),' placeholder="Per exemple: Annex VIII, regla 11"'):'')+
      `</div></div><div class="object-part">`+
      select('acreditat',s.confirm,[['true','Sí'],['false','No']],confirmed===true?'true':confirmed===false?'false':text(confirmed),'Sense resposta')+
      `<p class="muted">L’estat, les evidències i la justificació d’aquesta fila són la revisió d’aquest objecte; el revisor i la data són els de la capçalera. El motor només fa servir l’objecte si la revisió està verificada.</p>`+
      `<button type="button" class="clear-object">Buida tots els camps</button></div></div>`;
  }

  const field=(row,name)=>row.querySelector(`[data-key="${name}"]`);
  const get=(row,name)=>{const f=field(row,name);return f?String(f.value??'').trim():''};
  const set=(row,name,value)=>{const f=field(row,name);if(f)f.value=value};
  const copyUnit=(row,unit)=>unitNames.forEach(name=>set(row,name,text(unit?.[name])));
  // No object and no review of it: the row goes back to «desconegut», without evidence or justification.
  function clear(row){
    [...unitNames,'classe','acreditat','autor','data','regles','anterior'].forEach(name=>set(row,name,''));
    for(const [selector,value] of [['.fstate','desconegut'],['.fev',''],['.fjust','']]){const control=row.querySelector(selector);if(control)control.value=value}
  }

  // The value of the row as the fields show it. «previous» is the value held before: its fields outside the
  // contract are kept unless the reviewer asks to remove them, and an unstructured value stays until the fields
  // are filled in or emptied with the button.
  function read(key,row,previous){
    const unit=Object.fromEntries(unitNames.map(name=>[name,get(row,name)]));
    const answer=get(row,'acreditat'),confirmed=answer==='true'?true:answer==='false'?false:answer===''?null:answer;
    const value={unitat:unit,regim:get(row,'regim'),classe:get(row,'classe'),revisio:{valor:confirmed}};
    if(key==='classe_previa')Object.assign(value,{autor:get(row,'autor'),data:get(row,'data'),regles:get(row,'regles').split('\n').map(x=>x.trim()).filter(Boolean)});
    let kept=false;
    if(plain(previous)&&field(row,'treu_extres')?.checked!==true){
      for(const name of Object.keys(previous))if(!spec[key].fields.includes(name)){value[name]=previous[name];kept=true}
      if(plain(previous.unitat))for(const name of Object.keys(previous.unitat))if(!unitNames.includes(name)){value.unitat[name]=previous.unitat[name];kept=true}
      if(plain(previous.revisio))for(const name of Object.keys(previous.revisio))if(name!=='valor'){value.revisio[name]=previous.revisio[name];kept=true}
    }
    const empty=!kept&&unitNames.every(name=>!unit[name])&&!value.classe&&confirmed===null&&
      (key!=='classe_previa'||!value.autor&&!value.data&&!value.regles.length);
    if(empty)return get(row,'anterior')&&previous!==null&&previous!==undefined&&!plain(previous)?previous:null;
    return value;
  }

  function bind(row,currentUnit){
    const editor=row.querySelector('.object-editor');
    if(!editor||!editor.addEventListener)return;
    editor.addEventListener('click',event=>{
      const pressed=event.target?.classList;
      if(pressed?.contains('copy-unit'))copyUnit(row,currentUnit());
      else if(pressed?.contains('clear-object'))clear(row);
      else return;
      // The row listens to «input» to refresh the session.
      editor.dispatchEvent(new Event('input',{bubbles:true}));
    });
  }

  // What the engine would reject in an object that is going to be exported. «fact» is the reviewed row.
  function missing(key,fact,evaluationDate){
    const value=fact.valor,problems=[];
    if(!plain(value))return ['cal omplir els camps de l’objecte'];
    const unit=plain(value.unitat)?value.unitat:{};
    const absent=unitFields.filter(([name])=>typeof unit[name]!=='string'||!unit[name].trim()).map(([,label])=>label);
    if(absent.length)problems.push('falta a la identitat: '+absent.join(', '));
    if(value.regim!=='MDR')problems.push('el règim ha de ser MDR');
    if(!classes.includes(value.classe))problems.push('falta la classe (I, IIa, IIb o III)');
    if(key==='classe_previa'){
      if(typeof value.autor!=='string'||!value.autor.trim())problems.push('falta l’autor');
      if(!isoDate(value.data))problems.push('falta la data de la classificació o no és vàlida');
      else if(evaluationDate&&value.data>evaluationDate)problems.push('la data de la classificació ('+value.data+') és posterior a la data d’avaluació ('+evaluationDate+')');
      if(!Array.isArray(value.regles)||!value.regles.length||value.regles.some(rule=>typeof rule!=='string'||!rule.trim()))problems.push('falten les regles aplicades');
    }
    const confirmed=plain(value.revisio)?value.revisio.valor:null;
    if(confirmed!==null&&confirmed!==undefined&&typeof confirmed!=='boolean')problems.push('la resposta de la revisió ha de ser Sí o No');
    else if(fact.estat==='verificat'&&typeof confirmed!=='boolean')problems.push('respon Sí o No a la pregunta de la revisió abans de donar-la per verificada');
    const unknown=extras(key,value);
    if(unknown.length)problems.push('porta camps que el motor no admet ('+unknown.join(', ')+')');
    return problems;
  }

  // The object as the contract defines it: the fields of the row plus its observation as «revisio».
  // The engine requires a null value for an unknown state and rejects an empty reviewer, date or justification.
  function compose(key,fact){
    const {unitat,regim,classe,revisio,...rest}=fact.valor;
    const observation={...(plain(revisio)?revisio:{}),valor:fact.estat==='desconegut'?null:(plain(revisio)?revisio.valor:null)??null,estat:fact.estat,evidencies:fact.evidencies||[]};
    for(const name of ['revisor','data_revisio','justificacio'])if(typeof fact[name]==='string'&&fact[name].trim())observation[name]=fact[name];
    return {unitat,regim,classe,revisio:observation,...rest};
  }

  window.CEDIAL_M06_OBJECTS={keys,questions,control,read,bind,normalize,missing,compose,extras,copyUnit,clear};
})();
