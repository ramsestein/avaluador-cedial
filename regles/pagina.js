/* Pàgina de regles (P-005): pinta el catàleg de les regles (cataleg-regles.js) per a la revisió jurídica.

   Una secció per mòdul, agrupada com a la portada, i un desplegable per regla amb l’explicació, el recorregut de
   les dades (on s’introdueixen, què s’ha de revisar, què en fa el motor i què passa després), les fonts i la
   redacció de la taula de decisió. Les regles de M19 hi tenen, en lloc del recorregut, la fitxa de la pàgina de
   revisió de l’equip (l’objectiu, com s’aplica, el límit i la branca), i les condicions prospectives de la seva taula
   hi tenen una secció pròpia (P-007). Tot el que ve del catàleg s’hi escriu com a text, mai com a HTML. Al final de
   cada regla i de cada condició deixa el lloc on revisio.js hi posa el tic i els comentaris. */
'use strict';
(function () {
  const QUI = {
    sollicitant: 'La respon la persona sol·licitant.',
    revisor: 'La respon la persona revisora.',
  };

  // Un element amb els seus atributs i fills. Un fill que és text s’hi posa com a text.
  function el(nom, atributs, ...fills) {
    const node = document.createElement(nom);
    for (const [clau, valor] of Object.entries(atributs || {})) {
      if (valor !== null && valor !== undefined && valor !== false) node.setAttribute(clau, valor === true ? '' : String(valor));
    }
    for (const fill of fills.flat(Infinity)) if (fill !== null && fill !== undefined && fill !== '') node.append(fill);
    return node;
  }

  const nomDe = modul => modul.id + ' · ' + modul.funcio;

  function pas(titol, ...cos) {
    return el('li', null, el('strong', null, titol + '.'), ' ', ...cos);
  }

  // On s’introdueixen les dades que fa servir la regla: les preguntes, els resultats d’altres mòduls i el camí
  // que fan fins al motor.
  function onEntren(regla, modul, perId) {
    const parts = [];
    if (regla.preguntes.length) {
      parts.push(modul.apartat ? 'Al formulari, a l’apartat «' + modul.apartat + '»:' : 'A les preguntes del mòdul:');
      parts.push(el('ul', { class: 'preguntes' }, regla.preguntes.map(id => {
        const pregunta = modul.preguntes[id];
        return el('li', null, el('span', { class: 'codi' }, id), ' ', pregunta.text,
          pregunta.evidencia ? el('span', { class: 'evidencia' }, 'Evidència: ' + pregunta.evidencia) : null,
          el('span', { class: 'qui' }, QUI[pregunta.qui] || ''));
      })));
    }
    if (regla.antecedents.length) {
      parts.push('Fa servir el resultat de:');
      parts.push(el('ul', { class: 'antecedents' },
        regla.antecedents.map(id => el('li', null, perId[id] ? nomDe(perId[id]) : id))));
    }
    if (!parts.length) parts.push('No depèn d’una pregunta concreta: mira el conjunt dels fets del mòdul.');
    parts.push(el('p', null, modul.dades));
    return parts;
  }

  function font(una) {
    return el('li', null, una.titol ? [el('cite', null, una.titol), una.lloc ? ' — ' + una.lloc : ''] : una.lloc);
  }

  // La redacció de la taula. Una regla que la taula només anomena (M19) remet a l’apartat de la font.
  function redaccio(literal) {
    if (!literal.condicio && !literal.resultat) {
      return el('p', null, 'En aquesta regla, la taula de decisió només en dona l’apartat de la font: el que '
        + 's’aprova és el que diu aquell apartat.');
    }
    return el('dl', null,
      el('dt', null, 'Condició'), el('dd', null, literal.condicio),
      el('dt', null, 'Resultat'), el('dd', null, literal.resultat));
  }

  const insignies = id => [
    el('span', { class: 'badge warn', id: 'insignia-' + id }, 'Pendent d’aprovació'), ' ',
    el('span', { class: 'badge', id: 'quants-' + id, hidden: true }),
  ];

  // La redacció de la taula, plegada, amb la versió.
  function literal(una, modul) {
    return el('details', { class: 'literal' },
      el('summary', null, 'Redacció a la taula de decisió'),
      redaccio(una.literal),
      el('p', { class: 'meta' }, modul.taula ? 'Taula de decisió de ' + modul.id + ', versió ' + modul.taula.versio + '.' : ''));
  }

  // La fitxa d’una regla de M19, com a la pàgina de revisió de l’equip: el que fa la regla i com s’aplica. El que és
  // del mòdul (d’on surten les dades, què es revisa, què passa després) és a dalt, una sola vegada.
  function fitxa(una, modul) {
    const aplica = una.com_s_aplica;
    return el('details', { class: 'regla', id: 'regla-' + una.id },
      el('summary', null, el('span', { class: 'codi' }, una.id), ' ', el('span', { class: 'titol' }, una.titol), ' ',
        insignies(una.id)),
      el('div', { class: 'cos' },
        el('h4', null, 'Objectiu de la regla'),
        el('p', { class: 'explicacio' }, una.explicacio),
        el('div', { class: 'com-s-aplica', role: 'group', 'aria-label': 'Com s’aplica ' + una.id },
          el('h4', null, 'Com s’aplica'),
          el('dl', null,
            el('dt', null, 'Dades d’entrada'),
            el('dd', null, el('ul', { class: 'entrades' }, aplica.entrades.map(entrada =>
              el('li', null, el('span', { class: 'dada' }, entrada.dada), ' ', el('code', null, entrada.camp))))),
            el('dt', null, 'Què contrasta'), el('dd', null, aplica.contrasta),
            el('dt', null, 'Què activa'), el('dd', null, aplica.activa),
            el('dt', null, 'Branca de risc'), el('dd', null, aplica.branca_risc))),
        el('h4', null, 'Límit explícit'),
        el('p', null, una.limit),
        el('dl', { class: 'recorregut' },
          el('dt', null, 'Branca'), el('dd', null, una.branca),
          el('dt', null, 'Naturalesa'), el('dd', null, una.origen)),
        una.fonts.length ? [el('h4', null, 'Fonts'), el('ul', { class: 'fonts' }, una.fonts.map(font))] : null,
        literal(una, modul),
        el('div', { class: 'revisio', 'data-regla': una.id, 'data-taula': modul.taula.versio })));
  }

  // Les condicions prospectives de la taula del mòdul (M19): cadascuna es revisa com una regla.
  function condicions(modul) {
    return el('section', { class: 'condicions', id: 'condicions-' + modul.id, 'aria-labelledby': 't-condicions-' + modul.id },
      el('h4', { id: 't-condicions-' + modul.id }, 'Condicions prospectives a contrastar'),
      el('p', { class: 'meta' }, 'Revisa la redacció, el supòsit d’activació i la font de cada condició de ' + modul.id
        + '. S’aproven i es comenten com les regles; la revisió no comprova si l’obligació ja s’ha complert en un expedient.'),
      modul.condicions.map(una => el('details', { class: 'condicio', id: 'condicio-' + una.id },
        el('summary', null, el('span', { class: 'codi' }, una.id), ' ', el('span', { class: 'titol' }, una.titol), ' ',
          insignies(una.id), el('span', { class: 'text-condicio' }, una.text)),
        el('div', { class: 'cos' },
          el('blockquote', { class: 'clausula' }, una.text),
          el('dl', { class: 'recorregut' },
            el('dt', null, 'Classificació que l’activa'), el('dd', null, una.classificacio),
            el('dt', null, 'Quan s’incorpora'), el('dd', null, una.quan),
            el('dt', null, 'Naturalesa'), el('dd', null, una.origen)),
          una.fonts.length ? [el('h4', null, 'Fonts'), el('ul', { class: 'fonts' }, una.fonts.map(font))]
            : el('p', { class: 'meta' }, 'Criteri intern; sense referència normativa específica.'),
          el('div', { class: 'revisio', 'data-regla': una.id, 'data-taula': modul.taula.versio, 'data-tipus': 'condicio' })))));
  }

  function regla(una, modul, perId) {
    if (una.com_s_aplica) return fitxa(una, modul);
    const motor = 'Quan s’avalua ' + modul.id + ', el motor comprova aquesta regla amb els fets revisats i, si '
      + 's’hi aplica, la cita a la traça del resultat amb el motiu.';
    return el('details', { class: 'regla', id: 'regla-' + una.id },
      el('summary', null,
        el('span', { class: 'codi' }, una.id), ' ', el('span', { class: 'titol' }, una.titol), ' ', insignies(una.id)),
      el('div', { class: 'cos' },
        el('p', { class: 'explicacio' }, una.explicacio),
        el('p', { class: 'meta' }, 'Origen: ' + una.origen + '.'),
        una.literal.text ? [el('h4', null, 'Text que s’afegeix a la proposta'),
          el('blockquote', { class: 'clausula' }, una.literal.text)] : null,
        el('h4', null, 'Recorregut de les dades'),
        el('ol', { class: 'passos' },
          pas('On s’introdueixen les dades', onEntren(una, modul, perId)),
          pas('Què ha de revisar la persona revisora', modul.revisio),
          pas('Què en fa el motor', motor, una.si_falta ? ' Si falta un fet: ' + una.si_falta : ''),
          pas('Després', modul.despres)),
        una.fonts.length ? [el('h4', null, 'Fonts'), el('ul', { class: 'fonts' }, una.fonts.map(font))] : null,
        literal(una, modul),
        // El tic i els comentaris els hi posa revisio.js.
        el('div', { class: 'revisio', 'data-regla': una.id, 'data-taula': modul.taula.versio })));
  }

  function seccio(modul, perId) {
    const condicionsDe = modul.condicions || [], fontsDe = modul.fonts_i_limits || [];
    const recompte = (modul.regles.length === 1 ? '1 regla' : modul.regles.length + ' regles')
      + (condicionsDe.length ? ' i ' + condicionsDe.length + ' condicions' : '');
    return el('section', { class: 'modul', id: modul.id, 'aria-labelledby': 't-' + modul.id },
      el('h3', { id: 't-' + modul.id }, nomDe(modul)),
      el('p', { class: 'control' }, 'Control principal: ' + modul.control),
      el('dl', { class: 'recorregut' },
        el('dt', null, 'Què decideix'), el('dd', null, modul.decideix),
        el('dt', null, 'D’on surten les dades'), el('dd', null, modul.dades),
        el('dt', null, 'Què s’ha de revisar'), el('dd', null, modul.revisio),
        el('dt', null, 'Què passa després'), el('dd', null, modul.despres)),
      fontsDe.length ? [el('h4', null, 'Fonts i límits de la revisió'), el('dl', { class: 'recorregut' },
        fontsDe.map(una => [el('dt', null, una.titol), el('dd', null, una.text)]))] : null,
      modul.regles.length
        ? [el('p', { class: 'meta' }, 'Taula de decisió versió ' + modul.taula.versio + ' · ' + recompte
            + ', pendents d’aprovació.'), modul.regles.map(una => regla(una, modul, perId)),
          condicionsDe.length ? condicions(modul) : null]
        : el('p', { class: 'buit' }, modul.taula
          ? 'La taula de decisió d’aquest mòdul encara no té regles.'
          : 'Aquest mòdul no té taula de decisió: el que fa és el que diu a dalt.'));
  }

  function pinta(cataleg) {
    const perId = Object.fromEntries(cataleg.moduls.map(modul => [modul.id, modul]));
    document.getElementById('cadena').textContent = cataleg.cadena;
    document.getElementById('index-grups').replaceChildren(...cataleg.grups.map(grup => el('div', null,
      el('p', null, grup.titol),
      el('ul', null, grup.moduls.map(id => el('li', null, el('a', { href: '#' + id }, nomDe(perId[id]))))))));
    document.getElementById('moduls').replaceChildren(...cataleg.grups.map(grup => [
      el('h2', null, grup.titol),
      grup.moduls.map(id => seccio(perId[id], perId)),
    ]).flat(2));
    document.getElementById('index').hidden = false;
  }

  document.addEventListener('DOMContentLoaded', () => {
    const cataleg = window.CEDIAL_CATALEG_REGLES;
    if (!cataleg || !Array.isArray(cataleg.moduls)) {
      document.getElementById('sense-cataleg').hidden = false;
      return;
    }
    pinta(cataleg);
  });
})();
