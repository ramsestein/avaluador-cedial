/* Revisió de les regles (P-005, T-026): el que hi fa la persona revisora.

   Escriu el seu nom i, a cada regla, l’aprova amb un tic o hi deixa comentaris. Cada acció es desa com un canvi md
   de la sèrie (correccio.js): al servidor de l’aplicació si la pàgina el té (window.CEDIAL_CANVIS_REGLES, que li
   dona ../dades/regles.js), i a la pestanya si no. L’historial obre, descarrega i recupera cada canvi, i la
   correcció es descarrega en md o en pdf, d’ara o d’un punt anterior. Un md descarregat es torna a carregar. */
'use strict';
(function () {
  const C = window.CEDIAL_CORRECCIO;
  const PDF = window.CEDIAL_PDF;
  const CLAU_PERSONA = 'cedial-persona-regles';
  const CLAU_PESTANYA = 'cedial-correccio-regles';
  const BASE = '../dades/regles/';
  const quatre = n => String(n).padStart(4, '0');
  const $ = id => document.getElementById(id);

  let cataleg = null;
  let magatzem = null;
  let canvis = {};
  let ara = null;
  // El que altres scripts de la pàgina (editor.js) hi pinten cada vegada que la correcció canvia.
  const vistes = [];
  // Les accions es desen una darrere l’altra, en l’ordre en què es fan.
  let cua = Promise.resolve();

  function el(nom, atributs, ...fills) {
    const node = document.createElement(nom);
    for (const [clau, valor] of Object.entries(atributs || {})) {
      if (valor !== null && valor !== undefined && valor !== false) node.setAttribute(clau, valor === true ? '' : String(valor));
    }
    for (const fill of fills.flat(Infinity)) if (fill !== null && fill !== undefined && fill !== '') node.append(fill);
    return node;
  }

  function guardaPersona(valor) {
    try {
      localStorage.setItem(CLAU_PERSONA, valor);
    } catch (error) {
      // Sense emmagatzematge, el nom només dura mentre la pàgina és oberta.
    }
  }

  function persona() {
    return $('persona').value.trim();
  }

  function diuError(text) {
    $('error-correccio').textContent = text;
    $('error-correccio').hidden = !text;
  }

  // --- Desar -----------------------------------------------------------------------------------------------------

  /* Desa el que vol la persona. `vol(estat)` diu l’operació a partir de la correcció d’ara, o null si ja no cal.
     Sense nom no es desa res. Si no es desa, `avisa` diu per què. Torna false si no s’ha desat. */
  function desa(vol, avisa = diuError) {
    if (!persona()) {
      avisa('Escriu el teu nom abans de desar cap canvi.');
      $('persona').focus();
      return Promise.resolve(false);
    }
    const qui = persona();
    const feina = cua.then(async () => {
      try {
        const fet = await C.desa({ magatzem, canvis, vol, persona: qui, ara: () => new Date().toISOString(), cataleg });
        canvis = fet.canvis;
        diuError('');
        return Boolean(fet.desat);
      } catch (error) {
        if (!(error instanceof C.ErrorCorreccio)) throw error;
        avisa(error.message);
        return false;
      } finally {
        mostra();
      }
    });
    // Un error que no és de la correcció surt a qui ha demanat de desar, i la cua continua.
    cua = feina.catch(() => false);
    return feina;
  }

  const aprovacioDe = regla => (ara.estat.regles[regla] && ara.estat.regles[regla].aprovacio) || null;

  function canviaAprovacio(casella, regla, taula) {
    const aprova = casella.checked;
    // El tic no canvia fins que el canvi és desat: el que es veu és el que hi ha a la sèrie.
    casella.checked = !aprova;
    desa(estat => {
      const aprovada = Boolean(estat.regles[regla] && estat.regles[regla].aprovacio);
      if (aprova) return aprovada && estat.regles[regla].aprovacio.taula === taula ? null : { tipus: 'aprova', regla, taula };
      return aprovada ? { tipus: 'treu-aprovacio', regla } : null;
    });
  }

  async function comenta(regla, camp) {
    const text = camp.value.trim();
    if (!text) {
      diuError('Escriu el comentari abans d’afegir-lo.');
      camp.focus();
      return;
    }
    if (await desa(() => ({ tipus: 'comenta', regla, text }))) camp.value = '';
  }

  // --- La revisió de cada regla ----------------------------------------------------------------------------------

  // El bloc de revisió d’una regla o d’una condició de M19 (`tipus`), que pagina.js deixa buit dins del seu desplegable.
  function bloc(contenidor, regla, taula, tipus) {
    const casella = el('input', { type: 'checkbox', id: 'aprova-' + regla });
    casella.addEventListener('change', () => canviaAprovacio(casella, regla, taula));
    const camp = el('textarea', { id: 'comentari-' + regla, rows: 3, maxlength: 8000 });
    const boto = el('button', { type: 'button', id: 'comenta-' + regla }, 'Afegeix el comentari');
    boto.addEventListener('click', () => comenta(regla, camp));
    contenidor.replaceChildren(
      el('h4', null, 'La teva revisió'),
      el('p', { class: 'tic' }, casella, ' ', el('label', { for: 'aprova-' + regla },
        tipus === 'condicio' ? 'Aprovo aquesta condició tal com és a la taula de decisió'
          : taula ? 'Aprovo aquesta regla tal com és a la taula de decisió' : 'Aprovo aquesta regla nova tal com està redactada')),
      el('p', { class: 'meta', id: 'estat-' + regla }),
      el('ul', { class: 'comentaris', id: 'comentaris-' + regla }),
      el('p', { class: 'camp' }, el('label', { for: 'comentari-' + regla }, 'Comentari'), camp),
      el('p', null, boto));
  }

  function mostraRegla(contenidor) {
    const regla = contenidor.getAttribute('data-regla');
    // Una regla nova no té taula: l’aprovació és de la seva redacció, i editar-la la treu.
    const taula = contenidor.getAttribute('data-taula') || null;
    const aprovacio = aprovacioDe(regla);
    const revisio = ara.estat.regles[regla];
    const altraTaula = aprovacio && aprovacio.taula !== taula;
    // La casella diu el que hi ha a la sèrie: també el seu atribut, que és el que torna a mostrar si es restableix.
    $('aprova-' + regla).checked = Boolean(aprovacio);
    $('aprova-' + regla).defaultChecked = Boolean(aprovacio);
    $('estat-' + regla).textContent = !aprovacio ? 'Ningú no l’ha aprovada en aquesta revisió.'
      : 'Aprovada per ' + aprovacio.persona + ' el ' + C.dataLlegible(aprovacio.data) + '.'
        + (altraTaula ? ' Es va aprovar sobre la versió ' + aprovacio.taula + ' de la taula, i ara és la ' + taula
          + ': cal tornar-la a revisar.' : '');
    $('comentaris-' + regla).replaceChildren(...(revisio ? revisio.comentaris : []).map(comentari => el('li', null,
      el('span', { class: 'qui' }, comentari.persona + ' · ' + C.dataLlegible(comentari.data)),
      el('span', { class: 'text' }, comentari.text))));
    const insignia = $('insignia-' + regla);
    insignia.textContent = !aprovacio ? 'Pendent d’aprovació' : altraTaula ? 'Cal tornar-la a revisar' : 'Aprovada a la revisió';
    insignia.className = 'badge ' + (aprovacio && !altraTaula ? 'ok' : 'warn');
    const nombre = revisio ? revisio.comentaris.length : 0;
    const quants = $('quants-' + regla);
    quants.textContent = nombre === 1 ? '1 comentari' : nombre + ' comentaris';
    quants.hidden = !nombre;
  }

  // --- L’historial ---------------------------------------------------------------------------------------------

  function baixa(nom, contingut, tipus) {
    const adreca = URL.createObjectURL(new Blob([contingut], { type: tipus }));
    const enllac = el('a', { href: adreca, download: nom, hidden: true });
    document.body.append(enllac);
    enllac.click();
    enllac.remove();
    setTimeout(() => URL.revokeObjectURL(adreca), 1000);
  }

  // La correcció en un punt de la sèrie: el número del darrer canvi que hi compta.
  function baixaCorreccio(fins, format) {
    const dades = { estat: ara.anteriors[fins], historial: ara.historial, cataleg, fins, ara: new Date().toISOString() };
    const nom = 'correccio-regles-' + quatre(fins);
    if (format === 'md') baixa(nom + '.md', C.mdCorreccio(dades), 'text/markdown;charset=utf-8');
    else baixa(nom + '.pdf', PDF.pdf(C.documentCorreccio(dades), 'Correcció de les regles · ' + quatre(fins)), 'application/pdf');
  }

  function obre(canvi) {
    $('t-canvi-obert').textContent = 'Canvi ' + quatre(canvi.n);
    $('text-canvi').textContent = canvi.text;
    $('canvi-obert').hidden = false;
  }

  function recupera(n) {
    const pregunta = 'Vols tornar la correcció a com era després del canvi ' + quatre(n) + '? Es desarà com un canvi '
      + 'nou: l’historial no perd res.';
    if (window.confirm(pregunta)) desa(() => ({ tipus: 'recupera', fins: n }));
  }

  function boto(id, text, etiqueta, fes) {
    const node = el('button', { type: 'button', id, 'aria-label': etiqueta, class: 'petit' }, text);
    node.addEventListener('click', fes);
    return node;
  }

  function filaHistorial(canvi) {
    const n = quatre(canvi.n);
    return el('li', null,
      el('p', null, el('strong', null, n), ' · ' + C.dataLlegible(canvi.data) + ' · ' + canvi.persona + ' — ' + canvi.fet),
      el('p', { class: 'accions' },
        boto('obre-' + n, 'Obre', 'Obre el canvi ' + n, () => obre(canvi)),
        boto('baixa-' + n, 'Descarrega el canvi', 'Descarrega el canvi ' + n, () => baixa(canvi.nom, canvi.text, 'text/markdown;charset=utf-8')),
        boto('md-' + n, 'Correcció en aquest punt (md)', 'Correcció en aquest punt (md), després del canvi ' + n, () => baixaCorreccio(canvi.n, 'md')),
        boto('pdf-' + n, 'Correcció en aquest punt (pdf)', 'Correcció en aquest punt (pdf), després del canvi ' + n, () => baixaCorreccio(canvi.n, 'pdf')),
        boto('recupera-' + n, 'Recupera aquest punt', 'Recupera aquest punt, després del canvi ' + n, () => recupera(canvi.n))));
  }

  // --- Carregar una correcció descarregada ---------------------------------------------------------------------

  async function carrega(camp) {
    const fitxer = camp.files && camp.files[0];
    if (!fitxer) return;
    camp.value = '';
    let estat;
    try {
      estat = C.llegeixCorreccio(await fitxer.text());
    } catch (error) {
      if (!(error instanceof C.ErrorCorreccio)) throw error;
      diuError(error.message);
      return;
    }
    const pregunta = 'Vols carregar la correcció de «' + fitxer.name + '»? Substituirà la d’ara com un canvi nou: '
      + 'l’historial no perd res.';
    if (window.confirm(pregunta)) desa(() => ({ tipus: 'importa', origen: fitxer.name, estat }));
  }

  // --- Tot plegat ----------------------------------------------------------------------------------------------

  function mostra() {
    ara = C.reconstrueix(canvis, cataleg);
    vistes.forEach(vista => vista(ara));
    document.querySelectorAll('.revisio[data-regla]:not([data-preparat])').forEach(contenidor => {
      bloc(contenidor, contenidor.getAttribute('data-regla'), contenidor.getAttribute('data-taula') || null,
        contenidor.getAttribute('data-tipus'));
      contenidor.setAttribute('data-preparat', '');
    });
    document.querySelectorAll('.revisio[data-regla]').forEach(mostraRegla);
    const regles = cataleg.moduls.flatMap(modul => modul.regles);
    const aprovades = regles.filter(una => aprovacioDe(una.id)).length;
    const condicions = cataleg.moduls.flatMap(modul => modul.condicions || []);
    const condicionsAprovades = condicions.filter(una => aprovacioDe(una.id)).length;
    const comentaris = Object.values(ara.estat.regles).reduce((suma, una) => suma + una.comentaris.length, 0);
    const noves = Object.values(ara.estat.noves).filter(nova => !nova.retirada).length;
    $('recompte-correccio').textContent = aprovades + ' de ' + regles.length + ' regles aprovades · '
      + (condicions.length ? condicionsAprovades + ' de ' + condicions.length + ' condicions aprovades · ' : '')
      + (comentaris === 1 ? '1 comentari' : comentaris + ' comentaris') + ' · '
      + (!noves ? '' : noves === 1 ? '1 regla nova · ' : noves + ' regles noves · ')
      + (ara.historial.length === 1 ? '1 canvi desat' : ara.historial.length + ' canvis desats') + '.';
    $('avisos-correccio').replaceChildren(...ara.avisos.map(avis => el('li', null, avis)));
    $('avisos-correccio').hidden = !ara.avisos.length;
    $('nombre-canvis').textContent = String(ara.historial.length);
    $('llista-canvis').replaceChildren(...ara.historial.slice().reverse().map(filaHistorial));
  }

  function prepara() {
    cataleg = window.CEDIAL_CATALEG_REGLES;
    if (!C || !PDF || !cataleg || !Array.isArray(cataleg.moduls)) return;
    const servidor = window.CEDIAL_CANVIS_REGLES;
    if (servidor && servidor.canvis && typeof servidor.canvis === 'object') {
      magatzem = C.magatzemServidor(window.fetch.bind(window), BASE);
      canvis = { ...servidor.canvis };
      $('on-es-desa').textContent = 'La correcció es desa al servidor de l’aplicació, un fitxer md per canvi, i la veu '
        + 'qualsevol persona que obri aquesta pàgina. Es perd quan es torna a desplegar l’aplicació: descarrega-la en md '
        + 'per conservar-la.';
    } else {
      magatzem = C.magatzemPestanya(window.sessionStorage, CLAU_PESTANYA);
      canvis = magatzem.tots();
      $('on-es-desa').textContent = 'Aquesta pàgina no la serveix el servidor de l’aplicació: la correcció es desa només '
        + 'en aquesta pestanya i es perd en tancar-la. Descarrega-la en md per conservar-la.';
    }
    try {
      $('persona').value = localStorage.getItem(CLAU_PERSONA) || '';
    } catch (error) {
      $('persona').value = '';
    }
    $('persona').addEventListener('input', () => guardaPersona($('persona').value));
    // Ara és després del darrer canvi de la sèrie.
    $('baixa-md').addEventListener('click', () => baixaCorreccio(ara.seguent - 1, 'md'));
    $('baixa-pdf').addEventListener('click', () => baixaCorreccio(ara.seguent - 1, 'pdf'));
    $('carrega').addEventListener('change', () => carrega($('carrega')));
    mostra();
    $('correccio').hidden = false;
  }

  window.CEDIAL_REVISIO = { desa, persona, el, afegeixVista: vista => vistes.push(vista), estat: () => ara };
  document.addEventListener('DOMContentLoaded', prepara);
})();
