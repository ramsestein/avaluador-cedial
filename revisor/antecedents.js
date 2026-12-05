/* Antecedents i empremtes. A partir de M06, l’entrada d’un mòdul incorpora l’entrada dels mòduls anteriors i
   l’empremta del resultat que el motor n’ha escrit. Aquí només es comprova que cada resultat correspon a la seva
   entrada i se’n calcula l’empremta, igual que `motor_cedial.m05.digest`. El motor no s’executa al navegador. */
(() => {
  // Mòdul → antecedents que incorpora la seva entrada i camp que en porta l’empremta (motor_cedial/contracte-*.md).
  // És la mateixa taula que `antecedents` de pipeline/index.html; les proves comproven que coincideixen.
  const table={M06:{M05:'resultat_m05_sha256'},M07:{M06:'resultat_m06_sha256'},M09:{M08:'resultat_m08_sha256'},M10:{M09:'resultat_m09_sha256'},M11:{M07:'sha_m07',M09:'sha_m09',M10:'sha_m10'},M12:{M09:'sha_m09',M10:'sha_m10'},M13:{M08:'sha_m08',M09:'sha_m09',M10:'sha_m10'},M15:{M14:'resultat_m14_sha256'},M16:{M15:'resultat_m15_sha256'}};
  const plain=x=>Boolean(x)&&typeof x==='object'&&!Array.isArray(x);
  const own=(object,key)=>Object.prototype.hasOwnProperty.call(object,key)?object[key]:undefined;

  // Python sorts keys by code point; JavaScript strings compare by UTF-16 unit, which differs above U+FFFF.
  const rank=unit=>unit<0xd800?unit:unit>=0xe000?unit-0x800:unit+0x2000;
  function byCodePoint(a,b){
    const shared=Math.min(a.length,b.length);
    for(let k=0;k<shared;k++){const x=a.charCodeAt(k),y=b.charCodeAt(k);if(x!==y)return rank(x)-rank(y)}
    return a.length-b.length;
  }
  // json.dumps(ensure_ascii=False): only quotes, backslashes and control characters are escaped.
  const escapes={'"':'\\"','\\':'\\\\','\b':'\\b','\f':'\\f','\n':'\\n','\r':'\\r','\t':'\\t'};
  const quote=text=>'"'+text.replace(/[\u0000-\u001f"\\]/g,ch=>escapes[ch]||'\\u'+ch.charCodeAt(0).toString(16).padStart(4,'0'))+'"';
  // repr() of a Python float: the shortest digits that read back as the same number, in fixed notation while
  // the decimal point falls within the digits or up to 16 places to the right or 4 to the left.
  function pythonFloat(x){
    if(!Number.isFinite(x))throw Error('conté un nombre fora del rang que el motor admet.');
    if(x===0)return Object.is(x,-0)?'-0.0':'0.0';
    const [mantissa,exponent]=Math.abs(x).toExponential().split('e');
    const digits=mantissa.replace('.',''),point=Number(exponent)+1,sign=x<0?'-':'';
    if(point>-4&&point<=16){
      if(point<=0)return sign+'0.'+'0'.repeat(-point)+digits;
      if(digits.length<=point)return sign+digits+'0'.repeat(point-digits.length)+'.0';
      return sign+digits.slice(0,point)+'.'+digits.slice(point);
    }
    const power=point-1;
    return sign+digits[0]+(digits.length>1?'.'+digits.slice(1):'')+'e'+(power<0?'-':'+')+String(Math.abs(power)).padStart(2,'0');
  }

  // Text of a JSON document → the exact text that Python digests:
  // json.dumps(json.loads(text), ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).
  // It works on the text, not on JSON.parse: JavaScript numbers do not tell 1 from 1.0 nor keep large integers.
  function canonical(text){
    if(typeof text!=='string')throw Error('cal el text d’un document JSON.');
    let i=0;
    const fail=what=>{throw Error('no és un JSON vàlid ('+what+', posició '+i+').')};
    const space=()=>{while(text[i]===' '||text[i]==='\t'||text[i]==='\n'||text[i]==='\r')i++};
    function string(){
      let out='';i++;
      for(;;){
        const ch=text[i];
        if(ch===undefined)fail('cadena sense tancar');
        if(ch==='"'){i++;return out}
        if(ch==='\\'){
          const next=text[i+1];
          if(next==='u'){
            const hex=text.slice(i+2,i+6);
            if(!/^[0-9a-fA-F]{4}$/.test(hex))fail('escapament \\u incomplet');
            out+=String.fromCharCode(parseInt(hex,16));i+=6;
          }else{
            const simple=next===undefined?undefined:own({'"':'"','\\':'\\','/':'/',b:'\b',f:'\f',n:'\n',r:'\r',t:'\t'},next);
            if(simple===undefined)fail('escapament desconegut');
            out+=simple;i+=2;
          }
        }else{
          if(ch<' ')fail('caràcter de control dins d’una cadena');
          out+=ch;i++;
        }
      }
    }
    function number(){
      const pattern=/-?(?:0|[1-9]\d*)(\.\d+)?([eE][+-]?\d+)?/y;
      pattern.lastIndex=i;
      const found=pattern.exec(text);
      if(!found)fail('nombre mal escrit');
      i=pattern.lastIndex;
      // A Python integer has no size limit and is written back digit by digit; anything else is a float.
      if(found[1]===undefined&&found[2]===undefined)return found[0]==='-0'?'0':found[0];
      return pythonFloat(Number(found[0]));
    }
    function array(){
      const items=[];i++;space();
      if(text[i]===']'){i++;return '[]'}
      for(;;){
        items.push(value());space();
        if(text[i]===','){i++;continue}
        if(text[i]===']'){i++;return '['+items.join(',')+']'}
        fail('s’esperava «,» o «]»');
      }
    }
    function object(){
      const members=new Map();i++;space();
      if(text[i]==='}'){i++;return '{}'}
      for(;;){
        space();
        if(text[i]!=='"')fail('s’esperava una clau entre cometes');
        const key=string();
        // The engine's command line rejects them too (`no_duplicates`): which value counts would be ambiguous.
        if(members.has(key))throw Error('conté la clau duplicada «'+key+'».');
        space();
        if(text[i]!==':')fail('s’esperava «:»');
        i++;members.set(key,value());space();
        if(text[i]===','){i++;continue}
        if(text[i]==='}'){i++;break}
        fail('s’esperava «,» o «}»');
      }
      return '{'+[...members.keys()].sort(byCodePoint).map(key=>quote(key)+':'+members.get(key)).join(',')+'}';
    }
    function value(){
      space();
      const ch=text[i];
      if(ch==='{')return object();
      if(ch==='[')return array();
      if(ch==='"')return quote(string());
      if(ch==='-'||ch>='0'&&ch<='9')return number();
      for(const word of ['true','false','null'])if(text.startsWith(word,i)){i+=word.length;return word}
      return fail(ch===undefined?'document incomplet':'valor inesperat');
    }
    const out=value();space();
    if(i<text.length)fail('hi ha contingut després del document');
    return out;
  }

  // UTF-8 bytes, as str.encode() in Python. A lone surrogate has no UTF-8 form: Python cannot digest it either.
  function utf8(text){
    const bytes=[];
    for(let k=0;k<text.length;k++){
      let c=text.charCodeAt(k);
      if(c>=0xd800&&c<=0xdfff){
        const low=text.charCodeAt(k+1);
        if(c>0xdbff||!(low>=0xdc00&&low<=0xdfff))throw Error('conté un caràcter Unicode incomplet (un substitut aïllat).');
        c=0x10000+((c-0xd800)<<10)+(low-0xdc00);k++;
      }
      if(c<0x80)bytes.push(c);
      else if(c<0x800)bytes.push(0xc0|c>>6,0x80|c&63);
      else if(c<0x10000)bytes.push(0xe0|c>>12,0x80|c>>6&63,0x80|c&63);
      else bytes.push(0xf0|c>>18,0x80|c>>12&63,0x80|c>>6&63,0x80|c&63);
    }
    return bytes;
  }
  // SHA-256 (FIPS 180-4) written out here: crypto.subtle is asynchronous and missing in pages opened from a
  // file in some browsers, and the tools must work without a server.
  const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
    0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
    0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
    0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
  function sha256(bytes){
    const length=bytes.length,total=(length+9+63>>>6)*64;
    const data=new Uint8Array(total),view=new DataView(data.buffer),w=new Uint32Array(64);
    data.set(bytes);data[length]=0x80;
    view.setUint32(total-8,Math.floor(length/0x20000000));view.setUint32(total-4,length*8>>>0);
    const h=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19];
    const rotate=(x,n)=>x>>>n|x<<32-n;
    for(let offset=0;offset<total;offset+=64){
      for(let t=0;t<16;t++)w[t]=view.getUint32(offset+t*4);
      for(let t=16;t<64;t++){
        const x=w[t-15],y=w[t-2];
        w[t]=w[t-16]+(rotate(x,7)^rotate(x,18)^x>>>3)+w[t-7]+(rotate(y,17)^rotate(y,19)^y>>>10);
      }
      let [a,b,c,d,e,f,g,last]=h;
      for(let t=0;t<64;t++){
        const first=last+(rotate(e,6)^rotate(e,11)^rotate(e,25))+(e&f^~e&g)+K[t]+w[t]>>>0;
        const second=(rotate(a,2)^rotate(a,13)^rotate(a,22))+(a&b^a&c^b&c)>>>0;
        last=g;g=f;f=e;e=d+first>>>0;d=c;c=b;b=a;a=first+second>>>0;
      }
      [a,b,c,d,e,f,g,last].forEach((x,n)=>{h[n]=h[n]+x>>>0});
    }
    return h.map(x=>x.toString(16).padStart(8,'0')).join('');
  }
  // digest(text) is motor_cedial.m05.digest(json.loads(text)) for the text of a JSON file.
  const digest=text=>sha256(utf8(canonical(text)));
  // For a value held in memory: the digest the engine will compute when it reads the file this page writes.
  const digestValue=value=>digest(JSON.stringify(value));

  function read(text,label){
    try{
      const exact=canonical(text),value=JSON.parse(text);
      // «fidel»: writing the value back from this page gives the engine the same document it read.
      return {valor:value,empremta:sha256(utf8(exact)),fidel:canonical(JSON.stringify(value))===exact};
    }catch(error){throw Error(label+' '+error.message)}
  }
  const isResult=file=>plain(file.valor)&&typeof file.valor.modul==='string'&&plain(file.valor.reproduccio);
  // The entry that was executed and the result the engine wrote for it. Returns the entry, the result and the
  // fingerprint of the result; throws a message for the reviewer when the two files do not belong together.
  function verify(module,entryText,resultText){
    let entry=read(entryText,'El fitxer de l’entrada de '+module),result=read(resultText,'El fitxer del resultat de '+module);
    if(isResult(entry)&&!isResult(result))[entry,result]=[result,entry];
    if(!isResult(result))throw Error('Cap dels dos fitxers és un resultat.json del motor: hi falten el mòdul i les empremtes de reproducció.');
    if(isResult(entry))throw Error('Els dos fitxers són resultats del motor. Cal l’entrada de '+module+' que s’ha executat i el resultat.json que el motor n’ha escrit.');
    if(result.valor.modul!==module)throw Error('El resultat carregat és del mòdul '+result.valor.modul+', no de '+module+'.');
    if(!plain(entry.valor))throw Error('El fitxer de l’entrada de '+module+' no conté un objecte JSON.');
    const declared=result.valor.reproduccio.entrada_sha256;
    if(declared!==entry.empremta)throw Error('El resultat no correspon a aquesta entrada de '+module+': el motor el va calcular sobre una entrada amb empremta '+String(declared).slice(0,12)+'… i la del fitxer carregat és '+entry.empremta.slice(0,12)+'…. Carrega l’entrada i el resultat.json de la mateixa execució, o torna a executar '+module+' amb aquesta entrada.');
    if(!entry.fidel)throw Error('L’entrada de '+module+' conté nombres que el navegador no pot tornar a escriure igual que el motor (decimals com 1.0 o enters molt grans); no es pot incorporar sense alterar-la.');
    return {entrada:entry.valor,resultat:result.valor,empremta:result.empremta};
  }
  // Fields that the entry of «target» must embed, from the text of each antecedent's entry and result:
  // files = {M05: {entrada: text, resultat: text}, …}. Returns {camps, resultats}.
  function fields(target,files){
    const needs=own(table,target);
    if(!needs)throw Error('L’entrada de '+target+' no incorpora antecedents.');
    const camps={},resultats={};
    for(const [module,field] of Object.entries(needs)){
      const pair=plain(files)?own(files,module):undefined;
      if(!pair||typeof pair.entrada!=='string'||typeof pair.resultat!=='string')throw Error('Falten l’entrada de '+module+' que s’ha executat i el seu resultat.json.');
      const checked=verify(module,pair.entrada,pair.resultat);
      camps['entrada_'+module.toLowerCase()]=checked.entrada;
      camps[field]=checked.empremta;
      resultats[module]=checked.resultat;
    }
    return {camps,resultats};
  }
  window.CEDIAL_ANTECEDENTS={table,canonical,sha256,utf8,digest,digestValue,verify,fields};
})();
