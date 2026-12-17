/* Pont entre les eines i el motor al navegador.

   El lloc construït amb el motor (`portal/construeix.py`, per defecte) l’afegeix al final del formulari i del
   revisor sense canviar-ne res més. Amb el pont:

   - el formulari passa les respostes al revisor sense descarregar cap fitxer, i pot recuperar les que ja hi
     ha a l’expedient o carregar el formulari sintètic;
   - el revisor avalua M04, M05 i M06 aquí mateix, munta l’entrada M06 amb el M05 que acaba d’avaluar i conserva
     la revisió en curs. Si un fet de M05 canvia després d’avaluar-lo, M06 no es munta ni s’avalua fins que M05
     es torna a avaluar;
   - les tres pàgines mostren el circuit i el que ja s’ha avaluat.

   Tot això es desa a l’expedient de la sessió (motor/expedient.js): a les carpetes del servidor, si el lloc el
   serveix portal/serveix.py, o a la pestanya. Els missatges diuen on (`LLOC`).

   No decideix res: construeix les entrades amb les mateixes funcions i comprovacions que els botons d’exportació
   del revisor (window.CEDIAL_REVISOR_CONTRACT) i les avalua amb el mateix motor que la línia d’ordres. */
(() => {
  const E = window.CEDIAL_EXPEDIENT;
  if (!E || window.CEDIAL_PONT) return;
  const $ = id => document.getElementById(id);
  function crea(nom, atributs, ...fills) {
    const node = document.createElement(nom);
    for (const [clau, valor] of Object.entries(atributs || {})) {
      if (clau === 'text') node.textContent = valor;
      else if (clau === 'class') node.className = valor;
      else node.setAttribute(clau, valor);
    }
    node.append(...fills);
    return node;
  }
  const sessio = E.sessio();
  const alServidor = sessio.lloc === 'servidor';
  // Com es diu, a cada missatge, el lloc on és l’expedient.
  const LLOC = alServidor ? {
    en: 'a les carpetes de l’expedient', de: 'de les carpetes de l’expedient', des: 'a les carpetes de l’expedient',
    expedient: 'les carpetes de l’expedient', m05: 'el M05 de les carpetes de l’expedient',
    avaluats: 'els del M05 desat a les carpetes de l’expedient',
    respostes: ' Les respostes es desen a la carpeta «formulari» de l’expedient, al servidor, com a declaracions pendents de revisió, i el revisor les hi recull.',
  } : {
    en: 'en aquesta pestanya', de: 'd’aquesta pestanya', des: 'des d’aquesta pestanya',
    expedient: 'l’expedient d’aquesta pestanya', m05: 'el M05 avaluat en aquesta pestanya',
    avaluats: 'els que es van avaluar en aquesta pestanya',
    respostes: ' Les respostes passen al revisor d’aquesta mateixa pestanya, com a declaracions pendents de revisió. No s’envien enlloc.',
  };
  // El botó del revisor que en conserva una còpia. Amb les carpetes, «Desa supervisió» desa la revisió al servidor
  // i baixar el registre és un botó a part; a la pestanya, «Desa supervisió» el baixa.
  const EXPORTA = 'Exporta el registre de supervisió';
  const CONSERVA = '«' + (alServidor ? EXPORTA : 'Desa supervisió') + '»';
  const PASSOS = [['formulari', '1 · Formulari', '../formulari/index.html'], ['revisor', '2 · Revisió', '../revisor/index.html'],
    ['expedient', '3 · Expedient i avaluació', '../motor/index.html']];
  const ESTILS = `
.pont-barra{display:flex;flex-wrap:wrap;gap:.4rem 1rem;align-items:center;margin:0;padding:.5rem max(1.2rem,calc((100% - var(--ample,1080px))/2 + 1.2rem));background:#34506e;color:#fff;font:14px/1.4 Inter,"Segoe UI",system-ui,-apple-system,sans-serif}
.pont-barra ol{display:flex;flex-wrap:wrap;gap:.35rem;list-style:none;margin:0;padding:0}
.pont-barra a{display:inline-block;padding:.2rem .8rem;border:1px solid rgba(255,255,255,.45);border-radius:999px;color:#fff;font-weight:600;text-decoration:none}
.pont-barra a:hover{background:rgba(255,255,255,.16)}
.pont-barra a[aria-current]{background:#fff;border-color:#fff;color:#34506e;font-weight:700}
.pont-barra a:focus-visible{outline:3px solid #b9c2ee;outline-offset:2px}
.pont-titol{font-size:.72rem;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#cfe5c3}
.pont-nota{margin-left:auto;color:#dce3ea}
.pont-nota.pont-error{color:#fff;font-weight:700}
.pont-continua{margin:.8rem 0 0}
.pont-fitxers{display:flex;flex-wrap:wrap;gap:.3rem 1.1rem}
.pont-informe{margin:.5rem 0 0;padding:.8rem 1rem;border:1px solid #dce3ea;border-radius:8px;background:#f7f9fb;font:.86rem/1.5 "DejaVu Sans Mono",ui-monospace,SFMono-Regular,Consolas,monospace;white-space:pre-wrap;overflow-wrap:anywhere;max-height:26rem;overflow-y:auto}
.pont-empremta{overflow-wrap:anywhere;font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:.88em}
#pontEstat{margin-top:12px}#pontEstat:empty{display:none}
`;

  // --- Barra del circuit, a dalt de cada pàgina --------------------------------------------------------------
  let nota = null, noDesat = '';
  function actualitza() {
    if (!nota) return;
    const avaluats = E.MODULS.filter(modul => sessio.estat().moduls[modul]).length;
    nota.className = 'pont-nota' + (noDesat ? ' pont-error' : '');
    nota.textContent = noDesat ? noDesat
      : !sessio.persistent ? 'Aquest navegador no deixa desar la sessió: res no passa d’una pàgina a l’altra.'
      : avaluats === 0 ? 'Cap mòdul avaluat ' + LLOC.en + '.'
      : avaluats === 1 ? 'Un mòdul avaluat ' + LLOC.en + '.' : avaluats + ' mòduls avaluats ' + LLOC.en + '.';
  }
  // Un fitxer que no s’ha pogut desar a les carpetes: la pàgina continua, però el que diu ja no és al servidor.
  sessio.escolta(error => {
    noDesat = error.message + ' Torna a carregar la pàgina per veure què hi ha desat.';
    actualitza();
  });
  // Abans de sortir de la pàgina, el que cada pàgina vol deixar desat; i, amb les carpetes, s’espera que hi sigui.
  const abansDeSortir = [];
  function surt(event, adreca) {
    for (const prepara of abansDeSortir) prepara();
    if (!alServidor) return;
    event.preventDefault();
    const ves = () => { window.location.href = adreca; };
    sessio.desat().then(ves, ves);
  }
  function barra(actual) {
    document.head.appendChild(crea('style', { text: ESTILS }));
    nota = crea('span', { class: 'pont-nota', role: 'status' });
    const passos = PASSOS.map(([clau, text, adreca]) => {
      const enllac = crea('a', { href: adreca, text });
      if (clau === actual) enllac.setAttribute('aria-current', 'step');
      else enllac.onclick = event => surt(event, adreca);
      return crea('li', {}, enllac);
    });
    // De banda a banda, just sota la barra del logotip (o a dalt de tot, si la pàgina no en té).
    const marca = $('clinic-barra');
    document.body.insertBefore(crea('nav', { class: 'pont-barra', 'aria-label': 'Circuit de l’expedient en aquest navegador' },
      crea('span', { class: 'pont-titol', text: 'Circuit al navegador' }), crea('ol', {}, ...passos), nota), marca ? marca.nextSibling : document.body.firstChild);
    actualitza();
  }

  // --- Formulari: envia les respostes al revisor, i recupera les de l’expedient o les sintètiques ----------------
  const SINTETIC = '../exemples/formulari-peticionari-complet-sintetic.json';
  function formulari(contracte) {
    const avis = $('save-status');
    const diu = text => { if (avis) avis.textContent = text; };
    const continua = () => {
      try {
        if (!sessio.persistent) throw Error('Aquest navegador no deixa desar la sessió. Descarrega l’expedient i carrega’l al revisor.');
        // El mateix text que escriu «Descarrega l’expedient».
        sessio.posaFormulari(JSON.stringify(contracte.data(), null, 2));
      } catch (error) {
        return diu(error.message);
      }
      const ves = () => { window.location.href = '../revisor/index.html'; };
      if (!alServidor) return ves();
      // Amb les carpetes, el revisor només hi trobarà el formulari quan el servidor l’hagi desat.
      diu('Desant el formulari a l’expedient…');
      sessio.desat().then(ves, error => diu(error.message));
    };
    const boto = (text, accio) => {
      const node = crea('button', { type: 'button', text });
      node.onclick = accio;
      return node;
    };
    // Posa al formulari unes respostes que venen de fora de la pàgina. Substitueixen les que hi hagi.
    function carrega(valor, missatge) {
      const sobrants = contracte.load(valor);
      diu(missatge + (sobrants.length ? ' ' + sobrants.length + ' respostes no corresponen a cap pregunta o opció d’aquest formulari i han quedat sense resposta: ' + sobrants.join(', ') + '.' : ''));
    }
    const substitueix = () => contracte.answered() === 0
      || window.confirm('Se substituiran les respostes que hi ha ara al formulari. Vols continuar?');
    const DESAT = 'S’ha recuperat el formulari desat ' + LLOC.en + '.';
    const recupera = () => {
      if (!substitueix()) return;
      try {
        carrega(JSON.parse(sessio.estat().formulari), DESAT);
      } catch (error) {
        diu('No s’ha pogut recuperar el formulari de l’expedient: ' + error.message);
      }
    };
    const sintetic = async () => {
      if (!substitueix()) return;
      try {
        const resposta = await window.fetch(SINTETIC, { credentials: 'same-origin' });
        if (!resposta.ok) throw Error('aquesta còpia del lloc no el porta.');
        carrega(await resposta.json(), 'S’ha carregat el formulari sintètic: és un cas fictici, per provar el circuit sense omplir-lo.');
      } catch (error) {
        diu('No s’ha pogut carregar el formulari sintètic: ' + error.message);
      }
    };
    if (avis && avis.parentNode) {
      avis.parentNode.insertBefore(boto('Continua al revisor →', continua), avis);
      if (typeof contracte.load === 'function') {
        avis.parentNode.insertBefore(boto('Carrega el formulari sintètic', sintetic), avis);
        if (sessio.estat().formulari !== null) avis.parentNode.insertBefore(boto('Recupera el formulari de l’expedient', recupera), avis);
      }
    }
    const resum = $('summary');
    if (resum && resum.parentNode) {
      resum.parentNode.insertBefore(crea('p', { class: 'pont-continua' }, boto('Continua al revisor →', continua),
        crea('span', { text: LLOC.respostes })), resum.nextSibling);
    }
    // Amb les carpetes, qui obre el formulari per primera vegada hi troba el que ja hi ha a l’expedient. Si la
    // pàgina ja té respostes (l’esborrany d’aquest navegador), no es toquen: es recuperen amb el botó.
    if (alServidor && typeof contracte.load === 'function' && sessio.estat().formulari !== null && contracte.answered() === 0) {
      try {
        carrega(JSON.parse(sessio.estat().formulari), DESAT);
      } catch (error) {
        // El formulari desat no es pot llegir: la pàgina es queda com és.
      }
    }
  }

  // --- Revisor: recupera la sessió i avalua amb el motor ---------------------------------------------------------
  function revisor(contracte) {
    const motor = E.client('../motor/treballador.mjs');
    // Una revisió de software comercial no té files de fets: el revisor diu si n’hi ha una de carregada.
    const carregat = () => (typeof contracte.loaded === 'function' && contracte.loaded()) || Object.keys(contracte.snapshot()).length > 0;
    let adreces = [], ocupat = false;

    const marca = crea('span', { class: 'badge', text: 'sense carregar' });
    const estat = crea('div', { id: 'pontEstat', role: 'status', 'aria-live': 'polite' });
    const botons = {
      M05: crea('button', { type: 'button', id: 'pontM05', class: 'primary', text: 'Avalua M05' }),
      munta: crea('button', { type: 'button', id: 'pontMunta', text: 'Munta l’entrada M06 amb aquest M05' }),
      M06: crea('button', { type: 'button', id: 'pontM06', class: 'primary', text: 'Avalua M06' }),
      M04: crea('button', { type: 'button', id: 'pontM04', text: 'Avalua M04' }),
      M19: crea('button', { type: 'button', id: 'pontM19', text: 'Avalua M19 (software comercial)' }),
    };
    const reintenta = crea('button', { type: 'button', id: 'pontReintenta', text: 'Torna a carregar el motor' });
    reintenta.hidden = true;
    const resum = crea('p', {}), empremta = crea('p', { class: 'pont-empremta' }), fitxers = crea('p', { class: 'pont-fitxers' });
    const seguent = crea('a', { href: '../motor/index.html', text: 'Continua a l’expedient: mòduls següents →' });
    seguent.onclick = event => surt(event, '../motor/index.html');
    const informe = crea('pre', { class: 'pont-informe', tabindex: '0' }), titolInforme = crea('summary', { text: 'Informe' });
    const resultat = crea('div', { id: 'pontResultat' }, resum, empremta, fitxers,
      crea('details', {}, titolInforme, informe),
      crea('p', {}, seguent));
    resultat.hidden = true;
    const substitueix = crea('button', { type: 'button', id: 'pontFormulariNou', text: 'Substitueix la revisió per les respostes noves' });
    const formulariNou = crea('div', { class: 'notice', id: 'pontAvisFormulari' },
      crea('span', { text: 'S’ha tornat a enviar el formulari. Es conserva la revisió en curs; si la substitueixes, es perd. ' }), substitueix);
    formulariNou.hidden = true;
    const tauler = crea('section', { class: 'panel', id: 'pontMotor' },
      crea('h2', {}, crea('span', { text: 'Avaluació en aquest navegador ' }), marca),
      crea('p', { class: 'muted', text: 'Avalua aquí mateix l’entrada que exportaries, sense baixar fitxers ni fer servir la línia d’ordres. És el mateix motor i dona el mateix resultat. Les regles estan pendents d’aprovació: el resultat no és cap dictamen.'
        + (alServidor ? ' L’entrada, el resultat i l’informe es desen a la carpeta del mòdul, i la revisió en curs, a la carpeta «revisio».' : '') }),
      formulariNou,
      crea('div', { class: 'toolbar' }, botons.M05, botons.munta, botons.M06, botons.M04, botons.M19, reintenta),
      estat, resultat);
    const antecedents = $('antecedents');
    antecedents.parentNode.insertBefore(tauler, antecedents);

    function diu(classe, text) {
      estat.className = classe;
      estat.textContent = text;
    }
    function pinta() {
      for (const boto of Object.values(botons)) boto.disabled = ocupat;
      botons.munta.disabled = ocupat || !sessio.estat().moduls.M05;
      actualitza();
    }
    function desaRevisio() {
      try {
        if (carregat()) sessio.posaRevisio(JSON.stringify(contracte.build()));
      } catch (error) {
        diu('notice', 'La revisió en curs no s’ha pogut desar a la sessió: ' + error.message + ' Fes servir ' + CONSERVA + ' per conservar-la.');
      }
    }
    // «Desa supervisió», amb les carpetes: desa ara la revisió en curs a la carpeta «revisio» i espera que el
    // servidor la tingui. El que feia el botó de la pàgina (baixar el registre) passa a «Exporta el registre de
    // supervisió», al costat.
    function desaAlServidor() {
      const desa = $('save'), avis = $('out');
      if (!desa || !desa.parentNode) return;
      const diuAvis = text => { if (avis) avis.textContent = text; };
      const exporta = crea('button', { type: 'button', id: 'pontExporta', text: EXPORTA });
      exporta.onclick = desa.onclick;
      desa.parentNode.insertBefore(exporta, desa.nextSibling);
      desa.onclick = () => {
        if (!carregat()) return diuAvis('No hi ha cap revisió carregada per desar.');
        desaRevisio();
        diuAvis('Desant la supervisió a ' + LLOC.expedient + '…');
        return sessio.desat().then(() => diuAvis('Supervisió desada a la carpeta «revisio» de l’expedient, al servidor.'),
          error => diuAvis(error.message));
      };
    }
    function mostra(modul, avaluacio) {
      for (const adreca of adreces) URL.revokeObjectURL(adreca);
      adreces = [];
      resum.textContent = modul + ' · ' + avaluacio.pas.resum;
      empremta.textContent = 'Empremta del resultat (sha256): ' + avaluacio.empremta;
      fitxers.replaceChildren();
      // El document és l’informe o, a M19, el dictamen o l’orientació que correspon al resultat.
      const document = E.document(modul, avaluacio.pas.resultat);
      for (const [camp, nom, tipus] of [['resultat', 'resultat.json', 'application/json'], ['informe', document, 'text/markdown'], ['entrada', 'entrada.json', 'application/json']]) {
        if (!avaluacio.fitxers[nom]) continue;
        if (alServidor) {
          // Ja són a la carpeta del mòdul: s’obren des d’allà, sense baixar res.
          fitxers.appendChild(crea('a', { href: E.adreca(modul, camp, avaluacio.pas), target: '_blank', rel: 'noopener', text: 'Obre ' + nom }));
          continue;
        }
        const adreca = URL.createObjectURL(new Blob([avaluacio.fitxers[nom]], { type: tipus }));
        adreces.push(adreca);
        fitxers.appendChild(crea('a', { href: adreca, download: modul + '-' + nom, text: 'Baixa ' + nom }));
      }
      titolInforme.textContent = E.titolsDocument[document] || 'Informe';
      informe.textContent = avaluacio.pas.informe;
      resultat.hidden = false;
    }
    async function avalua(modul, construeix, despres) {
      if (ocupat) return;
      let entrada;
      try {
        entrada = construeix();
      } catch (error) {
        return diu('notice', 'No es pot avaluar ' + modul + ': ' + error.message);
      }
      // Un dictamen signat només es treu si la persona ho vol: tornar a avaluar el mòdul se n’emporta la firma.
      const anterior = sessio.estat().moduls[modul];
      if (anterior && typeof anterior.signat === 'string' && anterior.entrada !== E.fitxer(entrada)
        && !window.confirm('L’expedient té un dictamen ' + modul + ' signat. Si el tornes a avaluar, se’n perd la firma i caldrà tornar-lo a signar. Vols continuar?')) {
        return diu('notice', 'No s’ha avaluat ' + modul + ': l’expedient en té un dictamen signat, i tornar-lo a avaluar en treu la firma.');
      }
      ocupat = true;
      resultat.hidden = true;
      pinta();
      diu('', 'Avaluant ' + modul + '…');
      try {
        const avaluacio = await E.avalua(motor, modul, E.bytes(E.fitxer(entrada)));
        if (!avaluacio.acceptat) return diu('notice', modul + ': ' + avaluacio.missatge);
        sessio.anota(modul, avaluacio.pas);
        desaRevisio();
        mostra(modul, avaluacio);
        diu('success', modul + ' avaluat i desat a ' + LLOC.expedient + '. ' + despres);
      } catch (error) {
        diu('notice', error.message);
      } finally {
        ocupat = false;
        pinta();
      }
    }
    // --- M06 no es munta ni s’avalua amb un M05 que ja no és el de la revisió -----------------------------------
    // El M05 de l’expedient es va avaluar amb els fets que la revisió tenia llavors. Si després se n’ha canviat
    // cap, el seu resultat ja no parla del que hi ha a la pantalla, i l’empremta no ho pot detectar: l’entrada
    // M06 incorpora l’entrada M05 antiga sencera i el motor la torna a trobar coherent.
    const ordenat = valor => JSON.stringify(valor, (clau, v) => v && typeof v === 'object' && !Array.isArray(v)
      ? Object.fromEntries(Object.keys(v).sort().map(nom => [nom, v[nom]])) : v);
    const objecte = valor => valor && typeof valor === 'object' && !Array.isArray(valor) ? valor : {};
    function llegeix(text) {
      try {
        return objecte(JSON.parse(text));
      } catch (error) {
        return {};
      }
    }
    // Fets de M05 que la revisió té ara i que no són els de l’entrada «avaluada»: canviats, afegits o trets. Es
    // comparen tal com entrarien al motor (valor, estat, evidències, revisor, data i justificació). Si la revisió
    // no té cap fila de M05 (una entrada M06 carregada d’un fitxer), no hi ha res que hagi pogut canviar.
    function fetsCanviats(avaluada) {
      const ara = objecte(objecte(contracte.buildM05()).fets), abans = objecte(avaluada.fets);
      if (!Object.keys(ara).length) return [];
      return [...new Set([...Object.keys(ara), ...Object.keys(abans)])].filter(fet => ordenat(ara[fet]) !== ordenat(abans[fet])).sort();
    }
    const anomena = fets => fets.length > 6 ? fets.slice(0, 6).join(', ') + ' i ' + (fets.length - 6) + ' més' : fets.join(', ');
    const CANVIATS = 'els fets de M05 de la revisió ja no són ' + LLOC.avaluats;

    botons.M05.onclick = () => avalua('M05', () => {
      if (!carregat()) throw Error('primer has de carregar un JSON.');
      return E.entradaM05(contracte);
    }, 'Ara pots muntar l’entrada M06 amb aquest resultat.');
    botons.M06.onclick = () => avalua('M06', () => {
      const entrada = contracte.buildM06(), pas = sessio.estat().moduls.M05;
      // Només quan l’expedient té un M05 de la mateixa unitat: una entrada M06 carregada d’un fitxer, sense cap
      // M05 avaluat, s’avalua tal com és.
      const avaluada = pas ? llegeix(pas.entrada) : null, incorporada = objecte(objecte(entrada).entrada_m05);
      if (avaluada && ordenat(avaluada.unitat) === ordenat(incorporada.unitat)) {
        if (ordenat(avaluada) !== ordenat(incorporada)) {
          throw Error('l’entrada M06 porta un M05 que no és el que hi ha ara a ' + LLOC.expedient + '. Prem «Munta l’entrada M06 amb aquest M05» per incorporar-hi el darrer M05 avaluat.');
        }
        const canviats = fetsCanviats(avaluada);
        if (canviats.length) throw Error(CANVIATS + ' (' + anomena(canviats) + '). Torna a prémer «Avalua M05» i després «Munta l’entrada M06 amb aquest M05».');
      }
      return entrada;
    }, 'Els mòduls següents s’avaluen a la pàgina de l’expedient.');
    botons.M04.onclick = () => avalua('M04', () => {
      if (!carregat()) throw Error('primer has de carregar un JSON.');
      return E.entradaM04(contracte, window.CEDIAL_ACTORS);
    }, 'El motor conserva els rols declarats o pendents i només accepta com a revisats els contrastats amb evidències.');
    botons.munta.onclick = () => {
      const pas = sessio.estat().moduls.M05, avis = $('antecedentStatus');
      try {
        if (!pas) throw Error('avalua primer M05 en aquest navegador.');
        // El M05 de l’expedient pot ser d’un altre cas: muntar-lo substituiria la revisió que hi ha carregada.
        const actual = contracte.build().unitat, entradaAvaluada = JSON.parse(pas.entrada), avaluada = entradaAvaluada.unitat || {};
        // Es comparen els camps de la unitat que porta l’entrada M05 (la revisió en té més: el tipus de software i el
        // títol del projecte són de l’expedient), com els escriu el revisor a l’entrada, sense espais als extrems.
        if (carregat() && !Object.keys(avaluada).every(clau => String(actual[clau] ?? '').trim() === String(avaluada[clau] ?? '').trim())) {
          throw Error(LLOC.m05 + ' és d’una altra unitat (' + String(avaluada.id || 'sense identificador') + '). Avalua primer el M05 d’aquesta revisió.');
        }
        // …o de la mateixa unitat, però d’abans que es canviés algun fet de M05 a la revisió.
        const canviats = carregat() ? fetsCanviats(objecte(entradaAvaluada)) : [];
        if (canviats.length) throw Error(CANVIATS + ' (' + anomena(canviats) + '). Torna a prémer «Avalua M05» abans de muntar l’entrada M06.');
        // La mateixa funció que «Munta l’entrada M06», amb l’entrada i el resultat de la sessió en lloc de dos fitxers.
        avis.textContent = contracte.attachM05(pas.entrada, pas.resultat, $('m06Expedient').value);
        avis.className = 'success fingerprint';
        desaRevisio();
        resultat.hidden = true;
        diu('success', 'Entrada M06 muntada amb ' + LLOC.m05 + '. Revisa els fets de M06 i prem «Avalua M06».');
      } catch (error) {
        avis.className = 'notice fingerprint';
        avis.textContent = 'No s’ha muntat l’entrada M06: ' + error.message;
        diu('notice', avis.textContent);
        if (!$('m06Expedient').value.trim()) $('m06Expedient').focus();
      }
    };
    // La revisió de software comercial és l’entrada de M19: la mateixa que exporta el revisor, amb les mateixes
    // comprovacions. El dictamen o l’orientació, la traça i la firma són a la pàgina de l’expedient.
    botons.M19.onclick = () => avalua('M19', () => {
      if (!carregat()) throw Error('primer has de carregar un JSON.');
      return E.entradaM19(contracte);
    }, 'El dictamen o l’orientació, la traça i la firma són a la pàgina de l’expedient.');
    reintenta.onclick = () => { motor.prepara(true).catch(() => {}); };
    substitueix.onclick = () => {
      if (!window.confirm('Es perdrà la revisió en curs ' + LLOC.de + ': fets revisats, evidències i justificacions. Fes servir abans ' + CONSERVA + ' si la vols conservar. Vols continuar?')) return;
      try {
        contracte.load(JSON.parse(sessio.estat().formulari));
        sessio.formulariCarregat();
        sessio.posaRevisio(null);
        formulariNou.hidden = true;
        $('status').textContent = 'S’han carregat les respostes noves del formulari · ' + Object.keys(contracte.snapshot()).length + ' fets detectats.';
      } catch (error) {
        diu('notice', 'No s’han pogut carregar les respostes noves: ' + error.message);
      }
    };
    motor.escolta(missatge => {
      if (missatge.tipus === 'iniciant') {
        marca.textContent = 'carregant';
        reintenta.hidden = true;
      } else if (missatge.tipus === 'progres' && ocupat) {
        diu('', missatge.fase === 'interpret' ? 'Carregant l’intèrpret de Python…'
          : 'Carregant el motor: ' + missatge.fets + ' de ' + missatge.total + ' fitxers…');
      } else if (missatge.tipus === 'a_punt') {
        marca.textContent = 'a punt';
      } else if (missatge.tipus === 'aturat') {
        marca.textContent = 'aturat';
        reintenta.hidden = false;
      }
    });

    // En arribar: primer la revisió en curs de l’expedient; si no n’hi ha, el formulari que s’hi ha enviat.
    const inicial = sessio.estat();
    let recuperada = false;
    if (inicial.revisio !== null) {
      try {
        contracte.load(JSON.parse(inicial.revisio));
        recuperada = true;
        $('status').textContent = 'S’ha recuperat la revisió en curs ' + LLOC.de + ' · ' + Object.keys(contracte.snapshot()).length + ' fets.';
      } catch (error) {
        sessio.posaRevisio(null);
        $('status').textContent = 'No s’ha pogut recuperar la revisió en curs ' + LLOC.de + ': ' + error.message;
      }
    }
    if (recuperada) {
      formulariNou.hidden = !inicial.formulari_nou;
    } else if (inicial.formulari !== null) {
      try {
        contracte.load(JSON.parse(inicial.formulari));
        sessio.formulariCarregat();
        $('status').textContent = 'S’ha carregat el formulari enviat ' + LLOC.des + ' · ' + Object.keys(contracte.snapshot()).length + ' fets detectats.';
      } catch (error) {
        $('status').textContent = 'No s’ha pogut carregar el formulari enviat ' + LLOC.des + ': ' + error.message;
      }
    }
    window.addEventListener('pagehide', desaRevisio);
    abansDeSortir.push(desaRevisio);
    if (alServidor) {
      desaAlServidor();
      // En tancar la pàgina, el navegador pot no arribar a enviar una revisió llarga: es desa també, a la carpeta
      // «revisio», poc després de cada canvi.
      let rellotge = null;
      document.addEventListener('change', () => {
        clearTimeout(rellotge);
        rellotge = setTimeout(desaRevisio, 1500);
      });
    }
    pinta();
  }

  // --- Pipeline: el recorregut de l’expedient, i on s’avaluen els mòduls següents --------------------------------
  // En obrir-se mostra el que hi ha avaluat a l’expedient (window.CEDIAL_PIPELINE.expedient) i porta a avaluar els
  // mòduls següents a la pàgina de l’expedient. L’ordre de la línia d’ordres queda plegada, per a qui la vulgui.
  function recorregut(pipeline) {
    const ordres = $('ordres');
    const continua = crea('p', { class: 'pont-continua', id: 'pontContinua' });
    if (ordres) {
      ordres.open = false;
      ordres.parentNode.insertBefore(continua, ordres);
    }
    const text = valor => crea('span', { text: valor });
    const ves = (valor, adreca) => {
      const enllac = crea('a', { href: adreca, text: valor });
      enllac.onclick = event => surt(event, adreca);
      return enllac;
    };
    const expedient = () => ves('pàgina de l’expedient', '../motor/index.html');
    const llista = noms => noms.length < 2 ? noms.join('') : noms.slice(0, -1).join(', ') + ' i ' + noms[noms.length - 1];
    function mostra() {
      let estat, vigents;
      try {
        estat = sessio.estat();
        vigents = E.vigencia(estat);
      } catch (error) {
        $('status').textContent = 'No s’ha pogut llegir ' + LLOC.expedient + ': ' + error.message;
        return;
      }
      const moduls = {};
      for (const modul of E.MODULS) {
        moduls[modul] = { ...vigents[modul] };
        try {
          if (estat.moduls[modul]) moduls[modul].resultat = JSON.parse(estat.moduls[modul].resultat);
        } catch (error) {
          // La sessió només dona per avaluat un resultat que ha pogut llegir.
        }
      }
      const seguents = pipeline.expedient(moduls);
      const avaluats = E.MODULS.filter(modul => estat.moduls[modul]).length;
      const desfasats = E.MODULS.filter(modul => vigents[modul].estat === 'desfasat').length;
      $('status').textContent = !avaluats ? 'Cap mòdul avaluat ' + LLOC.en + '.'
        : 'Recorregut de ' + LLOC.expedient + ': ' + (avaluats === 1 ? 'un mòdul avaluat' : avaluats + ' mòduls avaluats')
          + (desfasats === 1 ? ', un desfasat' : desfasats ? ', ' + desfasats + ' desfasats' : '') + '.';
      continua.replaceChildren(...(!avaluats
        ? [text('Comença pel '), ves('formulari', '../formulari/index.html'), text(', o posa l’expedient sintètic a la '), expedient(),
          text(' i avalua’l, aquí al navegador.')]
        : seguents.length ? [text('Avalua ' + llista(seguents) + ' a la '), expedient(), text(', aquí al navegador, sense línia d’ordres.')]
          : [text('No hi ha cap mòdul següent per avaluar. Els resultats i els informes són a la '), expedient(), text('.')]));
    }
    mostra();
    // «Neteja» treu el fitxer carregat i torna al recorregut de l’expedient.
    const neteja = $('clear').onclick;
    $('clear').onclick = () => {
      neteja();
      mostra();
    };
  }

  window.CEDIAL_PONT = { barra, actualitza, sessio, surt };
  if (window.CEDIAL_REVISOR_CONTRACT) {
    barra('revisor');
    revisor(window.CEDIAL_REVISOR_CONTRACT);
  } else if (window.CEDIAL_FORMULARI_CONTRACT) {
    barra('formulari');
    formulari(window.CEDIAL_FORMULARI_CONTRACT);
  } else if (window.CEDIAL_PIPELINE) {
    barra('pipeline');
    recorregut(window.CEDIAL_PIPELINE);
  }
})();
