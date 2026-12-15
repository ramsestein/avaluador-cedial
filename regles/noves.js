/* Regles noves (P-005, T-027): les que proposa una persona revisora, amb el seu marc lògic.

   Una regla nova té un mòdul, un títol, el text lliure, les variables d’entrada (la pregunta que les omple, de quin
   tipus són, qui la respon i què s’hi ha de revisar), el marc lògic (grups de condicions sobre les variables, com a
   molt tres nivells) i el que passa quan es compleix, quan no i quan falta una dada. És una proposta per a la taula
   de decisió: queda a la correcció i el motor no l’aplica (ADR-004). Aquest fitxer afegeix a correccio.js les
   operacions per proposar-la, editar-la i retirar-la, i la llegeix en paraules. Funciona al navegador
   (window.CEDIAL_NOVES) i amb Node (module.exports). */
'use strict';
(function (arrel) {
  const C = typeof module === 'object' && module.exports ? require('./correccio.js') : arrel.CEDIAL_CORRECCIO;
  const ID = /^NOVA-(\d{3})$/;
  const MODUL = /^M(0\d|1[0-8])$/;
  const NOM = /^[a-z][a-z0-9-]{0,39}$/;
  const ORIGEN = /^[A-Za-z0-9-]{1,40}$/;
  const MAXIM_NIVELLS = 3;
  const MAXIM_VARIABLES = 30;
  const MAXIM_CONDICIONS = 60;
  const TIPUS = { 'si-no': 'sí o no', opcions: 'una de diverses opcions', nombre: 'un nombre', text: 'un text' };
  const OPERADORS = {
    'si-no': ['es', 'desconegut'],
    opcions: ['es', 'no-es', 'desconegut'],
    nombre: ['es', 'mes-gran', 'mes-petit', 'desconegut'],
    text: ['es', 'conte', 'desconegut'],
  };
  const PARAULES = {
    es: 'és', 'no-es': 'no és', 'mes-gran': 'és més gran que', 'mes-petit': 'és més petit que', conte: 'conté',
    desconegut: 'no se sap',
  };
  const QUI = { sollicitant: 'la persona sol·licitant', revisor: 'la persona revisora' };
  const MODES = { totes: 'totes', alguna: 'alguna' };

  const falla = text => { throw new C.ErrorCorreccio(text); };
  const esObjecte = valor => valor !== null && typeof valor === 'object' && !Array.isArray(valor);

  function text(valor, que, maxim) {
    if (typeof valor !== 'string' || !valor.trim()) falla('Falta ' + que + '.');
    if (valor.trim().length > maxim) falla(que[0].toUpperCase() + que.slice(1) + ' és massa llarg.');
    return valor.trim();
  }
  const opcional = (valor, que, maxim) => (valor == null || (typeof valor === 'string' && !valor.trim()) ? '' : text(valor, que, maxim));

  // --- Validar --------------------------------------------------------------------------------------------------

  function variable(una, noms) {
    if (!esObjecte(una)) falla('Una variable no té el format esperat.');
    const nom = typeof una.nom === 'string' ? una.nom.trim() : '';
    if (!NOM.test(nom)) {
      falla('El nom de la variable «' + nom + '» només pot tenir lletres minúscules sense accents, xifres i guionets, i '
        + 'ha de començar per una lletra.');
    }
    if (noms.has(nom)) falla('Hi ha dues variables que es diuen «' + nom + '».');
    noms.add(nom);
    if (!Object.prototype.hasOwnProperty.call(TIPUS, una.tipus)) falla('Tria de quin tipus és la variable «' + nom + '».');
    let opcions = [];
    if (una.tipus === 'opcions') {
      opcions = (Array.isArray(una.opcions) ? una.opcions : []).map(opcio => (typeof opcio === 'string' ? opcio.trim() : ''));
      if (opcions.some(opcio => !opcio || opcio.length > 200) || new Set(opcions).size !== opcions.length || opcions.length < 2) {
        falla('La variable «' + nom + '» és d’opcions i necessita almenys dues opcions diferents, cadascuna amb text.');
      }
    }
    if (!Object.prototype.hasOwnProperty.call(QUI, una.qui)) falla('Tria qui respon la pregunta de la variable «' + nom + '».');
    if (una.origen != null && !(typeof una.origen === 'string' && ORIGEN.test(una.origen))) falla('La pregunta d’origen de «' + nom + '» no és vàlida.');
    return {
      nom,
      pregunta: text(una.pregunta, 'la pregunta de la variable «' + nom + '»', 1000),
      tipus: una.tipus,
      opcions,
      qui: una.qui,
      revisio: opcional(una.revisio, 'el que s’ha de revisar de «' + nom + '»', 2000),
      origen: una.origen == null ? null : una.origen,
    };
  }

  function valor(condicio, variable) {
    const que = '«' + variable.nom + '»';
    if (condicio.operador === 'desconegut') return null;
    if (variable.tipus === 'si-no') {
      if (typeof condicio.valor !== 'boolean') falla('Tria si la condició de ' + que + ' és sí o no.');
      return condicio.valor;
    }
    if (variable.tipus === 'opcions') {
      if (!variable.opcions.includes(condicio.valor)) falla('Tria una de les opcions de ' + que + ' a la condició.');
      return condicio.valor;
    }
    if (variable.tipus === 'nombre') {
      const nombre = typeof condicio.valor === 'string' && condicio.valor.trim() ? Number(condicio.valor) : condicio.valor;
      if (typeof nombre !== 'number' || !Number.isFinite(nombre)) falla('La condició de ' + que + ' necessita un nombre.');
      return nombre;
    }
    return text(condicio.valor, 'el text de la condició de ' + que, 500);
  }

  function element(un, variables, nivell, compte) {
    if (esObjecte(un) && un.tipus === 'grup') return grup(un, variables, nivell + 1, compte);
    if (!esObjecte(un) || un.tipus !== 'condicio') falla('Una condició del marc lògic no té el format esperat.');
    if (++compte.condicions > MAXIM_CONDICIONS) falla('El marc lògic té massa condicions.');
    const variable = variables.find(una => una.nom === un.variable);
    if (!variable) falla('Una condició fa servir «' + un.variable + '», que no és cap variable de la regla.');
    if (!OPERADORS[variable.tipus].includes(un.operador)) {
      falla('«' + (PARAULES[un.operador] || un.operador) + '» no es pot fer servir amb «' + variable.nom + '», que és '
        + TIPUS[variable.tipus] + '.');
    }
    return { tipus: 'condicio', variable: variable.nom, operador: un.operador, valor: valor(un, variable) };
  }

  function grup(un, variables, nivell, compte) {
    if (nivell > MAXIM_NIVELLS) falla('El marc lògic té com a molt ' + MAXIM_NIVELLS + ' nivells de grups.');
    if (!esObjecte(un) || !Object.prototype.hasOwnProperty.call(MODES, un.mode) || !Array.isArray(un.condicions)) {
      falla('Un grup del marc lògic no té el format esperat.');
    }
    if (!un.condicions.length) falla('Un grup del marc lògic no té cap condició.');
    return { tipus: 'grup', mode: un.mode, condicions: un.condicions.map(fill => element(fill, variables, nivell, compte)) };
  }

  // La regla nova tal com es desa, o `ErrorCorreccio` amb el primer que li falta.
  function valida(regla) {
    if (!esObjecte(regla)) falla('La regla nova no té el format esperat.');
    if (typeof regla.id !== 'string' || !ID.test(regla.id)) falla('La regla nova no té un identificador vàlid.');
    if (typeof regla.modul !== 'string' || !MODUL.test(regla.modul)) falla('Tria el mòdul de la regla nova.');
    const titol = text(regla.titol, 'el títol de la regla', 200);
    const descripcio = text(regla.text, 'el text de la regla', 8000);
    if (!Array.isArray(regla.variables) || regla.variables.length > MAXIM_VARIABLES) falla('La regla té massa variables.');
    const noms = new Set();
    const variables = regla.variables.map(una => variable(una, noms));
    const logica = regla.logica == null ? null : grup(regla.logica, variables, 1, { condicions: 0 });
    return {
      id: regla.id,
      modul: regla.modul,
      titol,
      text: descripcio,
      variables,
      logica,
      resultat: text(regla.resultat, 'el resultat de la regla, el que passa quan es compleix', 2000),
      altrament: opcional(regla.altrament, 'el que passa quan no es compleix', 2000),
      si_desconegut: opcional(regla.si_desconegut, 'el que passa quan falta una dada', 2000),
      fonts: opcional(regla.fonts, 'el text de les fonts', 2000),
    };
  }

  // L’identificador de la propera regla nova: el següent al més alt que hi ha, també de les retirades.
  function seguentId(estat) {
    const numeros = Object.keys(estat.noves).map(id => Number((ID.exec(id) || [])[1] || 0));
    const seguent = Math.max(0, ...numeros) + 1;
    if (seguent > 999) falla('Ja hi ha 999 regles noves: no se’n poden proposar més.');
    return 'NOVA-' + String(seguent).padStart(3, '0');
  }

  // --- Llegir-la en paraules ---------------------------------------------------------------------------------------

  const cometes = valor => '«' + valor + '»';
  function condicio(una, variables) {
    const variable = variables.find(un => un.nom === una.variable);
    if (una.operador === 'desconegut') return cometes(una.variable) + ' no se sap';
    const valorEnParaules = variable && variable.tipus === 'si-no' ? (una.valor ? 'sí' : 'no')
      : variable && variable.tipus === 'nombre' ? String(una.valor) : cometes(una.valor);
    return cometes(una.variable) + ' ' + PARAULES[una.operador] + ' ' + valorEnParaules;
  }
  const capcalera = (mode, primer) => (mode === 'totes'
    ? (primer ? 'Es compleixen totes aquestes condicions:' : 'Totes aquestes:')
    : (primer ? 'Es compleix alguna d’aquestes condicions:' : 'Alguna d’aquestes:'));

  function liniesGrup(un, variables, nivell, linies) {
    for (const fill of un.condicions) {
      if (fill.tipus === 'grup') {
        linies.push({ tipus: 'element', text: capcalera(fill.mode, false), nivell });
        liniesGrup(fill, variables, nivell + 1, linies);
      } else {
        linies.push({ tipus: 'element', text: condicio(fill, variables), nivell });
      }
    }
  }

  // La regla en paraules, com a blocs (paràgraf o element de llista amb el seu nivell), per a la pàgina, el md i el
  // pdf.
  function llegeix(regla) {
    const linies = [{ tipus: 'paragraf', text: regla.text, nivell: 0 }];
    if (regla.variables.length) {
      linies.push({ tipus: 'paragraf', text: 'Variables d’entrada:', nivell: 0 });
      for (const una of regla.variables) {
        linies.push({ tipus: 'element', nivell: 0, text: cometes(una.nom) + ': ' + una.pregunta + ' (' + TIPUS[una.tipus]
          + (una.opcions.length ? ': ' + una.opcions.map(cometes).join(', ') : '') + '; la respon ' + QUI[una.qui]
          + (una.origen ? '; parteix de la pregunta ' + una.origen : '') + ').'
          + (una.revisio ? ' Què s’ha de revisar: ' + una.revisio : '') });
      }
    }
    if (regla.logica) {
      linies.push({ tipus: 'paragraf', text: 'Quan s’aplica. ' + capcalera(regla.logica.mode, true), nivell: 0 });
      liniesGrup(regla.logica, regla.variables, 0, linies);
    } else {
      linies.push({ tipus: 'paragraf', text: 'Quan s’aplica: el diu el text; no té marc lògic.', nivell: 0 });
    }
    linies.push({ tipus: 'paragraf', text: 'Llavors: ' + regla.resultat, nivell: 0 });
    if (regla.altrament) linies.push({ tipus: 'paragraf', text: 'Si no es compleix: ' + regla.altrament, nivell: 0 });
    if (regla.si_desconegut) linies.push({ tipus: 'paragraf', text: 'Si falta una dada: ' + regla.si_desconegut, nivell: 0 });
    if (regla.fonts) linies.push({ tipus: 'paragraf', text: 'Fonts: ' + regla.fonts, nivell: 0 });
    return linies;
  }

  // --- Les operacions ------------------------------------------------------------------------------------------

  function existent(estat, id, que) {
    const nova = estat.noves[id];
    if (!nova) falla('No hi ha cap regla nova ' + id + ' per ' + que + '.');
    if (nova.retirada) falla('La regla nova ' + id + ' està retirada: no es pot ' + que + '.');
    return nova;
  }

  C.operacions['nova-regla'] = {
    valida: op => ({ tipus: 'nova-regla', regla: valida(op.regla) }),
    aplica(estat, op, canvi) {
      if (estat.noves[op.regla.id]) falla('Ja hi ha una regla nova amb l’identificador ' + op.regla.id + '.');
      const proposada = { n: canvi.n, persona: canvi.persona, data: canvi.data };
      estat.noves[op.regla.id] = { ...op.regla, retirada: false, proposada, editada: null };
    },
  };
  C.operacions['edita-regla'] = {
    valida: op => ({ tipus: 'edita-regla', regla: valida(op.regla) }),
    aplica(estat, op, canvi) {
      const abans = existent(estat, op.regla.id, 'editar');
      const editada = { n: canvi.n, persona: canvi.persona, data: canvi.data };
      estat.noves[op.regla.id] = { ...op.regla, retirada: false, proposada: abans.proposada, editada };
      // L’aprovació era de la redacció d’abans.
      if (estat.regles[op.regla.id]) estat.regles[op.regla.id].aprovacio = null;
    },
  };
  C.operacions['retira-regla'] = {
    valida(op) {
      if (typeof op.regla !== 'string' || !ID.test(op.regla)) falla('La regla nova no té un identificador vàlid.');
      return { tipus: 'retira-regla', regla: op.regla };
    },
    aplica(estat, op) {
      existent(estat, op.regla, 'retirar').retirada = true;
    },
  };

  const nomNova = (id, estat, titol) => '«' + id + ' · ' + (titol || (estat.noves[id] ? estat.noves[id].titol : '')) + '»';
  C.resums['nova-regla'] = (op, nom, estat) => 'Ha proposat la regla nova ' + nomNova(op.regla.id, estat, op.regla.titol) + '.';
  C.resums['edita-regla'] = (op, nom, estat) => 'Ha editat la regla nova ' + nomNova(op.regla.id, estat, op.regla.titol) + '.';
  C.resums['retira-regla'] = (op, nom, estat) => 'Ha retirat la regla nova ' + nomNova(op.regla, estat) + '.';

  // El md del canvi porta la regla sencera, en paraules.
  function detall(titol, regla, avis) {
    const linies = ['## ' + titol, '', 'Mòdul: ' + regla.modul + '.', ''];
    let anterior = null;
    for (const bloc of llegeix(regla)) {
      if (anterior && !(bloc.tipus === 'element' && anterior === 'element')) linies.push('');
      linies.push(bloc.tipus === 'element' ? '  '.repeat(bloc.nivell) + '- ' + bloc.text : bloc.text);
      anterior = bloc.tipus;
    }
    return avis ? [...linies, '', avis] : linies;
  }
  C.detalls['nova-regla'] = op => detall('Regla proposada', valida(op.regla));
  C.detalls['edita-regla'] = (op, cataleg, estat) => detall('Regla editada', valida(op.regla),
    estat.regles[op.regla.id] && estat.regles[op.regla.id].aprovacio
      ? 'La regla estava aprovada: l’aprovació era de la redacció anterior i es treu.' : '');
  // Una regla nova d’una correcció que es carrega: la regla, si està retirada, i qui i quan la va proposar i editar.
  function marca(una, que) {
    const valida = una && Number.isInteger(una.n) && una.n >= 1 && typeof una.persona === 'string' && una.persona.trim()
      && typeof una.data === 'string' && /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d{3})?Z$/.test(una.data);
    if (!valida) falla('La regla nova no diu bé qui l’ha ' + que + ' ni quan.');
    return { n: una.n, persona: una.persona, data: una.data };
  }
  C.validaNova = nova => ({
    ...valida(nova),
    retirada: nova.retirada === true,
    proposada: marca(nova.proposada, 'proposada'),
    editada: nova.editada == null ? null : marca(nova.editada, 'editada'),
  });
  C.descriuNova = llegeix;

  const api = { TIPUS, OPERADORS, PARAULES, QUI, MAXIM_NIVELLS, valida, seguentId, llegeix, condicio };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else arrel.CEDIAL_NOVES = api;
})(typeof window === 'undefined' ? globalThis : window);
