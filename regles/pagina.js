/* Pàgina de regles (P-005): pinta el catàleg de les regles (cataleg-regles.js) per a la revisió jurídica.

   Una secció per mòdul, agrupada com a la portada, i un desplegable per regla amb l’explicació, el recorregut de
   les dades (on s’introdueixen, què s’ha de revisar, què en fa el motor i què passa després), les fonts i la
   redacció de la taula de decisió. Tot el que ve del catàleg s’hi escriu com a text, mai com a HTML. Al final de
   cada regla deixa el lloc on revisio.js hi posa el tic i els comentaris. */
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

  // Les condicions que la regla incorpora al dictamen (M19-R09), agrupades per quan s’hi citen.
  function condicions(llista) {
    const grups = [];
    for (const una of llista) {
      const darrer = grups[grups.length - 1];
      if (darrer && darrer.grup === una.grup) darrer.condicions.push(una);
      else grups.push({ grup: una.grup, condicions: [una] });
    }
    return [el('h4', null, 'Condicions que cita el dictamen'), grups.map(grup => [
      el('p', { class: 'grup-condicions' }, grup.grup + ':'),
      el('ul', { class: 'condicions' }, grup.condicions.map(una =>
        el('li', null, (una.article ? 'Article ' + una.article : 'Criteri intern') + ': ' + una.text))),
    ])];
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

  function regla(una, modul, perId) {
    const motor = 'Quan s’avalua ' + modul.id + ', el motor comprova aquesta regla amb els fets revisats i, si '
      + 's’hi aplica, la cita a la traça del resultat amb el motiu.';
    const taula = modul.taula ? 'Taula de decisió de ' + modul.id + ', versió ' + modul.taula.versio + '.' : '';
    return el('details', { class: 'regla', id: 'regla-' + una.id },
      el('summary', null,
        el('span', { class: 'codi' }, una.id), ' ', el('span', { class: 'titol' }, una.titol), ' ',
        el('span', { class: 'badge warn', id: 'insignia-' + una.id }, 'Pendent d’aprovació'), ' ',
        el('span', { class: 'badge', id: 'quants-' + una.id, hidden: true })),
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
        una.condicions.length ? condicions(una.condicions) : null,
        una.fonts.length ? [el('h4', null, 'Fonts'), el('ul', { class: 'fonts' }, una.fonts.map(font))] : null,
        el('details', { class: 'literal' },
          el('summary', null, 'Redacció a la taula de decisió'),
          redaccio(una.literal),
          el('p', { class: 'meta' }, taula)),
        // El tic i els comentaris els hi posa revisio.js.
        el('div', { class: 'revisio', 'data-regla': una.id, 'data-taula': modul.taula.versio })));
  }

  function seccio(modul, perId) {
    const recompte = modul.regles.length === 1 ? '1 regla' : modul.regles.length + ' regles';
    return el('section', { class: 'modul', id: modul.id, 'aria-labelledby': 't-' + modul.id },
      el('h3', { id: 't-' + modul.id }, nomDe(modul)),
      el('p', { class: 'control' }, 'Control principal: ' + modul.control),
      el('dl', { class: 'recorregut' },
        el('dt', null, 'Què decideix'), el('dd', null, modul.decideix),
        el('dt', null, 'D’on surten les dades'), el('dd', null, modul.dades),
        el('dt', null, 'Què s’ha de revisar'), el('dd', null, modul.revisio),
        el('dt', null, 'Què passa després'), el('dd', null, modul.despres)),
      modul.regles.length
        ? [el('p', { class: 'meta' }, 'Taula de decisió versió ' + modul.taula.versio + ' · ' + recompte
            + ', pendents d’aprovació.'), modul.regles.map(una => regla(una, modul, perId))]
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
