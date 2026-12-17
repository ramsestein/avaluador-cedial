/* DOM mínim: executa amb Node els scripts d’una pàgina i retorna la pàgina tal com queda.

   El fa servir tests/test_accessibilitat.py per comprovar també el que les pàgines escriuen amb JavaScript
   (RNF-006). Només fa servir Node, sense cap biblioteca.

   No és un navegador. Implementa el que els scripts de les pàgines fan servir, i el que no implementa ho diu:
   llegir o escriure una propietat del DOM que aquí no hi és queda anotat a «mancances», i un script que peta, a
   «errors». Res d’això no passa en silenci. No calcula estils ni disposició, no carrega imatges ni fulls
   d’estil, no navega, i el motor no s’hi executa: el `Worker` no respon (o falla, si una acció ho demana).

   Entrada, en JSON, per l’entrada estàndard:
     html       el text de la pàgina
     pagina     la seva ruta dins del lloc: els scripts i les peticions relatives es resolen des d’aquí
     arrel      la carpeta on són els fitxers del lloc
     publicats  les rutes que el lloc publica: només aquestes es llegeixen del disc (sense llista, qualsevol)
     fitxers    ruta → contingut, per als fitxers del lloc que no són al disc
     accions    el que fa la persona, en ordre: {clic: selector}, {fitxer: selector, ruta},
                {escriu: selector, valor}, {espera: mil·lisegons}. Amb «text», l’element és el primer del
                selector que té aquest text. Una acció sobre un element desactivat o amagat (`disabled`, `hidden`)
                és un error: una persona no la pot fer. {motor: 'falla'} no és de la persona: el motor que la
                pàgina ha engegat no es pot carregar
   Sortida, en JSON, per la sortida estàndard: {html, errors, mancances, avisos}. */
'use strict';
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const entrada = JSON.parse(fs.readFileSync(0, 'utf8'));
const informe = { html: '', errors: [], mancances: [], avisos: [] };
// Què s’està executant: acompanya cada error i cada mancança.
let enMarxa = 'la càrrega de la pàgina';
function anota(llista, text) {
  if (!informe[llista].includes(text)) informe[llista].push(text);
}
// L’error i el lloc del script on ha passat, sense les línies d’aquest fitxer.
function missatge(error) {
  if (!(error instanceof Error)) return String(error);
  const passos = String(error.stack || '').split('\n').filter(linia => /^\s+at /.test(linia));
  const lloc = passos.find(linia => !linia.includes('dom_minim') && !linia.includes('node:'));
  return error.name + ': ' + error.message + (lloc ? ' (' + lloc.trim().replace(/^at /, '') + ')' : '');
}
function protegit(accio) {
  try {
    return accio();
  } catch (error) {
    anota('errors', enMarxa + ': ' + missatge(error));
    return undefined;
  }
}
const OBERTA = { writable: true, configurable: true, enumerable: true };
const global_ = (nom, valor) => Object.defineProperty(globalThis, nom, { value: valor, ...OBERTA });

// --- Esdeveniments ----------------------------------------------------------------------------------------------

class Esdeveniment {
  constructor(tipus, opcions = {}) {
    Object.assign(this, opcions);
    this.type = String(tipus);
    this.bubbles = Boolean(opcions.bubbles);
    this.cancelable = Boolean(opcions.cancelable);
    this.detail = opcions.detail === undefined ? null : opcions.detail;
    this.defaultPrevented = false;
    this.target = null;
    this.currentTarget = null;
    this.aturat = false;
  }
  preventDefault() { if (this.cancelable) this.defaultPrevented = true; }
  stopPropagation() { this.aturat = true; }
  stopImmediatePropagation() { this.aturat = true; this.immediat = true; }
}

// El que un objecte del DOM no té: es diu, no es dona per bo. Els manejadors «on…» sí que s’hi poden posar.
function falta(que, receptor) {
  anota('mancances', que + nomDe(receptor) + ', que el DOM mínim no té (' + enMarxa + ')');
}
const SENSE_AVIS = new Set(['then', 'toJSON', 'inspect', 'nodeType']);
const TRAMPA = new Proxy(Object.create(null), {
  get(_, clau, receptor) {
    if (typeof clau === 'symbol') return undefined;
    if (clau in Object.prototype) return Object.prototype[clau];
    if (clau.startsWith('on')) return null;
    if (!SENSE_AVIS.has(clau)) falta('es llegeix «' + clau + '» de ', receptor);
    return undefined;
  },
  set(_, clau, valor, receptor) {
    if (!String(clau).startsWith('on')) falta('es posa «' + String(clau) + '» a ', receptor);
    return Reflect.defineProperty(receptor, clau, { value: valor, ...OBERTA });
  },
  has(_, clau) { return clau in Object.prototype; },
});
function nomDe(cosa) {
  return protegit(() => (cosa.nodeType === 1 ? '<' + cosa.localName + '>' : cosa.constructor.name)) || 'un objecte';
}

// Tot el que rep esdeveniments: els nodes, la finestra, el lector de fitxers.
class Diana {
  escoltes = new Map();
  parentNode = null;
  addEventListener(tipus, escolta, opcions) {
    if (!escolta) return;
    const captura = opcions === true || Boolean(opcions && opcions.capture);
    const llista = this.escoltes.get(tipus) || [];
    const repetit = llista.some(un => un.escolta === escolta && un.captura === captura);
    if (!repetit) llista.push({ escolta, captura, unCop: Boolean(opcions && opcions.once) });
    this.escoltes.set(tipus, llista);
  }
  removeEventListener(tipus, escolta, opcions) {
    const captura = opcions === true || Boolean(opcions && opcions.capture);
    const queden = (this.escoltes.get(tipus) || []).filter(un => !(un.escolta === escolta && un.captura === captura));
    this.escoltes.set(tipus, queden);
  }
  // Avisa els escoltes d’aquest objecte. `fase`: 'captura', 'diana' o 'bombolla'.
  avisa(esdeveniment, fase) {
    const amo = this === finestra ? globalThis : this;
    esdeveniment.currentTarget = amo;
    const propi = fase === 'captura' ? null : amo['on' + esdeveniment.type];
    const escoltes = this.escoltes.get(esdeveniment.type) || [];
    const tots = escoltes.filter(un => fase === 'diana' || un.captura === (fase === 'captura'));
    for (const un of [...(typeof propi === 'function' ? [{ escolta: propi }] : []), ...tots]) {
      if (esdeveniment.immediat) break;
      if (un.unCop) this.removeEventListener(esdeveniment.type, un.escolta, un.captura);
      const crida = typeof un.escolta === 'function' ? un.escolta : un.escolta.handleEvent.bind(un.escolta);
      const abans = enMarxa;
      enMarxa = '«' + esdeveniment.type + '» de ' + nomDe(amo);
      const resposta = protegit(() => crida.call(amo, esdeveniment));
      const rebutjada = error => anota('errors', '«' + esdeveniment.type + '»: ' + missatge(error));
      if (resposta && typeof resposta.then === 'function') resposta.then(null, rebutjada);
      enMarxa = abans;
    }
  }
  dispatchEvent(esdeveniment) {
    esdeveniment.target = this === finestra ? globalThis : this;
    const cami = [];
    // Per damunt del document hi ha la finestra.
    const pare = node => node.parentNode || (node.nodeType === 9 ? finestra : null);
    for (let node = pare(this); node; node = pare(node)) cami.push(node);
    for (const node of [...cami].reverse()) if (!esdeveniment.aturat) node.avisa(esdeveniment, 'captura');
    if (!esdeveniment.aturat) this.avisa(esdeveniment, 'diana');
    for (const node of esdeveniment.bubbles ? cami : []) if (!esdeveniment.aturat) node.avisa(esdeveniment, 'bombolla');
    esdeveniment.currentTarget = null;
    return !esdeveniment.defaultPrevented;
  }
}
Object.setPrototypeOf(Diana.prototype, TRAMPA);
const finestra = new Diana();

