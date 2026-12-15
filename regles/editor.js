/* Editor de regles noves (P-005, T-027): la persona revisora proposa una regla que no és a les taules.

   L’escriu en text lliure, crea les variables d’entrada que necessita (de zero o a partir d’una pregunta del
   formulari) i en dibuixa el marc lògic en blocs: grups de condicions, «totes» o «alguna», com a molt tres nivells.
   Mentre l’edita, la pàgina la llegeix en paraules. Desar-la, editar-la i retirar-la són canvis de la sèrie
   (noves.js), i la regla es comenta i s’aprova com les altres (revisio.js). El motor no l’aplica (ADR-004). */
'use strict';
(function () {
  const N = window.CEDIAL_NOVES;
  const R = window.CEDIAL_REVISIO;
  const C = window.CEDIAL_CORRECCIO;
  if (!N || !R || !C) return;
  const $ = id => document.getElementById(id);
  const NOMS_OPERADORS = { es: 'és', 'no-es': 'no és', 'mes-gran': 'és més gran que', 'mes-petit': 'és més petit que',
    conte: 'conté', desconegut: 'no se sap' };

  let cataleg = null;
  let esborrany = null;
  let editant = null;
  let darreres = '';
  const obertes = new Set();

  const el = R.el;

  function tria(id, opcions, valor) {
    return el('select', { id }, opcions.map(([clau, text]) => el('option', { value: clau, selected: clau === valor }, text)));
  }

  // --- L’esborrany -------------------------------------------------------------------------------------------------

  const buit = () => ({ modul: '', titol: '', text: '', variables: [], logica: { tipus: 'grup', mode: 'totes', condicions: [] },
    resultat: '', altrament: '', si_desconegut: '', fonts: '' });

  const opcionsDe = variable => (variable.tipus === 'opcions' ? variable.opcions : []);
  function perDefecte(variable) {
    if (!variable) return { operador: 'es', valor: '' };
    return { operador: 'es', valor: variable.tipus === 'si-no' ? true : variable.tipus === 'opcions' ? (opcionsDe(variable)[0] || '') : '' };
  }

  // El grup o la condició d’un camí: «g» és el grup de dalt; «g-1-0», la primera condició del segon element.
  function node(cami) {
    let actual = esborrany.logica;
    for (const lloc of cami.split('-').slice(1)) actual = actual.condicions[Number(lloc)];
    return actual;
  }
  const pare = cami => node(cami.split('-').slice(0, -1).join('-'));
  const nivell = cami => cami.split('-').length;

  // L’esborrany tal com el validaria noves.js; sense condicions, la regla no té marc lògic.
  function regla(id) {
    return {
      ...esborrany,
      id,
      variables: esborrany.variables.map(una => ({ ...una, opcions: opcionsDe(una) })),
      logica: esborrany.logica.condicions.length ? esborrany.logica : null,
    };
  }

  // --- Dibuixar-lo --------------------------------------------------------------------------------------------------

  function camp(id, etiqueta, entrada) {
    return el('p', { class: 'camp' }, el('label', { for: id }, etiqueta), entrada);
  }

  function escolta(entrada, clau, objecte, despres) {
    entrada.addEventListener('input', () => {
      objecte[clau] = entrada.value;
      (despres || llegeix)();
    });
    entrada.addEventListener('change', () => {
      objecte[clau] = entrada.value;
      (despres || llegeix)();
    });
    return entrada;
  }

  function variableEditor(variable, lloc) {
    const id = 'variable-' + lloc;
    const nom = el('input', { id: id + '-nom', value: variable.nom, maxlength: 40, autocomplete: 'off', 'aria-describedby': id + '-ajuda' });
    nom.addEventListener('input', () => {
      const abans = variable.nom;
      variable.nom = nom.value.trim();
      reanomena(esborrany.logica, abans, variable.nom);
      pintaLogica();
    });
    const tipus = tria(id + '-tipus', Object.entries(N.TIPUS).map(([clau, text]) => [clau, text[0].toUpperCase() + text.slice(1)]), variable.tipus);
    tipus.addEventListener('change', () => {
      variable.tipus = tipus.value;
      reinicia(esborrany.logica, variable);
      pintaVariables();
      pintaLogica();
    });
    const opcions = el('textarea', { id: id + '-opcions', rows: 3 }, variable.opcions.join('\n'));
    opcions.addEventListener('input', () => {
      variable.opcions = opcions.value.split('\n').map(opcio => opcio.trim()).filter(Boolean);
      pintaLogica();
    });
    const treu = el('button', { type: 'button', class: 'petit', id: id + '-treu' }, 'Treu la variable');
    treu.addEventListener('click', () => {
      esborrany.variables.splice(lloc, 1);
      oblida(esborrany.logica, variable.nom);
      pintaVariables();
      pintaLogica();
    });
    return el('fieldset', { class: 'variable', id },
      el('legend', null, 'Variable ' + (lloc + 1) + (variable.origen ? ' · de la pregunta ' + variable.origen : '')),
      camp(id + '-nom', 'Nom curt', nom),
      el('p', { class: 'meta', id: id + '-ajuda' }, 'Lletres minúscules sense accents, xifres i guionets: és com el marc lògic l’anomena.'),
      camp(id + '-pregunta', 'Pregunta que l’omple', escolta(el('textarea', { id: id + '-pregunta', rows: 2 }, variable.pregunta), 'pregunta', variable)),
      camp(id + '-tipus', 'Tipus de resposta', tipus),
      el('p', { class: 'camp', hidden: variable.tipus !== 'opcions' }, el('label', { for: id + '-opcions' }, 'Opcions, una per línia'), opcions),
      camp(id + '-qui', 'Qui la respon', escolta(tria(id + '-qui', [['sollicitant', 'La persona sol·licitant'], ['revisor', 'La persona revisora']], variable.qui), 'qui', variable)),
      camp(id + '-revisio', 'Què s’ha de revisar', escolta(el('textarea', { id: id + '-revisio', rows: 2 }, variable.revisio), 'revisio', variable)),
      el('p', null, treu));
  }

  // Les condicions que fan servir una variable segueixen el seu nom, es reinicien si canvia de tipus i marxen amb ella.
  function recorre(grup, fes) {
    grup.condicions.forEach(un => (un.tipus === 'grup' ? recorre(un, fes) : fes(un)));
  }
  function reanomena(grup, abans, ara) {
    recorre(grup, condicio => { if (condicio.variable === abans) condicio.variable = ara; });
  }
  function reinicia(grup, variable) {
    recorre(grup, condicio => { if (condicio.variable === variable.nom) Object.assign(condicio, perDefecte(variable)); });
  }
  function oblida(grup, nom) {
    grup.condicions = grup.condicions.filter(un => un.tipus === 'grup' || un.variable !== nom);
    grup.condicions.filter(un => un.tipus === 'grup').forEach(un => oblida(un, nom));
  }

  function pintaVariables() {
    $('llista-variables').replaceChildren(...esborrany.variables.map(variableEditor));
    const preguntes = esborrany.modul && cataleg.moduls.find(un => un.id === esborrany.modul);
    const llista = preguntes ? Object.entries(preguntes.preguntes) : [];
    $('pregunta-existent').replaceChildren(
      el('option', { value: '' }, llista.length ? 'Tria una pregunta del mòdul' : 'Tria primer un mòdul amb preguntes'),
      ...llista.map(([id, pregunta]) => el('option', { value: id }, id + ' · ' + pregunta.text)));
    llegeix();
  }

  function valorEditor(condicio, variable, cami) {
    const id = 'valor-' + cami;
    if (!variable || condicio.operador === 'desconegut') return null;
    let entrada;
    if (variable.tipus === 'si-no') {
      entrada = tria(id, [['si', 'sí'], ['no', 'no']], condicio.valor === false ? 'no' : 'si');
      entrada.addEventListener('change', () => { condicio.valor = entrada.value === 'si'; llegeix(); });
    } else if (variable.tipus === 'opcions') {
      entrada = tria(id, opcionsDe(variable).map(opcio => [opcio, opcio]), condicio.valor);
      entrada.addEventListener('change', () => { condicio.valor = entrada.value; llegeix(); });
    } else {
      entrada = escolta(el('input', { id, type: variable.tipus === 'nombre' ? 'number' : 'text', value: condicio.valor }), 'valor', condicio);
    }
    return [el('label', { for: id, class: 'amagada' }, 'Valor'), entrada];
  }

  function condicioEditor(condicio, cami) {
    const variable = esborrany.variables.find(una => una.nom === condicio.variable);
    const quina = tria('variable-' + cami, esborrany.variables.map(una => [una.nom, una.nom]), condicio.variable);
    quina.addEventListener('change', () => {
      condicio.variable = quina.value;
      Object.assign(condicio, perDefecte(esborrany.variables.find(una => una.nom === quina.value)));
      pintaLogica();
    });
    const operadors = variable ? N.OPERADORS[variable.tipus] : ['es'];
    const operador = tria('operador-' + cami, operadors.map(clau => [clau, NOMS_OPERADORS[clau]]), condicio.operador);
    operador.addEventListener('change', () => {
      condicio.operador = operador.value;
      if (operador.value === 'desconegut') condicio.valor = null;
      else if (condicio.valor === null) condicio.valor = perDefecte(variable).valor;
      pintaLogica();
    });
    return el('li', { class: 'condicio', id: 'condicio-' + cami },
      el('label', { for: 'variable-' + cami, class: 'amagada' }, 'Variable'), quina, ' ',
      el('label', { for: 'operador-' + cami, class: 'amagada' }, 'Condició'), operador, ' ',
      valorEditor(condicio, variable, cami), ' ',
      botoTreu(cami, 'Treu la condició'));
  }

  function botoTreu(cami, etiqueta) {
    const boto = el('button', { type: 'button', class: 'petit', id: 'treu-' + cami, 'aria-label': etiqueta }, 'Treu');
    boto.addEventListener('click', () => {
      pare(cami).condicions.splice(Number(cami.split('-').pop()), 1);
      pintaLogica();
    });
    return boto;
  }

  function grupEditor(grup, cami) {
    const mode = tria('mode-' + cami, [['totes', 'totes aquestes condicions'], ['alguna', 'alguna d’aquestes condicions']], grup.mode);
    mode.addEventListener('change', () => { grup.mode = mode.value; llegeix(); });
    const afegeix = el('button', { type: 'button', class: 'petit', id: 'afegeix-condicio-' + cami, disabled: !esborrany.variables.length },
      'Afegeix una condició');
    afegeix.addEventListener('click', () => {
      const variable = esborrany.variables[0];
      grup.condicions.push({ tipus: 'condicio', variable: variable.nom, ...perDefecte(variable) });
      pintaLogica();
    });
    let subgrup = null;
    if (nivell(cami) < N.MAXIM_NIVELLS) {
      subgrup = el('button', { type: 'button', class: 'petit', id: 'afegeix-grup-' + cami }, 'Afegeix un grup');
      subgrup.addEventListener('click', () => {
        grup.condicions.push({ tipus: 'grup', mode: 'totes', condicions: [] });
        pintaLogica();
      });
    }
    return el('div', { class: 'grup', id: 'grup-' + cami, role: 'group', 'aria-labelledby': 't-mode-' + cami },
      el('p', { class: 'capcalera' }, el('label', { for: 'mode-' + cami, id: 't-mode-' + cami }, cami === 'g' ? 'S’aplica quan es compleixen' : 'Grup: es compleixen'),
        ' ', mode, cami === 'g' ? null : [' ', botoTreu(cami, 'Treu el grup')]),
      grup.condicions.length
        ? el('ul', null, grup.condicions.map((un, lloc) => (un.tipus === 'grup'
          ? el('li', null, grupEditor(un, cami + '-' + lloc)) : condicioEditor(un, cami + '-' + lloc))))
        : el('p', { class: 'meta' }, cami === 'g' ? 'Encara no hi ha cap condició: sense, la regla s’aplica com diu el text.' : 'Aquest grup encara no té cap condició.'),
      el('p', { class: 'accions' }, afegeix, subgrup));
  }

  function pintaLogica() {
    const avis = esborrany.variables.length ? [] : [el('p', { class: 'meta' }, 'Per afegir condicions, crea primer alguna variable.')];
    $('logica').replaceChildren(grupEditor(esborrany.logica, 'g'), ...avis);
    llegeix();
  }

  // La regla en paraules, mentre s’escriu.
  function llegeix() {
    const blocs = N.llegeix({ ...regla(''), text: esborrany.text || '(Encara no hi ha text.)', resultat: esborrany.resultat || '(Encara no hi ha resultat.)' });
    $('lectura').replaceChildren(...pintaBlocs(blocs));
  }

  // Blocs de noves.js com a paràgrafs i llistes niades.
  function pintaBlocs(blocs) {
    const sortida = [];
    let llistes = [];
    for (const bloc of blocs) {
      if (bloc.tipus !== 'element') {
        llistes = [];
        sortida.push(el('p', null, bloc.text));
        continue;
      }
      while (llistes.length > bloc.nivell + 1) llistes.pop();
      while (llistes.length < bloc.nivell + 1) {
        const llista = el('ul');
        if (llistes.length) (llistes.at(-1).lastElementChild || llistes.at(-1)).append(llista);
        else sortida.push(llista);
        llistes.push(llista);
      }
      llistes.at(-1).append(el('li', null, bloc.text));
    }
    return sortida;
  }

  function obre(id) {
    editant = id;
    const nova = id ? R.estat().estat.noves[id] : null;
    esborrany = nova ? JSON.parse(JSON.stringify({ ...buit(), ...nova })) : buit();
    if (!esborrany.logica) esborrany.logica = buit().logica;
    for (const clau of ['retirada', 'proposada', 'editada', 'id']) delete esborrany[clau];
    $('t-editor').textContent = id ? 'Edita la regla ' + id : 'Regla nova';
    for (const [clau, camp] of [['modul', 'nova-modul'], ['titol', 'nova-titol'], ['text', 'nova-text'], ['resultat', 'nova-resultat'],
      ['altrament', 'nova-altrament'], ['si_desconegut', 'nova-si-desconegut'], ['fonts', 'nova-fonts']]) {
      $(camp).value = esborrany[clau];
    }
    diu('');
    pintaVariables();
    pintaLogica();
    $('editor').hidden = false;
    $('nova-titol').focus();
  }

  function tanca() {
    $('editor').hidden = true;
    esborrany = null;
    editant = null;
  }

  function diu(text) {
    $('error-editor').textContent = text;
    $('error-editor').hidden = !text;
  }

  async function desa() {
    if (!R.persona()) {
      diu('Escriu el teu nom abans de desar cap canvi.');
      return;
    }
    const id = editant || N.seguentId(R.estat().estat);
    try {
      N.valida(regla(id));
    } catch (error) {
      if (!(error instanceof C.ErrorCorreccio)) throw error;
      diu(error.message);
      return;
    }
    const proposta = regla(id);
    const vol = editant
      ? () => ({ tipus: 'edita-regla', regla: proposta })
      : estat => ({ tipus: 'nova-regla', regla: { ...proposta, id: N.seguentId(estat) } });
    if (await R.desa(vol, diu)) tanca();
  }

  function retira(id) {
    if (window.confirm('Vols retirar la regla nova ' + id + '? Es desarà com un canvi nou: l’historial no perd res.')) {
      R.desa(estat => (estat.noves[id] && !estat.noves[id].retirada ? { tipus: 'retira-regla', regla: id } : null));
    }
  }

  // --- La llista de regles noves -------------------------------------------------------------------------------------

  function quiIQuan(nova) {
    const parts = ['Proposada per ' + nova.proposada.persona + ' el ' + C.dataLlegible(nova.proposada.data)];
    if (nova.editada) parts.push('editada per ' + nova.editada.persona + ' el ' + C.dataLlegible(nova.editada.data));
    return parts.join('; ') + '.';
  }

  function reglaNova(id, nova) {
    const accions = [];
    if (!nova.retirada) {
      const edita = el('button', { type: 'button', class: 'petit', id: 'edita-' + id }, 'Edita');
      edita.addEventListener('click', () => obre(id));
      const treu = el('button', { type: 'button', class: 'petit', id: 'retira-' + id }, 'Retira');
      treu.addEventListener('click', () => retira(id));
      accions.push(edita, ' ', treu);
    }
    const detalls = el('details', { class: 'regla', id: 'regla-' + id, open: obertes.has(id) },
      el('summary', null, el('span', { class: 'codi' }, id), ' ', el('span', { class: 'titol' }, nova.titol), ' ',
        el('span', { class: 'meta' }, '(' + nova.modul + ')'), ' ',
        nova.retirada ? el('span', { class: 'badge' }, 'Retirada') : null, ' ',
        el('span', { class: 'badge warn', id: 'insignia-' + id }, 'Pendent d’aprovació'), ' ',
        el('span', { class: 'badge', id: 'quants-' + id, hidden: true })),
      el('div', { class: 'cos' },
        el('p', { class: 'meta' }, quiIQuan(nova) + ' És una proposta: el motor no l’aplica.'),
        pintaBlocs(N.llegeix(nova)),
        accions.length ? el('p', { class: 'accions' }, accions) : null,
        el('div', { class: 'revisio', 'data-regla': id, 'data-taula': '' })));
    detalls.addEventListener('toggle', () => (detalls.open ? obertes.add(id) : obertes.delete(id)));
    return detalls;
  }

  // Es torna a pintar només si les regles noves han canviat: el que s’escriu als seus comentaris no es perd.
  function pintaNoves(ara) {
    const noves = JSON.stringify(ara.estat.noves);
    if (noves === darreres) return;
    darreres = noves;
    const ids = Object.keys(ara.estat.noves).sort();
    $('llista-noves').replaceChildren(...(ids.length ? ids.map(id => reglaNova(id, ara.estat.noves[id]))
      : [el('p', { class: 'buit' }, 'Encara no s’ha proposat cap regla nova.')]));
  }

  function prepara() {
    cataleg = window.CEDIAL_CATALEG_REGLES;
    if (!cataleg || !Array.isArray(cataleg.moduls)) return;
    $('nova-modul').replaceChildren(el('option', { value: '' }, 'Tria un mòdul'),
      ...cataleg.moduls.map(modul => el('option', { value: modul.id }, modul.id + ' · ' + modul.funcio)));
    for (const [clau, camp] of [['titol', 'nova-titol'], ['text', 'nova-text'], ['resultat', 'nova-resultat'],
      ['altrament', 'nova-altrament'], ['si_desconegut', 'nova-si-desconegut'], ['fonts', 'nova-fonts']]) {
      for (const tipus of ['input', 'change']) $(camp).addEventListener(tipus, () => { if (esborrany) { esborrany[clau] = $(camp).value; llegeix(); } });
    }
    $('nova-modul').addEventListener('change', () => { esborrany.modul = $('nova-modul').value; pintaVariables(); });
    $('nova').addEventListener('click', () => obre(null));
    $('cancel-la').addEventListener('click', tanca);
    $('afegeix-variable').addEventListener('click', () => {
      esborrany.variables.push({ nom: 'variable-' + (esborrany.variables.length + 1), pregunta: '', tipus: 'si-no', opcions: [], qui: 'sollicitant', revisio: '', origen: null });
      pintaVariables();
      pintaLogica();
    });
    $('afegeix-de-pregunta').addEventListener('click', () => {
      const id = $('pregunta-existent').value;
      const modul = cataleg.moduls.find(un => un.id === esborrany.modul);
      const pregunta = id && modul && modul.preguntes[id];
      if (!pregunta) {
        diu('Tria una pregunta del mòdul.');
        return;
      }
      esborrany.variables.push({ nom: id.toLowerCase(), pregunta: pregunta.text, tipus: 'si-no', opcions: [],
        qui: Object.prototype.hasOwnProperty.call(N.QUI, pregunta.qui) ? pregunta.qui : 'sollicitant',
        revisio: pregunta.evidencia || '', origen: id });
      diu('');
      pintaVariables();
      pintaLogica();
    });
    $('editor').addEventListener('submit', event => {
      event.preventDefault();
      desa();
    });
    $('noves').hidden = false;
  }

  R.afegeixVista(pintaNoves);
  document.addEventListener('DOMContentLoaded', prepara);
})();
