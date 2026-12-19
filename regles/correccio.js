/* Correcció de les regles (P-005, ADR-011): el model, sense pàgina.

   La correcció és una sèrie de canvis. Cada canvi és un fitxer md (canvi-0001.md, canvi-0002.md…) que diu, en
   text, qui ha fet què i quan, i porta l’operació en un comentari perquè es pugui tornar a aplicar. L’estat de la
   correcció és el que queda d’aplicar la sèrie en ordre: res no s’esborra, i tornar a un punt anterior és un canvi
   més. El model no toca la pàgina: funciona igual al navegador (window.CEDIAL_CORRECCIO) que amb Node
   (module.exports), que és com es prova. */
'use strict';
(function (arrel) {
  const FORMAT_CANVI = 'cedial-canvi-regles-1.0';
  const FORMAT_CORRECCIO = 'cedial-correccio-regles-1.0';
  const MARCA_CANVI = 'cedial-canvi-regles';
  const MARCA_CORRECCIO = 'cedial-correccio-regles';
  const MAXIM = 9999;
  const MAXIM_TEXT = 8000;
  const MAXIM_PERSONA = 120;
  // Identificadors de regla: els de les taules (M05-R01) i els de les regles noves (NOVA-001).
  const ID = /^[A-Z0-9][A-Za-z0-9-]{1,40}$/;
  const NOM = /^canvi-(\d{4})\.md$/;
  const DATA = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d{3})?Z$/;

  class ErrorCorreccio extends Error {}

  const falla = text => { throw new ErrorCorreccio(text); };
  const copia = valor => JSON.parse(JSON.stringify(valor));
  const quatre = n => String(n).padStart(4, '0');
  const quants = (n, un, molts) => n + ' ' + (n === 1 ? un : molts);
  const nomCanvi = n => 'canvi-' + quatre(n) + '.md';
  function numeroDe(nom) {
    const trobat = NOM.exec(nom);
    return trobat && Number(trobat[1]) >= 1 ? Number(trobat[1]) : null;
  }
  const buit = () => ({ regles: {}, noves: {} });
  const esObjecte = valor => valor !== null && typeof valor === 'object' && !Array.isArray(valor);
  // Dins d’un comentari HTML, el JSON no pot tancar-lo ni obrir res: < i > s’hi escriuen escapats.
  const jsonSegur = valor => JSON.stringify(valor).replace(/</g, '\\u003c').replace(/>/g, '\\u003e');

  function text(valor, que, maxim = MAXIM_TEXT) {
    if (typeof valor !== 'string' || !valor.trim()) falla('Falta ' + que + '.');
    if (valor.length > maxim) falla(que[0].toUpperCase() + que.slice(1) + ' és massa llarg.');
    return valor.trim();
  }
  function persona(valor) {
    if (typeof valor !== 'string' || !valor.trim()) falla('Escriu el teu nom abans de desar cap canvi.');
    return text(valor, 'el nom de la persona revisora', MAXIM_PERSONA);
  }
  const id = valor => (typeof valor === 'string' && ID.test(valor) ? valor : falla('La regla no té un identificador vàlid.'));

  // --- L’estat ------------------------------------------------------------------------------------------------

  // Una regla a l’estat: la seva aprovació, si n’hi ha, i els comentaris, en ordre.
  function revisioDe(estat, regla) {
    if (!estat.regles[regla]) estat.regles[regla] = { aprovacio: null, comentaris: [] };
    return estat.regles[regla];
  }

  function validaEstat(estat) {
    if (!esObjecte(estat) || !esObjecte(estat.regles) || !esObjecte(estat.noves)) falla('La correcció no té el format esperat.');
    for (const [regla, revisio] of Object.entries(estat.regles)) {
      id(regla);
      if (!esObjecte(revisio) || !Array.isArray(revisio.comentaris)) falla('La revisió de ' + regla + ' no té el format esperat.');
      if (revisio.aprovacio !== null && !esObjecte(revisio.aprovacio)) falla('L’aprovació de ' + regla + ' no té el format esperat.');
      for (const comentari of revisio.comentaris) {
        if (!esObjecte(comentari)) falla('Un comentari de ' + regla + ' no té el format esperat.');
        text(comentari.text, 'el text d’un comentari');
        persona(comentari.persona);
      }
    }
    for (const [regla, nova] of Object.entries(estat.noves)) {
      id(regla);
      if (!esObjecte(nova)) falla('La regla nova ' + regla + ' no té el format esperat.');
      estat.noves[regla] = validaNova({ ...nova, id: regla });
    }
    return estat;
  }

  // Les operacions que la pàgina desa. Les de les regles noves les afegeix `operacions` (regles/noves.js).
  const operacions = {
    aprova: {
      valida: op => ({ tipus: 'aprova', regla: id(op.regla), taula: op.taula == null ? null : text(op.taula, 'la versió de la taula', 40) }),
      aplica(estat, op, canvi) {
        revisioDe(estat, op.regla).aprovacio = { n: canvi.n, persona: canvi.persona, data: canvi.data, taula: op.taula };
      },
    },
    'treu-aprovacio': {
      valida: op => ({ tipus: 'treu-aprovacio', regla: id(op.regla) }),
      aplica(estat, op) {
        revisioDe(estat, op.regla).aprovacio = null;
      },
    },
    comenta: {
      valida: op => ({ tipus: 'comenta', regla: id(op.regla), text: text(op.text, 'el text del comentari') }),
      aplica(estat, op, canvi) {
        revisioDe(estat, op.regla).comentaris.push({ n: canvi.n, persona: canvi.persona, data: canvi.data, text: op.text });
      },
    },
    recupera: {
      valida(op) {
        if (!Number.isInteger(op.fins) || op.fins < 1 || op.fins >= MAXIM) falla('El punt que es vol recuperar no és vàlid.');
        return { tipus: 'recupera', fins: op.fins };
      },
      aplica(estat, op, canvi, anteriors) {
        if (op.fins >= canvi.n) falla('Només es pot recuperar un punt anterior al canvi.');
        return copia(anteriors[op.fins]);
      },
    },
    importa: {
      valida: op => ({
        tipus: 'importa',
        origen: op.origen == null ? null : text(op.origen, 'el nom del fitxer', 200),
        estat: validaEstat(copia(op.estat)),
      }),
      aplica: (estat, op) => copia(op.estat),
    },
  };

  function validaOp(op) {
    if (!esObjecte(op) || !Object.prototype.hasOwnProperty.call(operacions, op.tipus)) falla('L’operació no és cap de les que es poden desar.');
    return operacions[op.tipus].valida(op);
  }

  // L’estat després d’un canvi. `anteriors[k]` és l’estat després del canvi k (0: sense cap canvi).
  function aplica(estat, canvi, anteriors) {
    const nou = copia(estat);
    const resultat = operacions[canvi.op.tipus].aplica(nou, canvi.op, canvi, anteriors);
    return resultat === undefined ? nou : resultat;
  }

  // --- Els canvis com a md ------------------------------------------------------------------------------------

  function dataLlegible(data) {
    const [dia, hora] = data.split('T');
    const [any, mes, d] = dia.split('-');
    return d + '/' + mes + '/' + any + ' ' + hora.slice(0, 5) + ' UTC';
  }

  // El nom amb què la correcció mostra una regla o una condició: «M05-R03 · títol», «M19-A26-01 · Article 26(1)».
  function nomRegla(regla, cataleg, estat) {
    const nova = estat && estat.noves[regla];
    if (nova) return regla + ' · ' + nova.titol;
    const trobada = cataleg && (trobaRegla(cataleg, regla) || trobaCondicio(cataleg, regla));
    return trobada ? regla + ' · ' + (trobada.regla || trobada.condicio).titol : regla;
  }

  function trobaRegla(cataleg, regla) {
    for (const modul of cataleg.moduls) {
      const trobada = modul.regles.find(una => una.id === regla);
      if (trobada) return { modul, regla: trobada };
    }
    return null;
  }

  // Les condicions prospectives de la taula d’un mòdul (M19, P-007) es revisen com les regles.
  function trobaCondicio(cataleg, id) {
    for (const modul of cataleg.moduls) {
      const trobada = (modul.condicions || []).find(una => una.id === id);
      if (trobada) return { modul: modul.id, condicio: trobada };
    }
    return null;
  }

  const resums = {
    aprova: (op, nom, estat, que) => 'Ha aprovat ' + que(op.regla) + ' ' + nom(op.regla) + '.',
    'treu-aprovacio': (op, nom, estat, que) => 'Ha tret l’aprovació de ' + que(op.regla) + ' ' + nom(op.regla) + '.',
    comenta: (op, nom, estat, que) => 'Ha comentat ' + que(op.regla) + ' ' + nom(op.regla) + '.',
    recupera: op => 'Ha recuperat la correcció tal com era després del canvi ' + quatre(op.fins) + '.',
    importa: op => 'Ha carregat una correcció descarregada' + (op.origen ? ' («' + op.origen + '»)' : '') + '.',
  };

  // Què ha fet una operació, en una frase. `estat` és el d’abans del canvi (hi són les regles noves).
  function resum(op, cataleg, estat) {
    const nom = regla => '«' + nomRegla(regla, cataleg, estat) + '»';
    const que = regla => (cataleg && !(estat && estat.noves[regla]) && trobaCondicio(cataleg, regla) ? 'la condició' : 'la regla');
    return resums[op.tipus](op, nom, estat, que);
  }

  const detalls = {
    aprova(op, cataleg) {
      const condicio = cataleg && trobaCondicio(cataleg, op.regla);
      if (condicio) {
        return ['## Condició aprovada', '', 'A la taula de decisió de ' + condicio.modul
          + (op.taula ? ', versió ' + op.taula : '') + ':', '', '- **Text:** ' + condicio.condicio.text];
      }
      const trobada = cataleg && trobaRegla(cataleg, op.regla);
      if (!trobada) return [];
      const literal = trobada.regla.literal;
      const taula = 'la taula de decisió de ' + trobada.modul.id + (op.taula ? ', versió ' + op.taula : '');
      // Una regla que la taula només anomena (M19) s’aprova pel que diu l’apartat de la font.
      if (!literal.condicio && !literal.resultat) {
        return ['## Regla aprovada', '', 'A ' + taula + ' la regla només és l’apartat de la font:', '',
          ...trobada.regla.fonts.map(una => '- **Font:** '
            + (una.titol ? una.titol + (una.lloc ? ' — ' + una.lloc : '') : una.lloc))];
      }
      return [
        '## Regla aprovada',
        '',
        'Redacció a ' + taula + ':',
        '',
        '- **Condició:** ' + literal.condicio,
        '- **Resultat:** ' + literal.resultat,
        ...(literal.text ? ['- **Text de la clàusula:** ' + literal.text] : []),
      ];
    },
    comenta: op => ['## Comentari', '', ...op.text.split('\n').map(linia => '> ' + linia)],
    importa(op) {
      const regles = Object.values(op.estat.regles);
      const aprovades = regles.filter(una => una.aprovacio).length;
      const comentaris = regles.reduce((suma, una) => suma + una.comentaris.length, 0);
      return [
        '## Correcció carregada',
        '',
        'Substitueix la correcció que hi havia: ' + quants(aprovades, 'regla aprovada', 'regles aprovades') + ', '
          + quants(comentaris, 'comentari', 'comentaris') + ' i '
          + quants(Object.keys(op.estat.noves).length, 'regla nova', 'regles noves') + '.',
      ];
    },
  };

  function escriuCanvi(canvi, cataleg, estat) {
    const detall = detalls[canvi.op.tipus] ? detalls[canvi.op.tipus](canvi.op, cataleg, estat) : [];
    const marca = { format: FORMAT_CANVI, n: canvi.n, data: canvi.data, persona: canvi.persona, op: canvi.op };
    return [
      '# Canvi ' + quatre(canvi.n) + ' de la correcció de les regles',
      '',
      '- **Data:** ' + dataLlegible(canvi.data),
      '- **Persona revisora:** ' + canvi.persona,
      '- **Què ha fet:** ' + resum(canvi.op, cataleg, estat),
      ...(detall.length ? ['', ...detall] : []),
      '',
      '<!-- ' + MARCA_CANVI + ' ' + jsonSegur(marca) + ' -->',
      '',
    ].join('\n');
  }

  // La marca del final del fitxer. Si n’hi ha més d’una (un comentari en pot copiar una), val la darrera: la que
  // escriu la pàgina sempre és l’última línia.
  function llegeixMarca(text, marca) {
    const trobades = [...String(text).matchAll(new RegExp('<!-- ' + marca + ' (\\{.*\\}) -->', 'g'))];
    if (!trobades.length) return null;
    try {
      return JSON.parse(trobades[trobades.length - 1][1]);
    } catch (error) {
      return null;
    }
  }

  // El canvi que porta un fitxer de la sèrie. `ErrorCorreccio` si no se’n pot treure o no és el del seu nom.
  function llegeixCanvi(nom, text) {
    const marca = llegeixMarca(text, MARCA_CANVI);
    if (!marca || marca.format !== FORMAT_CANVI) falla('No porta cap canvi que la pàgina sàpiga llegir.');
    if (marca.n !== numeroDe(nom)) falla('Diu que és el canvi ' + marca.n + ', i no ho és.');
    if (typeof marca.data !== 'string' || !DATA.test(marca.data)) falla('No té una data vàlida.');
    return { n: marca.n, data: marca.data, persona: persona(marca.persona), op: validaOp(marca.op) };
  }

  // L’estat de la correcció a partir de la sèrie (nom → text). Un canvi que no es pot llegir, o que no es pot
  // aplicar on és, no s’aplica i se n’avisa; la resta, sí.
  function reconstrueix(canvis, cataleg) {
    const noms = Object.keys(canvis).filter(numeroDe).sort();
    const anteriors = [buit()];
    const historial = [];
    const avisos = [];
    let estat = buit();
    let esperat = 1;
    for (const nom of noms) {
      const n = numeroDe(nom);
      for (; esperat < n; esperat++) {
        avisos.push('Falta el canvi ' + quatre(esperat) + ' de la sèrie.');
        anteriors[esperat] = estat;
      }
      try {
        const canvi = llegeixCanvi(nom, canvis[nom]);
        const fet = resum(canvi.op, cataleg, estat);
        estat = aplica(estat, canvi, anteriors);
        historial.push({ ...canvi, nom, fet, text: canvis[nom] });
      } catch (error) {
        if (!(error instanceof ErrorCorreccio)) throw error;
        avisos.push('El canvi ' + quatre(n) + ' no s’ha aplicat. ' + error.message);
      }
      anteriors[n] = estat;
      esperat = n + 1;
    }
    return { estat, historial, avisos, anteriors, seguent: esperat };
  }

  // --- Desar ----------------------------------------------------------------------------------------------------

  // Desa al servidor de l’aplicació (portal/serveix.py): la sèrie a `base` (…/dades/regles/).
  function magatzemServidor(fetch, base) {
    // Sense resposta (la xarxa, el servidor aturat) el canvi no es desa, i se’n diu el motiu.
    async function demana(adreca, opcions) {
      try {
        return await fetch(adreca, opcions);
      } catch (error) {
        return falla('No s’ha pogut parlar amb el servidor: el canvi no s’ha desat. Torna-ho a provar.');
      }
    }
    return {
      on: 'servidor',
      async desa(nom, text) {
        const resposta = await demana(base + nom, {
          method: 'PUT',
          headers: { 'Content-Type': 'text/markdown; charset=utf-8' },
          body: text,
        });
        if (resposta.status === 409) return 'conflicte';
        if (!resposta.ok) falla('El servidor no ha desat el canvi (' + resposta.status + ').');
        return 'desat';
      },
      async llegeix(nom) {
        const resposta = await demana(base + nom, { cache: 'no-store' });
        if (resposta.status === 404) return null;
        if (!resposta.ok) falla('El servidor no ha donat el canvi ' + nom + ' (' + resposta.status + ').');
        return resposta.text();
      },
    };
  }

  // Desa a la pestanya del navegador, on no hi ha servidor de l’aplicació: es perd en tancar-la.
  function magatzemPestanya(emmagatzematge, clau) {
    const tots = () => {
      try {
        const desat = JSON.parse(emmagatzematge.getItem(clau) || '{}');
        return esObjecte(desat.canvis) ? desat.canvis : {};
      } catch (error) {
        return {};
      }
    };
    return {
      on: 'pestanya',
      tots,
      async desa(nom, text) {
        const canvis = tots();
        const darrer = Math.max(0, ...Object.keys(canvis).map(numeroDe).filter(Boolean));
        if (numeroDe(nom) !== darrer + 1) return 'conflicte';
        canvis[nom] = text;
        emmagatzematge.setItem(clau, JSON.stringify({ format: FORMAT_CANVI, canvis }));
        return 'desat';
      },
      async llegeix(nom) {
        const canvis = tots();
        return Object.prototype.hasOwnProperty.call(canvis, nom) ? canvis[nom] : null;
      },
    };
  }

  /* Desa el canvi que vol fer la persona. `vol(estat)` diu, a partir de l’estat de la correcció, quina operació
     cal desar, o null si ja no cal (algú altre ja ho ha fet). Si una altra persona ha desat abans el mateix número,
     recull els canvis nous, torna a preguntar `vol` i el desa amb el número següent. Torna la sèrie, amb el canvi. */
  async function desa({ magatzem, canvis, vol, persona: qui, ara, cataleg }) {
    const nom = persona(qui);
    const serie = { ...canvis };
    for (let intent = 0; intent < 20; intent++) {
      const { estat, seguent } = reconstrueix(serie, cataleg);
      const op = vol(estat);
      if (!op) return { desat: null, canvis: serie };
      const canvi = { n: seguent, data: ara(), persona: nom, op: validaOp(op) };
      if (canvi.n > MAXIM) falla('La correcció ja té ' + MAXIM + ' canvis: descarrega-la i comença’n una de nova.');
      const fitxer = nomCanvi(canvi.n);
      const text = escriuCanvi(canvi, cataleg, estat);
      if (await magatzem.desa(fitxer, text) === 'desat') {
        serie[fitxer] = text;
        return { desat: canvi, canvis: serie };
      }
      let nous = 0;
      for (let n = canvi.n; ; n++) {
        const trobat = await magatzem.llegeix(nomCanvi(n));
        if (trobat === null) break;
        serie[nomCanvi(n)] = trobat;
        nous++;
      }
      if (!nous) falla('No s’ha pogut desar el canvi: la sèrie ha canviat i no se’n troben els canvis nous.');
    }
    return falla('No s’ha pogut desar el canvi: hi ha massa canvis seguits d’altres persones. Torna-ho a provar.');
  }

  // --- La correcció sencera ---------------------------------------------------------------------------------------

  /* La correcció com a blocs (títol, apartat, subapartat, paràgraf, element de llista), els mateixos per al md i per al
     pdf. `fins` és el punt de la sèrie (el número del darrer canvi que hi compta). */
  function documentCorreccio({ estat, historial, cataleg, fins, ara }) {
    const blocs = [];
    const afegeix = (tipus, text, nivell = 0) => blocs.push({ tipus, text, nivell });
    const regles = cataleg.moduls.flatMap(modul => modul.regles);
    const condicions = cataleg.moduls.flatMap(modul => modul.condicions || []);
    const revisions = Object.values(estat.regles);
    const aprovada = una => Boolean(estat.regles[una.id] && estat.regles[una.id].aprovacio);
    const aprovades = regles.filter(aprovada).length;
    const comentaris = revisions.reduce((suma, una) => suma + una.comentaris.length, 0);
    const noves = Object.entries(estat.noves);
    const comptats = historial.filter(canvi => canvi.n <= fins);
    afegeix('titol', 'Correcció de les regles del motor CEDIAL');
    afegeix('paragraf', (fins === 0 ? 'Estat abans de cap canvi' : 'Estat després del canvi ' + quatre(fins))
      + '. Descarregada el ' + dataLlegible(ara) + '.');
    afegeix('paragraf', 'Les regles continuen pendents d’aprovació institucional: aquesta correcció és la revisió '
      + 'jurídica que se n’ha fet amb l’Avaluador CEDIAL i no canvia el motor.');
    afegeix('apartat', 'Resum');
    afegeix('element', 'Regles aprovades a la revisió: ' + aprovades + ' de ' + regles.length + '.');
    if (condicions.length) {
      afegeix('element', 'Condicions aprovades a la revisió: ' + condicions.filter(aprovada).length + ' de '
        + condicions.length + '.');
    }
    afegeix('element', 'Comentaris: ' + comentaris + '.');
    afegeix('element', 'Regles noves proposades: ' + noves.filter(([, nova]) => !nova.retirada).length + '.');
    afegeix('element', 'Canvis desats: ' + comptats.length + '.');
    afegeix('apartat', 'Regles de les taules de decisió');
    for (const modul of cataleg.moduls.filter(un => un.regles.length)) {
      afegeix('subapartat', modul.id + ' · ' + modul.funcio + ' (taula ' + modul.taula.versio + ')');
      for (const regla of modul.regles) blocsRegla(afegeix, regla.id + ' · ' + regla.titol, estat.regles[regla.id]);
    }
    if (condicions.length) {
      afegeix('apartat', 'Condicions prospectives');
      for (const modul of cataleg.moduls.filter(un => (un.condicions || []).length)) {
        afegeix('subapartat', modul.id + ' · ' + modul.funcio + ' (taula ' + modul.taula.versio + ')');
        for (const una of modul.condicions) blocsRegla(afegeix, una.id + ' · ' + una.titol, estat.regles[una.id]);
      }
    }
    const sobreres = Object.keys(estat.regles)
      .filter(regla => !estat.noves[regla] && !trobaRegla(cataleg, regla) && !trobaCondicio(cataleg, regla));
    if (sobreres.length) {
      afegeix('subapartat', 'Regles revisades que ja no són a les taules');
      for (const regla of sobreres) blocsRegla(afegeix, regla, estat.regles[regla]);
    }
    if (noves.length) {
      afegeix('apartat', 'Regles noves proposades');
      for (const [regla, nova] of noves) blocsNova(afegeix, regla, nova, estat.regles[regla]);
    }
    afegeix('apartat', 'Historial de canvis');
    if (!comptats.length) afegeix('paragraf', 'Encara no s’ha desat cap canvi.');
    for (const canvi of comptats) {
      afegeix('element', quatre(canvi.n) + ' · ' + dataLlegible(canvi.data) + ' · ' + canvi.persona + ' · ' + canvi.fet);
    }
    return blocs;
  }

  function blocsRegla(afegeix, nom, revisio) {
    const aprovacio = revisio && revisio.aprovacio;
    afegeix('element', nom + ' — ' + (aprovacio
      ? 'aprovada per ' + aprovacio.persona + ' el ' + dataLlegible(aprovacio.data)
        + (aprovacio.taula ? ' (taula ' + aprovacio.taula + ')' : '')
      : 'pendent d’aprovació'));
    for (const comentari of revisio ? revisio.comentaris : []) {
      afegeix('element', comentari.persona + ', ' + dataLlegible(comentari.data) + ': ' + comentari.text, 1);
    }
  }

  /* Les regles noves les valida i les descriu regles/noves.js. Sense, una correcció amb regles noves no es carrega i
     de cada una només se’n dona el text. */
  let validaNova = () => falla('Aquesta pàgina no sap llegir regles noves.');
  let descriuNova = nova => [{ tipus: 'paragraf', text: nova.text, nivell: 0 }];
  function blocsNova(afegeix, regla, nova, revisio) {
    afegeix('subapartat', regla + ' · ' + nova.titol + ' (' + nova.modul + ')' + (nova.retirada ? ' — retirada' : ''));
    for (const bloc of descriuNova(nova)) afegeix(bloc.tipus, bloc.text, bloc.nivell);
    afegeix('paragraf', 'Proposada per ' + nova.proposada.persona + ' el ' + dataLlegible(nova.proposada.data)
      + (nova.editada ? '; editada per ' + nova.editada.persona + ' el ' + dataLlegible(nova.editada.data) : '') + '.');
    blocsRegla(afegeix, 'Revisió', revisio);
  }

  function md(blocs) {
    const prefix = { titol: '# ', apartat: '## ', subapartat: '### ', paragraf: '' };
    const linies = [];
    let anterior = null;
    for (const bloc of blocs) {
      const llista = bloc.tipus === 'element';
      if (anterior && !(llista && anterior === 'element')) linies.push('');
      // Un comentari de més d’una línia continua dins del seu element de la llista.
      const sagnat = llista ? '  '.repeat(bloc.nivell) : '';
      const text = bloc.text.split('\n').join('\n' + sagnat + '  ');
      linies.push(llista ? sagnat + '- ' + text : prefix[bloc.tipus] + text);
      anterior = bloc.tipus;
    }
    return linies.join('\n');
  }

  // El md de la correcció, amb l’estat al final perquè es pugui tornar a carregar.
  function mdCorreccio(dades) {
    const marca = { format: FORMAT_CORRECCIO, fins: dades.fins, estat: dades.estat };
    return md(documentCorreccio(dades)) + '\n\n<!-- ' + MARCA_CORRECCIO + ' ' + jsonSegur(marca) + ' -->\n';
  }

  // L’estat que porta un md de correcció descarregat. `ErrorCorreccio` si no en porta cap de vàlid.
  function llegeixCorreccio(text) {
    const marca = llegeixMarca(text, MARCA_CORRECCIO);
    if (!marca || marca.format !== FORMAT_CORRECCIO) falla('Aquest fitxer no és una correcció de les regles descarregada d’aquesta pàgina.');
    return validaEstat(marca.estat);
  }

  const api = {
    FORMAT_CANVI, FORMAT_CORRECCIO, MAXIM, ErrorCorreccio, operacions,
    buit, nomCanvi, numeroDe, dataLlegible, validaOp, validaEstat, aplica, resum, nomRegla, trobaRegla, trobaCondicio,
    escriuCanvi, llegeixCanvi, reconstrueix, magatzemServidor, magatzemPestanya, desa,
    documentCorreccio, md, mdCorreccio, llegeixCorreccio,
    set descriuNova(funcio) { descriuNova = funcio; },
    set validaNova(funcio) { validaNova = funcio; },
    resums, detalls,
  };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else arrel.CEDIAL_CORRECCIO = api;
})(typeof window === 'undefined' ? globalThis : window);