// --- Text i HTML ------------------------------------------------------------------------------------------------

const BUITS = new Set('area base br col embed hr img input link meta source track wbr'.split(' '));
const CRUS = new Set(['script', 'style', 'textarea', 'title']);
const BLOCS = new Set(('address article aside blockquote details div dl fieldset figure footer form h1 h2 h3 h4 h5 h6'
  + ' header hr main nav ol p pre section table ul').split(' '));
// Elements que HTML tanca sols quan en comença un altre.
const TANCA = {
  p: BLOCS, li: new Set(['li']), dt: new Set(['dt', 'dd']), dd: new Set(['dt', 'dd']),
  option: new Set(['option', 'optgroup']),
  td: new Set(['td', 'th', 'tr']), th: new Set(['td', 'th', 'tr']), tr: new Set(['tr']),
};
const MARCA = /<!--[\s\S]*?-->|<![^>]*>|<\/([a-zA-Z][^\s>/]*)[^>]*>|<([a-zA-Z][^\s>/]*)((?:[^>"']|"[^"]*"|'[^']*')*)>/g;
const ATRIBUT = /([^\s=/]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"']+)))?/g;
const ENTITATS = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: '\u00a0' };

function desxifra(text) {
  return text.replace(/&(#x[0-9a-f]+|#\d+|[a-z][a-z0-9]*);/gi, (tot, nom) => {
    const codi = /^#x/i.test(nom) ? parseInt(nom.slice(2), 16) : parseInt(nom.slice(1), 10);
    if (nom[0] === '#') return String.fromCodePoint(codi);
    if (nom.toLowerCase() in ENTITATS) return ENTITATS[nom.toLowerCase()];
    anota('mancances', 'l’entitat ' + tot + ', que el DOM mínim no coneix');
    return tot;
  });
}
const escapa = text => text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

// Llegeix HTML i el penja de `arrel`. Cada <script> que acaba de llegir el passa a `enScript`, com fa el navegador
// amb la pàgina; l’HTML que un script escriu amb innerHTML no executa cap script.
function analitza(html, arrel, enScript) {
  const document = arrel.nodeType === 9 ? arrel : arrel.ownerDocument;
  const marca = new RegExp(MARCA.source, 'g');
  let actual = arrel, lloc = 0, trobat;
  const text = fins => {
    if (fins > lloc) actual.appendChild(document.createTextNode(desxifra(html.slice(lloc, fins))));
  };
  while ((trobat = marca.exec(html))) {
    text(trobat.index);
    lloc = marca.lastIndex;
    if (trobat[1]) {
      const nom = trobat[1].toLowerCase();
      for (let node = actual; node !== arrel; node = node.parentNode) {
        if (node.localName === nom) { actual = node.parentNode; break; }
      }
    } else if (trobat[2]) {
      const nom = trobat[2].toLowerCase();
      const sobra = () => actual !== arrel && TANCA[actual.localName] && TANCA[actual.localName].has(nom);
      while (sobra()) actual = actual.parentNode;
      if (nom === 'tr' && actual.localName === 'table') actual = actual.appendChild(document.createElement('tbody'));
      const node = document.createElement(nom);
      for (const [, clau, a, b, c] of trobat[3].matchAll(ATRIBUT)) {
        if (!node.hasAttribute(clau)) node.setAttribute(clau, desxifra(a ?? b ?? c ?? ''));
      }
      actual.appendChild(node);
      if (CRUS.has(nom)) {
        const fi = html.slice(lloc).search(new RegExp('</' + nom + '\\s*>', 'i'));
        const cos = fi < 0 ? html.slice(lloc) : html.slice(lloc, lloc + fi);
        if (cos) node.appendChild(document.createTextNode(nom === 'script' || nom === 'style' ? cos : desxifra(cos)));
        lloc = fi < 0 ? html.length : html.indexOf('>', lloc + fi) + 1;
        marca.lastIndex = lloc;
        if (nom === 'script' && enScript) enScript(node);
      } else if (!BUITS.has(nom) && !(/\/\s*$/.test(trobat[3]) && node.closest('svg'))) {
        actual = node;
      }
    }
  }
  text(html.length);
}

function serialitza(node) {
  const cru = ['script', 'style'].includes(node.parentNode && node.parentNode.localName);
  if (node.nodeType === 3) return cru ? node.data : escapa(node.data);
  if (node.nodeType === 8) return '<!--' + node.data + '-->';
  const dins = node.childNodes.map(serialitza).join('');
  if (node.nodeType !== 1) return dins;
  let atributs = '';
  for (const [clau, valor] of node.atributs) {
    atributs += ' ' + clau + '="' + escapa(valor).replace(/"/g, '&quot;') + '"';
  }
  return '<' + node.localName + atributs + '>' + (BUITS.has(node.localName) ? '' : dins + '</' + node.localName + '>');
}

// --- Selectors --------------------------------------------------------------------------------------------------

const SIMPLE = new RegExp([
  /(\*|[a-zA-Z][\w-]*)/, /#([\w-]+)/, /\.([\w-]+)/,
  /\[\s*([\w:-]+)\s*(?:([~|^$*]?=)\s*(?:"([^"]*)"|'([^']*)'|([^\]\s]+))\s*)?\]/, /:([\w-]+)(\()?/,
].map(tros => tros.source).join('|'), 'y');
const OPERADORS = {
  '=': (valor, esperat) => valor === esperat,
  '~=': (valor, esperat) => valor.split(/\s+/).includes(esperat),
  '|=': (valor, esperat) => valor === esperat || valor.startsWith(esperat + '-'),
  '^=': (valor, esperat) => esperat !== '' && valor.startsWith(esperat),
  '$=': (valor, esperat) => esperat !== '' && valor.endsWith(esperat),
  '*=': (valor, esperat) => esperat !== '' && valor.includes(esperat),
};
// Parteix per les comes que no són dins de parèntesis, claudàtors ni cometes.
function parteix(text) {
  const parts = [];
  let tros = '', fondaria = 0, cometa = '';
  for (const lletra of text) {
    if (cometa) cometa = lletra === cometa ? '' : cometa;
    else if (lletra === '"' || lletra === "'") cometa = lletra;
    else if (lletra === '(' || lletra === '[') fondaria++;
    else if (lletra === ')' || lletra === ']') fondaria--;
    else if (lletra === ',' && fondaria === 0) { parts.push(tros); tros = ''; continue; }
    tros += lletra;
  }
  return [...parts, tros];
}
function pseudoclasse(nom, argument, sencer) {
  const SENSE_ARGUMENT = ['checked', 'disabled', 'enabled', 'first-child', 'last-child', 'empty', 'root'];
  const ambArgument = ['not', 'is', 'where', 'has'].includes(nom) && argument !== null;
  const controls = ['button', 'input', 'select', 'textarea'];
  if (!(SENSE_ARGUMENT.includes(nom) ? argument === null : ambArgument)) {
    throw new SyntaxError('el DOM mínim no entén «:' + nom + '» del selector «' + sencer + '»');
  }
  const dins = argument === null ? null : compila(argument);
  const proves = {
    not: node => !dins.some(parts => encaixa(node, parts)),
    is: node => dins.some(parts => encaixa(node, parts)),
    where: node => dins.some(parts => encaixa(node, parts)),
    has: node => descendents(node).some(fill => dins.some(parts => encaixa(fill, parts))),
    checked: node => (node.localName === 'option' ? node.selected : node.checked === true),
    disabled: node => node.hasAttribute('disabled'),
    enabled: node => controls.includes(node.localName) && !node.hasAttribute('disabled'),
    'first-child': node => Boolean(node.parentNode) && node.parentNode.children[0] === node,
    'last-child': node => Boolean(node.parentNode) && node.parentNode.children.at(-1) === node,
    empty: node => node.childNodes.length === 0,
    root: node => Boolean(node.parentNode) && node.parentNode.nodeType === 9,
  };
  return proves[nom];
}
// Un selector llegit: per cada alternativa, una llista de [combinador amb la part anterior, proves de l’element].
function compila(text) {
  return parteix(String(text)).map(alternativa => {
    const tros = alternativa.trim(), parts = [];
    let simples = [], combinador = ' ', lloc = 0;
    while (lloc < tros.length) {
      const salt = /^(?:\s*([>+~])\s*|\s+)/.exec(tros.slice(lloc));
      if (salt && simples.length) {
        parts.push([combinador, simples]);
        [simples, combinador, lloc] = [[], salt[1] || ' ', lloc + salt[0].length];
        continue;
      }
      SIMPLE.lastIndex = lloc;
      const t = SIMPLE.exec(tros);
      if (!t) throw new SyntaxError('el DOM mínim no entén el selector «' + text + '»');
      lloc = SIMPLE.lastIndex;
      if (t[1]) simples.push(node => t[1] === '*' || node.localName === t[1].toLowerCase());
      else if (t[2]) simples.push(node => node.getAttribute('id') === t[2]);
      else if (t[3]) simples.push(node => (node.getAttribute('class') || '').split(/\s+/).includes(t[3]));
      else if (t[4]) {
        const esperat = t[6] ?? t[7] ?? t[8] ?? '';
        simples.push(node => node.hasAttribute(t[4]) && (!t[5] || OPERADORS[t[5]](node.getAttribute(t[4]), esperat)));
      } else {
        let argument = null;
        if (t[10]) {
          let fi = lloc;
          for (let fondaria = 1; fi < tros.length && fondaria; fi++) {
            fondaria += tros[fi] === '(' ? 1 : tros[fi] === ')' ? -1 : 0;
          }
          argument = tros.slice(lloc, fi - 1);
          lloc = fi;
        }
        simples.push(pseudoclasse(t[9].toLowerCase(), argument, text));
      }
    }
    if (!simples.length) throw new SyntaxError('el DOM mínim no entén el selector «' + text + '»');
    return [...parts, [combinador, simples]];
  });
}
function encaixa(node, parts, fi = parts.length - 1) {
  const [combinador, simples] = parts[fi];
  if (!node || node.nodeType !== 1 || !simples.every(prova => prova(node))) return false;
  if (fi === 0) return true;
  if (combinador === '>') return encaixa(node.parentNode, parts, fi - 1);
  if (combinador === '+') return encaixa(node.previousElementSibling, parts, fi - 1);
  const germans = node.parentNode ? node.parentNode.children : [];
  const candidats = combinador === ' ' ? avantpassats(node) : germans.slice(0, germans.indexOf(node));
  return candidats.some(altre => encaixa(altre, parts, fi - 1));
}
function avantpassats(node) {
  const trobats = [];
  for (let pare = node.parentNode; pare; pare = pare.parentNode) trobats.push(pare);
  return trobats;
}
function descendents(node, trobats = []) {
  for (const fill of node.childNodes) {
    if (fill.nodeType === 1) {
      trobats.push(fill);
      descendents(fill, trobats);
    }
  }
  return trobats;
}

// --- Nodes ------------------------------------------------------------------------------------------------------

class Llista extends Array {
  item(lloc) { return this[lloc] ?? null; }
}
class Node_ extends Diana {
  nodeType = 0;
  localName = null;
  childNodes = [];
  ownerDocument = null;
  get nodeName() {
    return this.nodeType === 1 ? this.localName.toUpperCase() : this.nodeType === 3 ? '#text' : '#document';
  }
  get parentElement() { return this.parentNode && this.parentNode.nodeType === 1 ? this.parentNode : null; }
  get firstChild() { return this.childNodes[0] || null; }
  get lastChild() { return this.childNodes.at(-1) || null; }
  // El node que hi ha `salt` llocs més enllà dins del mateix pare, o null.
  germa(salt) {
    const germans = this.parentNode ? this.parentNode.childNodes : [];
    return germans[germans.indexOf(this) + salt] || null;
  }
  get nextSibling() { return this.germa(1); }
  get previousSibling() { return this.germa(-1); }
  get children() { return Llista.from(this.childNodes.filter(node => node.nodeType === 1)); }
  get childElementCount() { return this.children.length; }
  get firstElementChild() { return this.children[0] || null; }
  get lastElementChild() { return this.children.at(-1) || null; }
  get isConnected() { return avantpassats(this).some(node => node.nodeType === 9) || this.nodeType === 9; }
  get textContent() {
    return this.childNodes.filter(node => node.nodeType !== 8).map(node => node.textContent).join('');
  }
  set textContent(text) {
    this.replaceChildren(...(text === null || text === undefined || text === '' ? [] : [String(text)]));
  }
  contains(altre) { return altre === this || (Boolean(altre) && avantpassats(altre).includes(this)); }
  hasChildNodes() { return this.childNodes.length > 0; }
  // El que s’afegeix: un node tal com és, i qualsevol altra cosa com a text.
  node(cosa) { return cosa instanceof Node_ ? cosa : (this.ownerDocument || this).createTextNode(String(cosa)); }
  insertBefore(node, referencia) {
    if (node.nodeType === 11) {
      for (const fill of [...node.childNodes]) this.insertBefore(fill, referencia);
      return node;
    }
    if (node.contains(this)) throw new Error('HierarchyRequestError: un node no pot contenir-se a ell mateix');
    const seguent = referencia === node ? node.nextSibling : referencia || null;
    if (node.parentNode) node.parentNode.removeChild(node);
    const lloc = seguent ? this.childNodes.indexOf(seguent) : this.childNodes.length;
    if (lloc < 0) throw new Error('NotFoundError: el node de referència no és fill d’aquest');
    this.childNodes.splice(lloc, 0, node);
    node.parentNode = this;
    return node;
  }
  appendChild(node) { return this.insertBefore(node, null); }
  removeChild(node) {
    const lloc = this.childNodes.indexOf(node);
    if (lloc < 0) throw new Error('NotFoundError: el node no és fill d’aquest');
    this.childNodes.splice(lloc, 1);
    node.parentNode = null;
    return node;
  }
  replaceChild(nou, vell) { this.insertBefore(nou, vell); return this.removeChild(vell); }
  append(...coses) { for (const cosa of coses) this.appendChild(this.node(cosa)); }
  prepend(...coses) {
    const primer = this.firstChild;
    for (const cosa of coses) this.insertBefore(this.node(cosa), primer);
  }
  replaceChildren(...coses) { for (const fill of [...this.childNodes]) this.removeChild(fill); this.append(...coses); }
  remove() { if (this.parentNode) this.parentNode.removeChild(this); }
  before(...coses) { for (const cosa of coses) this.parentNode.insertBefore(this.node(cosa), this); }
  after(...coses) {
    const seguent = this.nextSibling;
    for (const cosa of coses) this.parentNode.insertBefore(this.node(cosa), seguent);
  }
  replaceWith(...coses) { this.before(...coses); this.remove(); }
  querySelectorAll(selector) {
    const alternatives = compila(selector);
    return Llista.from(descendents(this).filter(node => alternatives.some(parts => encaixa(node, parts))));
  }
  querySelector(selector) { return this.querySelectorAll(selector)[0] || null; }
  getElementsByTagName(nom) { return this.querySelectorAll(nom); }
  getElementsByClassName(nom) { return Llista.from(descendents(this).filter(node => node.classList.contains(nom))); }
}
class Text extends Node_ {
  nodeType = 3;
  data = '';
  constructor(document, data, tipus = 3) {
    super();
    this.ownerDocument = document;
    this.data = data;
    this.nodeType = tipus;
  }
  get textContent() { return this.data; }
  set textContent(text) { this.data = String(text); }
  get nodeValue() { return this.data; }
  set nodeValue(text) { this.data = String(text); }
  cloneNode() { return new Text(this.ownerDocument, this.data, this.nodeType); }
}
class Fragment extends Node_ {
  nodeType = 11;
  constructor(document) { super(); this.ownerDocument = document; }
}

// Propietats que són un atribut amb un altre nom o el mateix: text i sí/no.
const CADENES = {
  id: 'id', className: 'class', title: 'title', name: 'name', href: 'href', src: 'src', alt: 'alt',
  htmlFor: 'for', lang: 'lang', placeholder: 'placeholder', download: 'download', target: 'target', rel: 'rel',
  role: 'role', accept: 'accept', max: 'max',
  min: 'min', step: 'step', pattern: 'pattern', action: 'action', method: 'method', ariaLabel: 'aria-label',
  ariaHidden: 'aria-hidden', ariaLive: 'aria-live', ariaExpanded: 'aria-expanded', ariaCurrent: 'aria-current',
  ariaPressed: 'aria-pressed', ariaSelected: 'aria-selected', ariaDisabled: 'aria-disabled', ariaBusy: 'aria-busy',
  width: 'width', height: 'height', colSpan: 'colspan', rowSpan: 'rowspan', scope: 'scope', defaultValue: 'value',
  autocomplete: 'autocomplete', inputMode: 'inputmode', label: 'label',
};
const BOOLEANS = {
  hidden: 'hidden', disabled: 'disabled', required: 'required', readOnly: 'readonly', multiple: 'multiple',
  open: 'open', autofocus: 'autofocus', noValidate: 'novalidate', defaultChecked: 'checked',
  defaultSelected: 'selected', inert: 'inert',
};
// Tipus d’<input> on escriure «value» canvia l’atribut (i, als botons, el text que es veu).
const VALOR_A_L_ATRIBUT = new Set(['hidden', 'submit', 'image', 'reset', 'button', 'checkbox', 'radio']);
const aGuions = nom => 'data-' + nom.replace(/[A-Z]/g, lletra => '-' + lletra.toLowerCase());

class Element extends Node_ {
  nodeType = 1;
  atributs = new Map();
  valorPropi = undefined;
  marcat = undefined;
  triat = undefined;
  fitxersTriats = [];
  dades = null;
  constructor(document, nom) { super(); this.ownerDocument = document; this.localName = nom; }
  get tagName() { return this.localName.toUpperCase(); }
  getAttribute(nom) { return this.atributs.get(String(nom).toLowerCase()) ?? null; }
  setAttribute(nom, valor) { this.atributs.set(String(nom).toLowerCase(), String(valor)); }
  removeAttribute(nom) { this.atributs.delete(String(nom).toLowerCase()); }
  hasAttribute(nom) { return this.atributs.has(String(nom).toLowerCase()); }
  toggleAttribute(nom, posa = !this.hasAttribute(nom)) {
    if (posa) this.setAttribute(nom, ''); else this.removeAttribute(nom);
    return posa;
  }
  getAttributeNames() { return [...this.atributs.keys()]; }
  get innerHTML() { return this.childNodes.map(serialitza).join(''); }
  set innerHTML(html) { this.replaceChildren(); analitza(String(html), this); }
  get outerHTML() { return serialitza(this); }
  get innerText() { return this.textContent; }
  set innerText(text) { this.textContent = text; }
  insertAdjacentHTML(on, html) {
    const tros = new Fragment(this.ownerDocument);
    analitza(String(html), tros);
    this.insertAdjacentElement(on, tros);
  }
  insertAdjacentElement(on, node) {
    const llocs = {
      beforebegin: () => this.before(node), afterbegin: () => this.prepend(node),
      beforeend: () => this.append(node), afterend: () => this.after(node),
    };
    llocs[String(on).toLowerCase()]();
    return node;
  }
  matches(selector) { return compila(selector).some(parts => encaixa(this, parts)); }
  closest(selector) {
    return [this, ...avantpassats(this)].find(node => node.nodeType === 1 && node.matches(selector)) || null;
  }
  // L’element que hi ha `salt` llocs més enllà dins del mateix pare, o null.
  elementGerma(salt) {
    const germans = this.parentNode ? this.parentNode.children : [];
    return germans[germans.indexOf(this) + salt] || null;
  }
  get nextElementSibling() { return this.elementGerma(1); }
  get previousElementSibling() { return this.elementGerma(-1); }
  cloneNode(profund) {
    const copia = new Element(this.ownerDocument, this.localName);
    for (const [clau, valor] of this.atributs) copia.atributs.set(clau, valor);
    [copia.valorPropi, copia.marcat, copia.triat] = [this.valorPropi, this.marcat, this.triat];
    if (profund) for (const fill of this.childNodes) copia.appendChild(fill.cloneNode(true));
    return copia;
  }
  get classList() {
    const node = this, llegeix = () => (node.getAttribute('class') || '').split(/\s+/).filter(Boolean);
    const desa = classes => node.setAttribute('class', classes.join(' '));
    return {
      contains: nom => llegeix().includes(nom),
      add: (...noms) => desa([...new Set([...llegeix(), ...noms])]),
      remove: (...noms) => desa(llegeix().filter(nom => !noms.includes(nom))),
      toggle(nom, posa = !this.contains(nom)) { if (posa) this.add(nom); else this.remove(nom); return posa; },
      get length() { return llegeix().length; },
      get value() { return node.getAttribute('class') || ''; },
      [Symbol.iterator]: () => llegeix()[Symbol.iterator](),
    };
  }
  get dataset() {
    const node = this;
    this.dades = this.dades || new Proxy({}, {
      get: (_, nom) => (typeof nom === 'string' ? node.getAttribute(aGuions(nom)) ?? undefined : undefined),
      set: (_, nom, valor) => { node.setAttribute(aGuions(nom), valor); return true; },
      has: (_, nom) => typeof nom === 'string' && node.hasAttribute(aGuions(nom)),
      deleteProperty: (_, nom) => { node.removeAttribute(aGuions(nom)); return true; },
      ownKeys: () => node.getAttributeNames().filter(nom => nom.startsWith('data-'))
        .map(nom => nom.slice(5).replace(/-([a-z])/g, (_, lletra) => lletra.toUpperCase())),
      getOwnPropertyDescriptor: (_, nom) => (
        node.hasAttribute(aGuions(nom)) ? { value: node.getAttribute(aGuions(nom)), ...OBERTA } : undefined),
    });
    return this.dades;
  }
  // L’estil escrit a l’element: l’atribut `style`, propietat per propietat.
  get style() {
    const node = this;
    const parella = tros => [tros.slice(0, tros.indexOf(':')).trim(), tros.slice(tros.indexOf(':') + 1).trim()];
    const declarat = () => (node.getAttribute('style') || '').split(';').filter(tros => tros.includes(':'));
    const llegeix = () => new Map(declarat().map(parella));
    const desa = estil => {
      if (!estil.size) return node.removeAttribute('style');
      node.setAttribute('style', [...estil].map(([clau, valor]) => clau + ':' + valor).join(';'));
    };
    const posa = (clau, valor) => {
      const estil = llegeix();
      if (valor === '' || valor === null) estil.delete(clau); else estil.set(clau, String(valor));
      desa(estil);
    };
    const css = nom => nom.replace(/[A-Z]/g, lletra => '-' + lletra.toLowerCase());
    const metodes = {
      setProperty: posa, removeProperty: clau => posa(clau, ''), getPropertyValue: clau => llegeix().get(clau) || '',
    };
    return new Proxy(metodes, {
      get(_, nom) {
        if (nom in metodes) return metodes[nom];
        if (nom === 'cssText') return node.getAttribute('style') || '';
        return typeof nom === 'string' ? llegeix().get(css(nom)) || '' : undefined;
      },
      set(_, nom, valor) {
        if (nom === 'cssText') node.setAttribute('style', valor); else posa(css(nom), valor);
        return true;
      },
    });
  }
  // --- Controls de formulari ---
  get type() {
    const escrit = (this.getAttribute('type') || '').toLowerCase();
    const propi = { input: 'text', button: 'submit', select: 'select-one', textarea: 'textarea' }[this.localName];
    return this.localName === 'select' || this.localName === 'textarea' ? propi : escrit || propi;
  }
  set type(valor) { this.setAttribute('type', valor); }
  get options() { return this.querySelectorAll('option'); }
  get selectedIndex() {
    const opcions = this.options;
    const triada = this.triat === undefined ? -1 : opcions.findIndex(opcio => opcio.value === this.triat);
    const marcada = opcions.findIndex(opcio => opcio.hasAttribute('selected'));
    return triada >= 0 ? triada : marcada >= 0 ? marcada : opcions.length ? 0 : -1;
  }
  set selectedIndex(lloc) { this.triat = this.options[lloc] ? this.options[lloc].value : undefined; }
  get selected() {
    const tria = this.closest('select');
    return tria ? tria.options[tria.selectedIndex] === this : this.hasAttribute('selected');
  }
  set selected(si) { const tria = this.closest('select'); if (tria && si) tria.triat = this.value; }
  get value() {
    if (this.localName === 'select') return this.selectedIndex < 0 ? '' : this.options[this.selectedIndex].value;
    if (this.localName === 'option') return this.getAttribute('value') ?? this.textContent.trim();
    if (this.localName === 'textarea') return this.valorPropi ?? this.textContent;
    if (this.localName !== 'input') return this.getAttribute('value') ?? '';
    // D’un fitxer triat, el navegador en diu el nom darrere d’una ruta fictícia, la mateixa a tot arreu.
    if (this.type === 'file') return this.fitxersTriats.length ? 'C:\\fakepath\\' + this.fitxersTriats[0].name : '';
    const perDefecte = ['checkbox', 'radio'].includes(this.type) ? 'on' : '';
    if (VALOR_A_L_ATRIBUT.has(this.type)) return this.getAttribute('value') ?? perDefecte;
    return this.valorPropi ?? this.getAttribute('value') ?? '';
  }
  set value(valor) {
    const text = valor === null || valor === undefined ? '' : String(valor);
    // El valor d’un camp de text és seu; el d’una casella o d’un botó és el de l’atribut.
    const propi = this.localName === 'input' && !VALOR_A_L_ATRIBUT.has(this.type);
    if (this.localName === 'select') this.triat = text;
    else if (this.localName === 'input' && this.type === 'file') this.fitxersTriats = [];
    else if (this.localName === 'textarea' || propi) this.valorPropi = text;
    else this.setAttribute('value', text);
  }
  get checked() { return this.marcat ?? this.hasAttribute('checked'); }
  set checked(si) {
    this.marcat = Boolean(si);
    if (!si || this.type !== 'radio' || !this.getAttribute('name')) return;
    const grup = (this.closest('form') || this.ownerDocument).querySelectorAll('input');
    const mateix = altre => altre.type === 'radio' && altre.getAttribute('name') === this.getAttribute('name');
    for (const altre of grup) if (altre !== this && mateix(altre)) altre.marcat = false;
  }
  get files() { return Llista.from(this.fitxersTriats); }
  set files(fitxers) { this.fitxersTriats = [...fitxers]; }
  get form() { return this.closest('form'); }
  get elements() { return this.querySelectorAll('input, select, textarea, button'); }
  reset() {
    if (!this.dispatchEvent(new Esdeveniment('reset', { bubbles: true, cancelable: true }))) return;
    for (const control of this.elements) {
      [control.valorPropi, control.marcat, control.triat] = [undefined, undefined, undefined];
      control.fitxersTriats = [];
    }
  }
  get tabIndex() {
    if (this.hasAttribute('tabindex')) return Number(this.getAttribute('tabindex'));
    return ['a', 'button', 'input', 'select', 'textarea', 'summary'].includes(this.localName) ? 0 : -1;
  }
  set tabIndex(valor) { this.setAttribute('tabindex', valor); }
  focus() { this.ownerDocument.activeElement = this; }
  blur() { if (this.ownerDocument.activeElement === this) this.ownerDocument.activeElement = null; }
  select() {}
  scrollIntoView() {}
  getBoundingClientRect() { return { x: 0, y: 0, top: 0, left: 0, right: 0, bottom: 0, width: 0, height: 0 }; }
  // Sense disposició, una caixa buida per a cada element que es veuria; cap per al que no es veu sense calcular
  // estils: fora del document, amb `hidden` (ell o un element que el conté) o dins d’un <details> tancat, fora del
  // seu <summary>. El que amaga un full d’estil (una classe) aquí té caixa.
  getClientRects() {
    if (!this.isConnected) return [];
    for (let un = this; un && un.nodeType === 1; un = un.parentNode) {
      if (un.hasAttribute('hidden')) return [];
      const details = un.parentNode;
      if (details && details.localName === 'details' && !details.hasAttribute('open') && un.localName !== 'summary') return [];
    }
    return [this.getBoundingClientRect()];
  }
  // El que fa el navegador quan es prem l’element, a més d’avisar els escoltes.
  click() {
    if (this.hasAttribute('disabled')) return;
    const casella = this.localName === 'input' && ['checkbox', 'radio'].includes(this.type), abans = this.checked;
    if (casella) this.checked = this.type === 'radio' ? true : !abans;
    if (!this.dispatchEvent(new Esdeveniment('click', { bubbles: true, cancelable: true }))) {
      if (casella) this.checked = abans;
      return;
    }
    if (casella && this.checked !== abans) {
      for (const tipus of ['input', 'change']) this.dispatchEvent(new Esdeveniment(tipus, { bubbles: true }));
    }
    const pare = this.parentNode;
    if (this.localName === 'summary' && pare.localName === 'details') pare.open = !pare.open;
    const baixa = this.hasAttribute('download');
    const desti = () => (baixa ? 'descàrrega de ' + this.download : 'navegació a ' + this.href);
    if (this.localName === 'a' && this.hasAttribute('href')) anota('avisos', desti());
    const formulari = this.closest('form');
    const boto = formulari && (this.localName === 'button' || this.localName === 'input');
    if (boto && this.type === 'submit') {
      const enviament = new Esdeveniment('submit', { bubbles: true, cancelable: true, submitter: this });
      if (formulari.dispatchEvent(enviament)) anota('avisos', 'enviament del formulari');
    }
    if (boto && this.type === 'reset') formulari.reset();
  }
}
for (const [propietat, atribut] of Object.entries(CADENES)) {
  Object.defineProperty(Element.prototype, propietat, {
    get() { return this.getAttribute(atribut) ?? ''; },
    set(valor) { this.setAttribute(atribut, valor); },
    configurable: true,
  });
}
for (const [propietat, atribut] of Object.entries(BOOLEANS)) {
  Object.defineProperty(Element.prototype, propietat, {
    get() { return this.hasAttribute(atribut); },
    set(si) { this.toggleAttribute(atribut, Boolean(si)); },
    configurable: true,
  });
}

class Document extends Node_ {
  nodeType = 9;
  readyState = 'loading';
  activeElement = null;
  currentScript = null;
  cookie = '';
  referrer = '';
  hidden = false;
  visibilityState = 'visible';
  createElement(nom) { return new Element(this, String(nom).toLowerCase()); }
  createElementNS(_, nom) { return this.createElement(nom); }
  createTextNode(text) { return new Text(this, String(text)); }
  createComment(text) { return new Text(this, String(text), 8); }
  createDocumentFragment() { return new Fragment(this); }
  getElementById(id) { return descendents(this).find(node => node.getAttribute('id') === String(id)) || null; }
  getElementsByName(nom) {
    return Llista.from(descendents(this).filter(node => node.getAttribute('name') === String(nom)));
  }
  get documentElement() { return this.children[0] || null; }
  get head() { return this.querySelector('head'); }
  get body() { return this.querySelector('body'); }
  get title() { const titol = this.querySelector('head > title'); return titol ? titol.textContent.trim() : ''; }
  set title(text) {
    const titol = this.querySelector('head > title') || this.head.appendChild(this.createElement('title'));
    titol.textContent = text;
  }
  get defaultView() { return globalThis; }
  get location() { return globalThis.location; }
  get URL() { return globalThis.location.href; }
  get baseURI() { return globalThis.location.href; }
  hasFocus() { return true; }
}

// --- La finestra: el que els scripts troben a `window` -------------------------------------------------------------

const adreca = new URL('http://localhost/' + entrada.pagina);
// La ruta, dins del lloc, d’una adreça que la pàgina demana; null si és d’un altre lloc.
function rutaDe(demanada) {
  const url = new URL(String(demanada), adreca);
  return url.origin === adreca.origin ? decodeURIComponent(url.pathname.slice(1)) : null;
}
function llegeix(ruta) {
  if (ruta === null) return null;
  if (entrada.fitxers && ruta in entrada.fitxers) return entrada.fitxers[ruta];
  if (entrada.publicats && !entrada.publicats.includes(ruta)) return null;
  try {
    return fs.readFileSync(path.join(entrada.arrel, ruta), 'utf8');
  } catch (error) {
    return null;
  }
}
class Magatzem {
  dades = new Map();
  getItem(clau) { return this.dades.has(String(clau)) ? this.dades.get(String(clau)) : null; }
  setItem(clau, valor) { this.dades.set(String(clau), String(valor)); }
  removeItem(clau) { this.dades.delete(String(clau)); }
  clear() { this.dades.clear(); }
  key(lloc) { return [...this.dades.keys()][lloc] ?? null; }
  get length() { return this.dades.size; }
}
class LectorDeFitxers extends Diana {
  result = null;
  error = null;
  readyState = 0;
  // La lectura s’acaba: bé («load») o malament («error»).
  acaba(tipus) {
    this.readyState = 2;
    for (const un of [tipus, 'loadend']) this.dispatchEvent(new Esdeveniment(un));
  }
  llegeix(com) {
    this.readyState = 1;
    Promise.resolve().then(com).then(
      resultat => { this.result = resultat; this.acaba('load'); },
      error => { this.error = error; this.acaba('error'); },
    );
  }
  readAsText(fitxer) { this.llegeix(() => fitxer.text()); }
  readAsArrayBuffer(fitxer) { this.llegeix(() => fitxer.arrayBuffer()); }
  abort() {}
}
// El motor no s’executa aquí: el fil existeix i no respon. Amb l’acció {motor: 'falla'}, falla com un fil que no
// s’ha pogut carregar: amb l’esdeveniment «error».
const fils = [];
class Fil extends Diana {
  viu = true;
  constructor(url) {
    super();
    fils.push(this);
    anota('avisos', 'el motor no s’executa: el fil ' + url + ' no respon');
  }
  postMessage() {}
  terminate() { this.viu = false; }
  falla() {
    this.viu = false;
    this.dispatchEvent(new Esdeveniment('error', { message: 'el DOM mínim no executa el motor' }));
  }
}
// El temps de la pàgina: els temporitzadors no esperen, s’executen quan el rellotge hi arriba (`avanca`).
const rellotge = { ara: 0, seguent: 1, cua: [] };
function programa(crida, espera, cada, args) {
  rellotge.cua.push({ id: rellotge.seguent, quan: rellotge.ara + Math.max(0, Number(espera) || 0), crida, cada, args });
  return rellotge.seguent++;
}
const treu = id => { rellotge.cua = rellotge.cua.filter(un => un.id !== id); };
const pausa = () => new Promise(resol => setImmediate(resol));
async function avanca(temps) {
  const fins = rellotge.ara + temps;
  for (let volta = 0; volta < 5000; volta++) {
    for (let cop = 0; cop < 5; cop++) await pausa();
    const vencuts = rellotge.cua.filter(un => un.quan <= fins);
    const vencut = vencuts.sort((un, altre) => un.quan - altre.quan || un.id - altre.id)[0];
    if (!vencut) break;
    treu(vencut.id);
    rellotge.ara = vencut.quan;
    if (vencut.cada) rellotge.cua.push({ ...vencut, quan: vencut.quan + Math.max(1, vencut.cada) });
    enMarxa = 'un temporitzador';
    protegit(() => vencut.crida(...vencut.args));
  }
  rellotge.ara = fins;
}

function preparaFinestra(document) {
  const resposta = (cos, estat) => ({
    ok: estat === 200, status: estat, statusText: '', headers: { get: () => null },
    text: async () => cos ?? '', json: async () => JSON.parse(cos ?? ''),
  });
  const coses = {
    window: globalThis, self: globalThis, top: globalThis, parent: globalThis, document,
    Event: Esdeveniment, CustomEvent: Esdeveniment, MouseEvent: Esdeveniment, KeyboardEvent: Esdeveniment,
    InputEvent: Esdeveniment,
    Node: Node_, Element, HTMLElement: Element, FileReader: LectorDeFitxers, Worker: Fil,
    localStorage: new Magatzem(), sessionStorage: new Magatzem(),
    navigator: { userAgent: 'dom-minim', language: 'ca', languages: ['ca'], onLine: true },
    location: {
      get href() { return adreca.href; },
      set href(on) { anota('avisos', 'navegació a ' + on); },
      protocol: adreca.protocol, host: adreca.host, hostname: adreca.hostname, port: '', origin: adreca.origin,
      pathname: adreca.pathname, search: '', hash: '',
      assign(on) { anota('avisos', 'navegació a ' + on); }, replace(on) { anota('avisos', 'navegació a ' + on); },
      reload() { anota('avisos', 'es torna a carregar la pàgina'); }, toString: () => adreca.href,
    },
    history: { state: null, pushState() {}, replaceState() {}, back() {}, forward() {} },
    innerWidth: 1280, innerHeight: 800, scrollX: 0, scrollY: 0, devicePixelRatio: 1, scrollTo() {},
    alert: text => anota('avisos', 'alert: ' + text),
    confirm: text => { anota('avisos', 'confirm: ' + text); return entrada.confirma !== false; },
    prompt: text => { anota('avisos', 'prompt: ' + text); return null; },
    print: () => anota('avisos', 'impressió de la pàgina'),
    open: on => { anota('avisos', 'finestra nova a ' + on); return null; },
    setTimeout: (crida, espera, ...args) => programa(crida, espera, 0, args),
    setInterval: (crida, espera, ...args) => programa(crida, espera, Math.max(1, Number(espera) || 0), args),
    requestAnimationFrame: crida => programa(crida, 16, 0, [0]),
    clearTimeout: treu, clearInterval: treu, cancelAnimationFrame: treu,
    console: {
      log() {}, info() {}, debug() {},
      warn: (...text) => anota('avisos', 'console.warn: ' + text.join(' ')),
      error: (...text) => anota('avisos', 'console.error: ' + text.join(' ')),
    },
    // Les peticions: només es llegeix el que el lloc publica; res no surt de la màquina ni s’hi escriu.
    fetch: async (demanada, opcions = {}) => {
      const metode = String(opcions.method || 'GET').toUpperCase();
      const cos = metode === 'GET' ? llegeix(rutaDe(demanada)) : null;
      anota('avisos', 'petició ' + metode + ' ' + demanada + (cos === null ? ', sense resposta' : ''));
      return resposta(cos, cos === null ? 404 : 200);
    },
    addEventListener: finestra.addEventListener.bind(finestra),
    removeEventListener: finestra.removeEventListener.bind(finestra),
    dispatchEvent: finestra.dispatchEvent.bind(finestra),
  };
  for (const [nom, valor] of Object.entries(coses)) global_(nom, valor);
}

// --- La pàgina: llegir-la, executar-ne els scripts i fer el que fa la persona -------------------------------------

let senseNom = 0;
function executa(script) {
  const tipus = (script.getAttribute('type') || '').toLowerCase(), font = script.getAttribute('src');
  if (!['', 'text/javascript', 'application/javascript'].includes(tipus)) {
    const modul = 'un script de tipus «module» (' + (font || 'escrit a la pàgina') + ')';
    if (tipus === 'module') anota('mancances', modul + ', que el DOM mínim no executa');
    return;
  }
  const nom = font === null ? entrada.pagina + ' <script> ' + ++senseNom : rutaDe(font);
  const codi = font === null ? script.textContent : llegeix(nom);
  if (codi === null) return anota('errors', 'no s’ha pogut carregar el script ' + font);
  enMarxa = 'el script ' + nom;
  script.ownerDocument.currentScript = script;
  protegit(() => vm.runInThisContext(codi, { filename: String(nom) }));
  script.ownerDocument.currentScript = null;
  return undefined;
}
// Per què una persona no pot fer servir un element: la pàgina l’ha desactivat (`disabled`) o l’ha amagat
// (`hidden`, en ell o en un element que el conté). El que amaga un full d’estil no es veu des d’aquí.
function inabastable(node) {
  if (node.hasAttribute('disabled')) return 'desactivat';
  for (let un = node; un && un.nodeType === 1; un = un.parentNode) if (un.hasAttribute('hidden')) return 'amagat';
  return '';
}

function fes(accio, document) {
  const selector = accio.clic || accio.fitxer || accio.escriu;
  if (accio.espera) return;
  if (accio.motor === 'falla') {
    const vius = fils.filter(fil => fil.viu);
    if (!vius.length) throw new Error('la pàgina no té el motor engegat: no pot fallar');
    return vius.forEach(fil => fil.falla());
  }
  if (!selector) throw new Error('acció desconeguda');
  const ambText = accio.text === undefined ? '' : ' amb el text «' + accio.text + '»';
  const node = document.querySelectorAll(selector).find(un => !ambText || un.textContent.trim() === accio.text);
  if (!node) throw new Error('no hi ha cap element «' + selector + '»' + ambText);
  // El fitxer es tria amb el diàleg del navegador, que s’obre també des d’una etiqueta: el camp pot ser amagat.
  const motiu = accio.fitxer ? '' : inabastable(node);
  if (motiu) throw new Error('una persona no pot fer servir «' + selector + '»: és ' + motiu);
  if (accio.clic) return node.click();
  if (accio.fitxer) {
    const contingut = llegeix(accio.ruta) ?? fs.readFileSync(path.join(entrada.arrel, accio.ruta), 'utf8');
    node.files = [new File([contingut], path.basename(accio.ruta), { type: 'application/json' })];
  } else if (['checkbox', 'radio'].includes(node.type)) {
    node.checked = true;
  } else {
    node.value = accio.valor;
  }
  for (const tipus of ['input', 'change']) node.dispatchEvent(new Esdeveniment(tipus, { bubbles: true }));
}

const rebutjada = error => anota('errors', 'una promesa rebutjada que ningú no recull: ' + missatge(error));
process.on('unhandledRejection', rebutjada);
process.on('uncaughtException', error => anota('errors', enMarxa + ': ' + missatge(error)));
(async () => {
  const document = new Document();
  preparaFinestra(document);
  analitza(entrada.html, document, executa);
  enMarxa = 'el final de la càrrega de la pàgina';
  document.readyState = 'interactive';
  document.dispatchEvent(new Esdeveniment('DOMContentLoaded', { bubbles: true }));
  document.readyState = 'complete';
  for (const tipus of ['load', 'pageshow']) finestra.dispatchEvent(new Esdeveniment(tipus));
  // Dos segons després de cada pas: el que la pàgina deixa per a «d’aquí a una estona» ja ha passat.
  await avanca(2000);
  for (const accio of entrada.accions || []) {
    enMarxa = 'l’acció ' + JSON.stringify(accio);
    protegit(() => fes(accio, document));
    await avanca(accio.espera || 2000);
  }
  informe.html = '<!doctype html>\n' + serialitza(document);
  process.stdout.write(JSON.stringify(informe), () => process.exit(0));
})();
