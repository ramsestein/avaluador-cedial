/* La correcció de les regles en PDF (P-005), sense cap biblioteca.

   Escriu els mateixos blocs que el md (correccio.js, documentCorreccio) en un PDF 1.4 de pàgines A4, amb les
   lletres estàndard Helvetica i Helvetica-Bold, que qualsevol lector té i que no cal incrustar. El text va en la
   codificació WinAnsi: hi caben totes les lletres del català; un caràcter que no hi cap s’escriu «?». Les línies
   es parteixen per amplada amb les mètriques de Helvetica. Funciona al navegador (window.CEDIAL_PDF) i amb Node
   (module.exports). */
'use strict';
(function (arrel) {
  const AMPLE = 595.28;
  const ALT = 841.89;
  const MARGE = 56;
  const ESTILS = {
    titol: { lletra: 'F2', mida: 17, abans: 0, despres: 10 },
    apartat: { lletra: 'F2', mida: 13, abans: 12, despres: 4 },
    subapartat: { lletra: 'F2', mida: 11, abans: 8, despres: 2 },
    paragraf: { lletra: 'F1', mida: 10, abans: 2, despres: 4 },
    element: { lletra: 'F1', mida: 10, abans: 1, despres: 1 },
  };
  // Amplada de cada caràcter ASCII imprimible (32–126) de Helvetica, en mil·lèsimes de la mida de la lletra.
  const AMPLADES = [
    278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278, 333, 278, 278, 556, 556, 556, 556, 556, 556,
    556, 556, 556, 556, 278, 278, 584, 584, 584, 556, 1015, 667, 667, 722, 722, 667, 611, 778, 722, 278, 500, 667,
    556, 833, 722, 778, 667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 278, 278, 278, 469, 556, 333, 556,
    556, 500, 556, 556, 278, 556, 556, 222, 222, 500, 222, 833, 556, 556, 556, 556, 333, 500, 278, 556, 500, 722,
    500, 500, 500, 334, 260, 334, 584,
  ];
  // Els caràcters de WinAnsi entre 0x80 i 0x9F (la resta, de 0xA0 a 0xFF, són els de Latin-1).
  const WINANSI = {
    '€': 0x80, '‚': 0x82, 'ƒ': 0x83, '„': 0x84, '…': 0x85, '†': 0x86, '‡': 0x87, 'ˆ': 0x88, '‰': 0x89, 'Š': 0x8a,
    '‹': 0x8b, 'Œ': 0x8c, 'Ž': 0x8e, '‘': 0x91, '’': 0x92, '“': 0x93, '”': 0x94, '•': 0x95, '–': 0x96, '—': 0x97,
    '˜': 0x98, '™': 0x99, 'š': 0x9a, '›': 0x9b, 'œ': 0x9c, 'ž': 0x9e, 'Ÿ': 0x9f,
  };
  const ESPECIALS = { '’': 222, '‘': 222, '«': 556, '»': 556, '·': 278, '–': 556, '—': 1000, '…': 1000, '“': 333, '”': 333, '•': 350 };

  // El byte WinAnsi d’un caràcter, o «?» si no hi és.
  function byteDe(caracter) {
    const codi = caracter.codePointAt(0);
    if ((codi >= 32 && codi <= 126) || (codi >= 0xa0 && codi <= 0xff)) return codi;
    return WINANSI[caracter] || 63;
  }

  function amplada(caracter) {
    const codi = caracter.codePointAt(0);
    if (codi >= 32 && codi <= 126) return AMPLADES[codi - 32];
    if (ESPECIALS[caracter]) return ESPECIALS[caracter];
    // Una lletra amb accent fa el mateix que la seva lletra base.
    const base = caracter.normalize('NFD')[0];
    if (base !== caracter && base.codePointAt(0) <= 126) return amplada(base);
    return 556;
  }

  function mesura(text, mida, negreta) {
    let total = 0;
    for (const caracter of text) total += amplada(caracter);
    // Helvetica-Bold és una mica més ampla: n’hi ha prou amb un marge.
    return (total * mida * (negreta ? 1.07 : 1)) / 1000;
  }

  // Parteix el text en línies que caben en `ample` punts. Una paraula que no hi cap sola es talla.
  function parteix(text, ample, mida, negreta) {
    const linies = [];
    let actual = '';
    for (const paraula of String(text).split(/\s+/).filter(Boolean)) {
      const prova = actual ? actual + ' ' + paraula : paraula;
      if (mesura(prova, mida, negreta) <= ample) {
        actual = prova;
        continue;
      }
      if (actual) linies.push(actual);
      actual = paraula;
      while (mesura(actual, mida, negreta) > ample) {
        let tall = actual.length - 1;
        while (tall > 1 && mesura(actual.slice(0, tall), mida, negreta) > ample) tall--;
        linies.push(actual.slice(0, tall));
        actual = actual.slice(tall);
      }
    }
    if (actual || !linies.length) linies.push(actual);
    return linies;
  }

  // Una cadena literal de PDF, amb els bytes WinAnsi de cada caràcter.
  function cadena(text) {
    let sortida = '(';
    for (const caracter of text) {
      const byte = byteDe(caracter);
      sortida += byte === 0x28 || byte === 0x29 || byte === 0x5c ? '\\' + String.fromCharCode(byte) : String.fromCharCode(byte);
    }
    return sortida + ')';
  }

  // Les pàgines: per a cadascuna, les ordres de text que hi van.
  function compon(blocs) {
    const pagines = [[]];
    let y = ALT - MARGE;
    for (const bloc of blocs) {
      const estil = ESTILS[bloc.tipus] || ESTILS.paragraf;
      const sagnat = bloc.tipus === 'element' ? 12 + 14 * (bloc.nivell || 0) : 0;
      const interlineat = estil.mida * 1.35;
      const linies = parteix(bloc.text, AMPLE - 2 * MARGE - sagnat, estil.mida, estil.lletra === 'F2');
      y -= estil.abans;
      linies.forEach((linia, lloc) => {
        if (y - interlineat < MARGE) {
          pagines.push([]);
          y = ALT - MARGE;
        }
        y -= interlineat;
        const marca = bloc.tipus === 'element' && lloc === 0 ? '- ' : '';
        const x = MARGE + sagnat - (marca ? mesura(marca, estil.mida, false) : 0);
        pagines.at(-1).push('BT /' + estil.lletra + ' ' + estil.mida + ' Tf ' + x.toFixed(2) + ' ' + y.toFixed(2)
          + ' Td ' + cadena(marca + linia) + ' Tj ET');
      });
      y -= estil.despres;
    }
    return pagines;
  }

  // El PDF sencer, com a bytes. `titol` va a les propietats del document.
  function pdf(blocs, titol) {
    const pagines = compon(blocs);
    const objectes = [];
    const nou = cos => objectes.push(cos);
    nou('<< /Type /Catalog /Pages 2 0 R >>');
    nou('');
    nou('<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>');
    nou('<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>');
    nou('<< /Title ' + cadena(titol || 'Correcció de les regles') + ' /Producer (Avaluador CEDIAL) >>');
    const fills = [];
    pagines.forEach((ordres, lloc) => {
      const peu = 'BT /F1 8 Tf ' + MARGE + ' ' + (MARGE / 2).toFixed(2) + ' Td '
        + cadena('Pàgina ' + (lloc + 1) + ' de ' + pagines.length) + ' Tj ET';
      const contingut = [...ordres, peu].join('\n');
      nou('<< /Length ' + contingut.length + ' >>\nstream\n' + contingut + '\nendstream');
      const flux = objectes.length;
      nou('<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ' + AMPLE + ' ' + ALT + '] /Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents '
        + flux + ' 0 R >>');
      fills.push(objectes.length + ' 0 R');
    });
    objectes[1] = '<< /Type /Pages /Kids [' + fills.join(' ') + '] /Count ' + fills.length + ' >>';
    let sortida = '%PDF-1.4\n%\xe2\xe3\xcf\xd3\n';
    const llocs = [];
    objectes.forEach((cos, lloc) => {
      llocs.push(sortida.length);
      sortida += (lloc + 1) + ' 0 obj\n' + cos + '\nendobj\n';
    });
    const xref = sortida.length;
    sortida += 'xref\n0 ' + (objectes.length + 1) + '\n0000000000 65535 f \n'
      + llocs.map(lloc => String(lloc).padStart(10, '0') + ' 00000 n \n').join('')
      + 'trailer\n<< /Size ' + (objectes.length + 1) + ' /Root 1 0 R /Info 5 0 R >>\nstartxref\n' + xref + '\n%%EOF\n';
    const bytes = new Uint8Array(sortida.length);
    for (let lloc = 0; lloc < sortida.length; lloc++) bytes[lloc] = sortida.charCodeAt(lloc);
    return bytes;
  }

  const api = { pdf, parteix, mesura, byteDe };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else arrel.CEDIAL_PDF = api;
})(typeof window === 'undefined' ? globalThis : window);
