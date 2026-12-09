/* Pont entre les eines i el motor al navegador.

   El lloc construït amb el motor (`portal/construeix.py`, per defecte) l’afegeix al final del formulari i del
   revisor sense canviar-ne res més. Amb el pont:

   - el formulari passa les respostes al revisor sense descarregar cap fitxer;
   - el revisor avalua M04, M05 i M06 aquí mateix, munta l’entrada M06 amb el M05 que acaba d’avaluar i conserva
     la revisió en curs mentre la pestanya és oberta;
   - les tres pàgines mostren el circuit i el que ja s’ha avaluat.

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
.pont-continua{margin:.8rem 0 0}
.pont-fitxers{display:flex;flex-wrap:wrap;gap:.3rem 1.1rem}
.pont-informe{margin:.5rem 0 0;padding:.8rem 1rem;border:1px solid #dce3ea;border-radius:8px;background:#f7f9fb;font:.86rem/1.5 "DejaVu Sans Mono",ui-monospace,SFMono-Regular,Consolas,monospace;white-space:pre-wrap;overflow-wrap:anywhere;max-height:26rem;overflow-y:auto}
.pont-empremta{overflow-wrap:anywhere;font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:.88em}
#pontEstat{margin-top:12px}#pontEstat:empty{display:none}
`;

  // --- Barra del circuit, a dalt de cada pàgina --------------------------------------------------------------
  let nota = null;
  function actualitza() {
    if (!nota) return;
    const avaluats = E.MODULS.filter(modul => sessio.estat().moduls[modul]).length;
    nota.textContent = !sessio.persistent ? 'Aquest navegador no deixa desar la sessió: res no passa d’una pàgina a l’altra.'
      : avaluats === 0 ? 'Cap mòdul avaluat en aquesta pestanya.'
      : avaluats === 1 ? 'Un mòdul avaluat en aquesta pestanya.' : avaluats + ' mòduls avaluats en aquesta pestanya.';
  }
  function barra(actual) {
    document.head.appendChild(crea('style', { text: ESTILS }));
    nota = crea('span', { class: 'pont-nota', role: 'status' });
    const passos = PASSOS.map(([clau, text, adreca]) => {
      const enllac = crea('a', { href: adreca, text });
      if (clau === actual) enllac.setAttribute('aria-current', 'step');
      return crea('li', {}, enllac);
    });
    // De banda a banda, just sota la barra del logotip (o a dalt de tot, si la pàgina no en té).
    const marca = $('clinic-barra');
    document.body.insertBefore(crea('nav', { class: 'pont-barra', 'aria-label': 'Circuit de l’expedient en aquest navegador' },
      crea('span', { class: 'pont-titol', text: 'Circuit al navegador' }), crea('ol', {}, ...passos), nota), marca ? marca.nextSibling : document.body.firstChild);
    actualitza();
  }

  // --- Formulari: envia les respostes al revisor ----------------------------------------------------------------
  function formulari(contracte) {
    const avis = $('save-status');
    const continua = () => {
      try {
        if (!sessio.persistent) throw Error('Aquest navegador no deixa desar la sessió. Descarrega l’expedient i carrega’l al revisor.');
        // El mateix text que escriu «Descarrega l’expedient».
        sessio.posaFormulari(JSON.stringify(contracte.data(), null, 2));
      } catch (error) {
        if (avis) avis.textContent = error.message;
        return;
      }
      window.location.href = '../revisor/index.html';
    };
    const boto = () => {
      const node = crea('button', { type: 'button', text: 'Continua al revisor →' });
      node.onclick = continua;
      return node;
    };
    if (avis && avis.parentNode) avis.parentNode.insertBefore(boto(), avis);
    const resum = $('summary');
    if (resum && resum.parentNode) {
      resum.parentNode.insertBefore(crea('p', { class: 'pont-continua' }, boto(),
        crea('span', { text: ' Les respostes passen al revisor d’aquesta mateixa pestanya, com a declaracions pendents de revisió. No s’envien enlloc.' })), resum.nextSibling);
    }
  }

  // --- Revisor: recupera la sessió i avalua amb el motor ---------------------------------------------------------
  function revisor(contracte) {
    const motor = E.client('../motor/treballador.mjs');
    const carregat = () => Object.keys(contracte.snapshot()).length > 0;
    let adreces = [], ocupat = false;

    const marca = crea('span', { class: 'badge', text: 'sense carregar' });
    const estat = crea('div', { id: 'pontEstat', role: 'status', 'aria-live': 'polite' });
    const botons = {
      M05: crea('button', { type: 'button', id: 'pontM05', class: 'primary', text: 'Avalua M05' }),
      munta: crea('button', { type: 'button', id: 'pontMunta', text: 'Munta l’entrada M06 amb aquest M05' }),
      M06: crea('button', { type: 'button', id: 'pontM06', class: 'primary', text: 'Avalua M06' }),
      M04: crea('button', { type: 'button', id: 'pontM04', text: 'Avalua M04' }),
    };
    const reintenta = crea('button', { type: 'button', id: 'pontReintenta', text: 'Torna a carregar el motor' });
    reintenta.hidden = true;
    const resum = crea('p', {}), empremta = crea('p', { class: 'pont-empremta' }), fitxers = crea('p', { class: 'pont-fitxers' });
    const informe = crea('pre', { class: 'pont-informe', tabindex: '0' });
    const resultat = crea('div', { id: 'pontResultat' }, resum, empremta, fitxers,
      crea('details', {}, crea('summary', { text: 'Informe' }), informe),
      crea('p', {}, crea('a', { href: '../motor/index.html', text: 'Continua a l’expedient: mòduls següents →' })));
    resultat.hidden = true;
    const substitueix = crea('button', { type: 'button', id: 'pontFormulariNou', text: 'Substitueix la revisió per les respostes noves' });
    const formulariNou = crea('div', { class: 'notice', id: 'pontAvisFormulari' },
      crea('span', { text: 'S’ha tornat a enviar el formulari. Es conserva la revisió en curs; si la substitueixes, es perd. ' }), substitueix);
    formulariNou.hidden = true;
    const tauler = crea('section', { class: 'panel', id: 'pontMotor' },
      crea('h2', {}, crea('span', { text: 'Avaluació en aquest navegador ' }), marca),
      crea('p', { class: 'muted', text: 'Avalua aquí mateix l’entrada que exportaries, sense baixar fitxers ni fer servir la línia d’ordres. És el mateix motor i dona el mateix resultat. Les regles estan pendents d’aprovació: el resultat no és cap dictamen.' }),
      formulariNou,
      crea('div', { class: 'toolbar' }, botons.M05, botons.munta, botons.M06, botons.M04, reintenta),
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
        diu('notice', 'La revisió en curs no s’ha pogut desar a la sessió: ' + error.message + ' Fes servir «Desa supervisió» per conservar-la.');
      }
    }
    function mostra(modul, avaluacio) {
      for (const adreca of adreces) URL.revokeObjectURL(adreca);
      adreces = [];
      resum.textContent = modul + ' · ' + avaluacio.pas.resum;
      empremta.textContent = 'Empremta del resultat (sha256): ' + avaluacio.empremta;
      fitxers.replaceChildren();
      for (const [nom, tipus] of [['resultat.json', 'application/json'], ['informe.md', 'text/markdown'], ['entrada.json', 'application/json']]) {
        if (!avaluacio.fitxers[nom]) continue;
        const adreca = URL.createObjectURL(new Blob([avaluacio.fitxers[nom]], { type: tipus }));
        adreces.push(adreca);
        fitxers.appendChild(crea('a', { href: adreca, download: modul + '-' + nom, text: 'Baixa ' + nom }));
      }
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
        diu('success', modul + ' avaluat i desat a l’expedient d’aquesta pestanya. ' + despres);
      } catch (error) {
        diu('notice', error.message);
      } finally {
        ocupat = false;
        pinta();
      }
    }
    botons.M05.onclick = () => avalua('M05', () => {
      if (!carregat()) throw Error('primer has de carregar un JSON.');
      return E.entradaM05(contracte);
    }, 'Ara pots muntar l’entrada M06 amb aquest resultat.');
    botons.M06.onclick = () => avalua('M06', () => contracte.buildM06(), 'Els mòduls següents s’avaluen a la pàgina de l’expedient.');
    botons.M04.onclick = () => avalua('M04', () => {
      if (!carregat()) throw Error('primer has de carregar un JSON.');
      return E.entradaM04(contracte, window.CEDIAL_ACTORS);
    }, 'El motor conserva els rols declarats o pendents i només accepta com a revisats els contrastats amb evidències.');
    botons.munta.onclick = () => {
      const pas = sessio.estat().moduls.M05, avis = $('antecedentStatus');
      try {
        if (!pas) throw Error('avalua primer M05 en aquest navegador.');
        // El M05 de la pestanya pot ser d’un altre cas: muntar-lo substituiria la revisió que hi ha carregada.
        const actual = contracte.build().unitat, avaluada = JSON.parse(pas.entrada).unitat || {};
        if (carregat() && !Object.keys(actual).every(clau => actual[clau] === avaluada[clau])) {
          throw Error('el M05 avaluat en aquesta pestanya és d’una altra unitat (' + String(avaluada.id || 'sense identificador') + '). Avalua primer el M05 d’aquesta revisió.');
        }
        // La mateixa funció que «Munta l’entrada M06», amb l’entrada i el resultat de la sessió en lloc de dos fitxers.
        avis.textContent = contracte.attachM05(pas.entrada, pas.resultat, $('m06Expedient').value);
        avis.className = 'success fingerprint';
        desaRevisio();
        resultat.hidden = true;
        diu('success', 'Entrada M06 muntada amb el M05 avaluat en aquesta pestanya. Revisa els fets de M06 i prem «Avalua M06».');
      } catch (error) {
        avis.className = 'notice fingerprint';
        avis.textContent = 'No s’ha muntat l’entrada M06: ' + error.message;
        diu('notice', avis.textContent);
        if (!$('m06Expedient').value.trim()) $('m06Expedient').focus();
      }
    };
    reintenta.onclick = () => { motor.prepara(true).catch(() => {}); };
    substitueix.onclick = () => {
      if (!window.confirm('Es perdrà la revisió en curs d’aquesta pestanya: fets revisats, evidències i justificacions. Fes servir abans «Desa supervisió» si la vols conservar. Vols continuar?')) return;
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

    // En arribar: primer la revisió en curs d’aquesta pestanya; si no n’hi ha, el formulari que s’hi ha enviat.
    const inicial = sessio.estat();
    let recuperada = false;
    if (inicial.revisio !== null) {
      try {
        contracte.load(JSON.parse(inicial.revisio));
        recuperada = true;
        $('status').textContent = 'S’ha recuperat la revisió en curs d’aquesta pestanya · ' + Object.keys(contracte.snapshot()).length + ' fets.';
      } catch (error) {
        sessio.posaRevisio(null);
        $('status').textContent = 'No s’ha pogut recuperar la revisió en curs d’aquesta pestanya: ' + error.message;
      }
    }
    if (recuperada) {
      formulariNou.hidden = !inicial.formulari_nou;
    } else if (inicial.formulari !== null) {
      try {
        contracte.load(JSON.parse(inicial.formulari));
        sessio.formulariCarregat();
        $('status').textContent = 'S’ha carregat el formulari enviat des d’aquesta pestanya · ' + Object.keys(contracte.snapshot()).length + ' fets detectats.';
      } catch (error) {
        $('status').textContent = 'No s’ha pogut carregar el formulari enviat des d’aquesta pestanya: ' + error.message;
      }
    }
    window.addEventListener('pagehide', desaRevisio);
    pinta();
  }

  window.CEDIAL_PONT = { barra, actualitza, sessio };
  if (window.CEDIAL_REVISOR_CONTRACT) {
    barra('revisor');
    revisor(window.CEDIAL_REVISOR_CONTRACT);
  } else if (window.CEDIAL_FORMULARI_CONTRACT) {
    barra('formulari');
    formulari(window.CEDIAL_FORMULARI_CONTRACT);
  }
})();
