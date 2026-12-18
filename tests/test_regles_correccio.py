"""La correcció de les regles (P-005, T-026, ADR-011): el tic, els comentaris, l’historial i les descàrregues.

La persona revisora escriu el seu nom i, a cada regla, l’aprova amb un tic o hi deixa comentaris. Cada acció és un
canvi md de la sèrie (`regles/canvi-NNNN.md`) que diu qui, quan i què, i porta l’operació que el torna a aplicar.
La correcció és el que queda d’aplicar la sèrie en ordre: es pot recuperar un punt anterior, que és un canvi més, i
es descarrega en md (que es pot tornar a carregar) o en pdf, d’ara o d’un punt anterior.

El model (`regles/correccio.js`) i el pdf (`regles/pdf.js`) s’executen amb Node; la pàgina, amb el DOM mínim
(`tests/dom_minim.js`); i dues persones que desen alhora, contra el servidor de l’aplicació (`portal/serveix.py`).
"""

import base64
import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from servidor_de_prova import engega, lloc_de_prova

from portal import auditoria, construeix, serveix

ROOT = Path(__file__).resolve().parents[1]
DOM = ROOT / 'tests' / 'dom_minim.js'
PAGINA = 'regles/index.html'
NOM = 'Escriu el teu nom abans de desar cap canvi.'

# El que tenen en comú els programes de Node de les proves: el model, el pdf, el catàleg i una sèrie feta a mà.
PREAMBUL = r"""
const fs = require('fs');
const C = require('./regles/correccio.js');
const P = require('./regles/pdf.js');
const cataleg = JSON.parse(fs.readFileSync('regles/cataleg-regles.js', 'utf8').replace(/^[^=]*= /, '').trim().replace(/;$/, ''));
const DATA = minut => '2026-12-15T10:' + String(minut).padStart(2, '0') + ':00.000Z';
// La sèrie de [persona, operació]: cada canvi, escrit amb la correcció tal com era abans d’ell.
function serie(passos, canvis = {}) {
  for (const [persona, op] of passos) {
    const { estat, seguent } = C.reconstrueix(canvis, cataleg);
    canvis[C.nomCanvi(seguent)] = C.escriuCanvi({ n: seguent, data: DATA(seguent - 1), persona, op }, cataleg, estat);
  }
  return canvis;
}
const titol = id => C.trobaRegla(cataleg, id).regla.titol;
"""


def en_node(codi, **dades):
    """El que torna `codi` (el cos d’una funció asíncrona) executat amb Node, amb `DADES` a l’abast."""
    programa = (
        PREAMBUL
        + 'const DADES = '
        + json.dumps(dades)
        + ';\n(async () => {\n'
        + codi
        + '\n})().then(r => process.stdout.write(JSON.stringify(r === undefined ? null : r)),'
        + ' e => { process.stderr.write(String(e && e.stack || e)); process.exit(1); });\n'
    )
    acabat = subprocess.run(
        ['node', '-'],
        cwd=ROOT,
        input=programa,
        capture_output=True,
        text=True,
        encoding='utf-8',
        timeout=120,
    )
    if acabat.returncode:
        raise AssertionError('Node ha fallat:\n' + acabat.stderr)
    return json.loads(acabat.stdout)


def serie_js(canvis):
    return 'window.CEDIAL_CANVIS_REGLES = ' + json.dumps({'canvis': canvis, 'format': serveix.FORMAT_SERIE}) + ';\n'


def escrita(accions=(), fitxers=None, servidor=False):
    """La pàgina de regles després de les accions. Amb `servidor`, la del lloc amb motor (que carrega la sèrie)."""
    html = (ROOT / PAGINA).read_bytes()
    if servidor:
        html = construeix.amb_afegit(PAGINA, html)
    entrada = {
        'html': html.decode('utf-8'),
        'pagina': PAGINA,
        'arrel': str(ROOT),
        'publicats': construeix.PUBLICAT + construeix.MOTOR_PAGINA,
        'fitxers': {construeix.SERIE_REGLES: construeix.SENSE_SERIE, **(fitxers or {})},
        'accions': list(accions),
    }
    acabat = subprocess.run(
        ['node', str(DOM)],
        cwd=ROOT,
        input=json.dumps(entrada),
        capture_output=True,
        text=True,
        encoding='utf-8',
        timeout=180,
        check=True,
    )
    return json.loads(acabat.stdout)


def element(html, id_):
    """L’element amb aquest id, des de la seva etiqueta d’obertura fins a la de tancament que li correspon."""
    inici = re.search(r'<(\w+)[^>]* id="%s"' % re.escape(id_), html)
    if not inici:
        raise AssertionError('No hi ha cap element amb id="%s"' % id_)
    nom, profunditat = inici.group(1), 0
    if nom in BUITS:
        return html[inici.start() : html.index('>', inici.start()) + 1]
    for marca in re.finditer(r'<(/?)%s\b[^>]*>' % nom, html[inici.start() :]):
        profunditat += -1 if marca.group(1) else 1
        if not profunditat:
            return html[inici.start() : inici.start() + marca.end()]
    return html[inici.start() :]


BUITS = {'input', 'img', 'br', 'hr', 'meta', 'link'}


def text_de(html):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', html)).strip()


def amb_nom(*accions):
    return [{'escriu': '#persona', 'valor': 'Jurista A'}, *accions]


def textos_del_pdf(test, octets):
    """Comprova que és un PDF ben format i torna el text de cada línia i el nombre de pàgines."""
    test.assertTrue(octets.startswith(b'%PDF-1.4\n'))
    test.assertTrue(octets.endswith(b'%%EOF\n'))
    xref = int(re.search(rb'startxref\n(\d+)\n%%EOF\n$', octets).group(1))
    capcalera = re.match(rb'xref\n0 (\d+)\n', octets[xref:])
    test.assertIsNotNone(capcalera)
    total = int(capcalera.group(1))
    entrades = octets[xref + capcalera.end() :].split(b'\n')[:total]
    test.assertEqual(entrades[0], b'0000000000 65535 f ')
    for numero, entrada in enumerate(entrades[1:], start=1):
        test.assertTrue(octets[int(entrada[:10]) :].startswith(b'%d 0 obj\n' % numero), numero)
    for longitud, cos in re.findall(rb'<< /Length (\d+) >>\nstream\n(.*?)\nendstream', octets, re.S):
        test.assertEqual(int(longitud), len(cos))
    pagines = len(re.findall(rb'/Type /Page /Parent', octets))
    test.assertEqual(int(re.search(rb'/Type /Pages /Kids \[[^\]]*\] /Count (\d+)', octets).group(1)), pagines)
    linies = re.findall(rb'\(((?:\\.|[^\\)])*)\) Tj', octets)
    return [re.sub(rb'\\(.)', rb'\1', linia).decode('cp1252') for linia in linies], pagines


def en_winansi(text):
    """El text tal com el pot escriure el pdf: un caràcter que no hi cap és «?»."""
    return ''.join(c if c.encode('cp1252', errors='ignore') else '?' for c in text)


class CanvisTests(unittest.TestCase):
    """Cada acció de la persona revisora és un canvi md que diu qui, quan i què, i que es torna a aplicar."""

    def test_without_the_reviewer_s_name_nothing_is_saved(self):
        resultat = en_node(r"""
            const desats = [];
            const magatzem = { desa: async nom => { desats.push(nom); return 'desat'; }, llegeix: async () => null };
            const errors = [];
            for (const persona of ['', '   ', null, undefined]) {
              try {
                await C.desa({ magatzem, canvis: {}, persona, cataleg, ara: () => DATA(0),
                  vol: () => ({ tipus: 'aprova', regla: 'M05-R03', taula: '0.2.0' }) });
                errors.push('desat');
              } catch (error) {
                errors.push([error instanceof C.ErrorCorreccio, error.message]);
              }
            }
            return { desats, errors };
        """)
        self.assertEqual(resultat['desats'], [])
        self.assertEqual(resultat['errors'], [[True, NOM]] * 4)

    def test_approving_a_clause_writes_its_text_and_a_rule_the_table_only_names_writes_its_source(self):
        resultat = en_node(r"""
            return [['M16-R01', '0.4.0'], ['M19-R01', '1.0.13']].map(([regla, taula], lloc) => ({
              literal: C.trobaRegla(cataleg, regla).regla.literal,
              text: C.escriuCanvi({ n: lloc + 1, data: DATA(lloc), persona: 'Jurista A',
                                    op: C.validaOp({ tipus: 'aprova', regla, taula }) }, cataleg, C.buit()),
            }));
        """)
        clausula, m19 = resultat
        self.assertIn('- **Condició:** ' + clausula['literal']['condicio'] + '\n', clausula['text'])
        self.assertIn('- **Text de la clàusula:** ' + clausula['literal']['text'] + '\n', clausula['text'])
        self.assertNotIn('- **Condició:**', m19['text'])
        self.assertIn(
            '- **Font:** P-M19-001 — Revisió de software comercial amb IA — '
            'Abast comercial amb IA i exclusió de codi obert\n',
            m19['text'],
        )

    def test_approving_withdrawing_and_commenting_write_who_when_what_and_the_operation(self):
        resultat = en_node(r"""
            const ops = [
              { tipus: 'aprova', regla: 'M05-R03', taula: '0.2.0' },
              { tipus: 'treu-aprovacio', regla: 'M05-R03' },
              { tipus: 'comenta', regla: 'M07-G02', text: '  Cal citar l’article 52.\nI revisar-ho.  ' },
            ];
            return {
              titols: [titol('M05-R03'), titol('M07-G02')],
              literal: C.trobaRegla(cataleg, 'M05-R03').regla.literal,
              canvis: ops.map((op, lloc) => {
                const canvi = { n: lloc + 1, data: DATA(lloc), persona: 'Jurista A', op: C.validaOp(op) };
                const text = C.escriuCanvi(canvi, cataleg, C.buit());
                return { text, llegit: C.llegeixCanvi(C.nomCanvi(lloc + 1), text), canvi };
              }),
            };
        """)
        r03, g02 = resultat['titols']
        aprova, treu, comenta = (canvi['text'] for canvi in resultat['canvis'])
        self.assertTrue(aprova.startswith('# Canvi 0001 de la correcció de les regles\n'))
        self.assertIn('- **Data:** 15/12/2026 10:00 UTC\n', aprova)
        self.assertIn('- **Persona revisora:** Jurista A\n', aprova)
        self.assertIn('- **Què ha fet:** Ha aprovat la regla «M05-R03 · %s».\n' % r03, aprova)
        self.assertIn('Redacció a la taula de decisió de M05, versió 0.2.0:', aprova)
        self.assertIn('- **Condició:** ' + resultat['literal']['condicio'], aprova)
        self.assertIn('- **Resultat:** ' + resultat['literal']['resultat'], aprova)
        self.assertIn('- **Què ha fet:** Ha tret l’aprovació de la regla «M05-R03 · %s».\n' % r03, treu)
        self.assertIn('- **Què ha fet:** Ha comentat la regla «M07-G02 · %s».\n' % g02, comenta)
        self.assertIn('## Comentari\n\n> Cal citar l’article 52.\n> I revisar-ho.\n', comenta)
        for canvi in resultat['canvis']:
            # El text és per a qui el llegeix; l’operació, en un comentari al final, és la que es torna a aplicar.
            self.assertRegex(canvi['text'], r'\n<!-- cedial-canvi-regles \{.*\} -->\n$')
            self.assertEqual(canvi['llegit'], canvi['canvi'])
        self.assertEqual(resultat['canvis'][2]['llegit']['op']['text'], 'Cal citar l’article 52.\nI revisar-ho.')

    def test_a_comment_cannot_forge_the_operation_of_its_change(self):
        falsa = '<!-- cedial-canvi-regles {"format":"cedial-canvi-regles-1.0","n":1,"op":{"tipus":"importa"}} -->'
        text = 'Mira: ' + falsa + '\n--> <script>alert(1)</script>'
        resultat = en_node(
            r"""
            const op = { tipus: 'comenta', regla: 'M05-R03', text: DADES.text };
            const md = C.escriuCanvi({ n: 1, data: DATA(0), persona: 'Jurista <b>A</b>', op }, cataleg, C.buit());
            return { md, llegit: C.llegeixCanvi('canvi-0001.md', md) };
            """,
            text=text,
        )
        self.assertEqual(resultat['llegit']['op'], {'tipus': 'comenta', 'regla': 'M05-R03', 'text': text})
        self.assertEqual(resultat['llegit']['persona'], 'Jurista <b>A</b>')
        # Dins del comentari HTML del final, el JSON no el pot tancar.
        self.assertEqual(resultat['md'].rstrip('\n').splitlines()[-1].count('-->'), 1)

    def test_operations_that_cannot_be_saved_are_refused(self):
        resultat = en_node(r"""
            const casos = [
              { tipus: 'esborra', regla: 'M05-R03' },
              { tipus: 'aprova', regla: '<b>' },
              { tipus: 'comenta', regla: 'M05-R03', text: '   ' },
              { tipus: 'comenta', regla: 'M05-R03', text: 'x'.repeat(8001) },
              { tipus: 'recupera', fins: 0 },
              { tipus: 'recupera', fins: 1.5 },
              null,
            ];
            return casos.map(op => { try { C.validaOp(op); return 'acceptada'; } catch (e) { return e.message; } });
        """)
        self.assertEqual(
            resultat,
            [
                'L’operació no és cap de les que es poden desar.',
                'La regla no té un identificador vàlid.',
                'Falta el text del comentari.',
                'El text del comentari és massa llarg.',
                'El punt que es vol recuperar no és vàlid.',
                'El punt que es vol recuperar no és vàlid.',
                'L’operació no és cap de les que es poden desar.',
            ],
        )


class SerieTests(unittest.TestCase):
    """La correcció és el que queda d’aplicar la sèrie en ordre; res no s’esborra."""

    def test_the_correction_is_rebuilt_from_the_series_and_bad_changes_are_skipped_with_a_warning(self):
        resultat = en_node(r"""
            const canvis = serie([
              ['Jurista A', { tipus: 'aprova', regla: 'M05-R03', taula: '0.2.0' }],
              ['Jurista B', { tipus: 'comenta', regla: 'M05-R03', text: 'Hi estic d’acord.' }],
            ]);
            canvis['canvi-0003.md'] = '# Un canvi escrit a mà\n';
            canvis['canvi-0004.md'] = C.escriuCanvi(
              { n: 5, data: DATA(3), persona: 'Jurista B', op: { tipus: 'aprova', regla: 'M06-D08', taula: '0.2.0' } },
              cataleg, C.buit());
            canvis['canvi-0006.md'] = C.escriuCanvi(
              { n: 6, data: DATA(5), persona: 'Jurista A', op: { tipus: 'aprova', regla: 'M06-D08', taula: '0.2.0' } },
              cataleg, C.buit());
            canvis['canvi-0007.md'] = C.escriuCanvi(
              { n: 7, data: DATA(6), persona: 'Jurista B', op: { tipus: 'treu-aprovacio', regla: 'M05-R03' } },
              cataleg, C.buit());
            canvis['canvi-0008.md'] = C.escriuCanvi(
              { n: 8, data: DATA(7), persona: 'Jurista B', op: { tipus: 'recupera', fins: 8 } }, cataleg, C.buit());
            canvis['notes.md'] = 'No és de la sèrie.';
            const { estat, historial, avisos, seguent } = C.reconstrueix(canvis, cataleg);
            return { estat, avisos, seguent, historial: historial.map(c => [c.n, c.persona, c.fet]) };
        """)
        self.assertEqual(
            resultat['avisos'],
            [
                'El canvi 0003 no s’ha aplicat. No porta cap canvi que la pàgina sàpiga llegir.',
                'El canvi 0004 no s’ha aplicat. Diu que és el canvi 5, i no ho és.',
                'Falta el canvi 0005 de la sèrie.',
                'El canvi 0008 no s’ha aplicat. Només es pot recuperar un punt anterior al canvi.',
            ],
        )
        self.assertEqual([canvi[0] for canvi in resultat['historial']], [1, 2, 6, 7])
        self.assertEqual(resultat['seguent'], 9)
        r03 = resultat['estat']['regles']['M05-R03']
        self.assertIsNone(r03['aprovacio'])
        self.assertEqual(
            r03['comentaris'],
            [{'n': 2, 'persona': 'Jurista B', 'data': '2026-12-15T10:01:00.000Z', 'text': 'Hi estic d’acord.'}],
        )
        self.assertEqual(
            resultat['estat']['regles']['M06-D08']['aprovacio'],
            {'n': 6, 'persona': 'Jurista A', 'data': '2026-12-15T10:05:00.000Z', 'taula': '0.2.0'},
        )

    def test_if_someone_else_saved_that_number_first_the_change_goes_after_theirs(self):
        resultat = en_node(r"""
            // El servidor ja té el canvi 0001 d’una altra persona, que aquesta pàgina encara no ha vist.
            const servidor = serie([['Jurista B', { tipus: 'comenta', regla: 'M05-R03', text: 'Primer.' }]]);
            const intents = [];
            const magatzem = {
              desa: async (nom, text) => { intents.push(nom); if (nom in servidor) return 'conflicte'; servidor[nom] = text; return 'desat'; },
              llegeix: async nom => (nom in servidor ? servidor[nom] : null),
            };
            const comenta = await C.desa({ magatzem, canvis: {}, persona: 'Jurista A', cataleg, ara: () => DATA(9),
              vol: () => ({ tipus: 'comenta', regla: 'M05-R03', text: 'Segon.' }) });
            // Les dues aproven la mateixa regla: la segona veu que ja ho està i no desa res.
            const aprova = estat => (estat.regles['M06-D08'] && estat.regles['M06-D08'].aprovacio
              ? null : { tipus: 'aprova', regla: 'M06-D08', taula: '0.2.0' });
            const primera = await C.desa({ magatzem, canvis: comenta.canvis, persona: 'Jurista B', cataleg, ara: () => DATA(10), vol: aprova });
            const segona = await C.desa({ magatzem, canvis: comenta.canvis, persona: 'Jurista A', cataleg, ara: () => DATA(11), vol: aprova });
            return {
              intents, servidor: Object.keys(servidor),
              comenta: comenta.desat && comenta.desat.n, canvisDeLaPagina: Object.keys(comenta.canvis),
              primera: primera.desat && primera.desat.n, segona: segona.desat,
              comentaris: C.reconstrueix(servidor, cataleg).estat.regles['M05-R03'].comentaris.map(c => c.text),
            };
        """)
        self.assertEqual(resultat['comenta'], 2)
        self.assertEqual(resultat['canvisDeLaPagina'], ['canvi-0001.md', 'canvi-0002.md'])
        self.assertEqual(resultat['primera'], 3)
        self.assertIsNone(resultat['segona'])
        self.assertEqual(resultat['intents'], ['canvi-0001.md', 'canvi-0002.md', 'canvi-0003.md', 'canvi-0003.md'])
        self.assertEqual(resultat['servidor'], ['canvi-0001.md', 'canvi-0002.md', 'canvi-0003.md'])
        self.assertEqual(resultat['comentaris'], ['Primer.', 'Segon.'])

    def test_recovering_an_earlier_point_is_one_more_change_and_deletes_nothing(self):
        resultat = en_node(r"""
            const canvis = serie([
              ['Jurista A', { tipus: 'aprova', regla: 'M05-R03', taula: '0.2.0' }],
              ['Jurista A', { tipus: 'comenta', regla: 'M05-R03', text: 'Cal mirar-ho.' }],
              ['Jurista B', { tipus: 'aprova', regla: 'M06-D08', taula: '0.2.0' }],
              ['Jurista B', { tipus: 'recupera', fins: 1 }],
            ]);
            const { estat, historial, anteriors } = C.reconstrueix(canvis, cataleg);
            return { estat, despresDe1: anteriors[1], fets: historial.map(c => c.fet), noms: Object.keys(canvis) };
        """)
        self.assertEqual(resultat['estat'], resultat['despresDe1'])
        self.assertEqual(resultat['noms'], ['canvi-0001.md', 'canvi-0002.md', 'canvi-0003.md', 'canvi-0004.md'])
        self.assertEqual(resultat['fets'][3], 'Ha recuperat la correcció tal com era després del canvi 0001.')

    def test_in_the_tab_the_series_only_grows_too(self):
        resultat = en_node(r"""
            const dades = new Map();
            const emmagatzematge = { getItem: clau => dades.get(clau) ?? null, setItem: (clau, valor) => dades.set(clau, valor) };
            const pestanya = C.magatzemPestanya(emmagatzematge, 'cedial-correccio-regles');
            const respostes = [
              await pestanya.desa('canvi-0001.md', 'u'), await pestanya.desa('canvi-0001.md', 'altre'),
              await pestanya.desa('canvi-0003.md', 'tres'), await pestanya.desa('canvi-0002.md', 'dos'),
            ];
            return { respostes, tots: pestanya.tots(), llegit: await pestanya.llegeix('canvi-0002.md'),
              cap: await pestanya.llegeix('canvi-0009.md'), clau: [...dades.keys()] };
        """)
        self.assertEqual(resultat['respostes'], ['desat', 'conflicte', 'conflicte', 'desat'])
        self.assertEqual(resultat['tots'], {'canvi-0001.md': 'u', 'canvi-0002.md': 'dos'})
        self.assertEqual((resultat['llegit'], resultat['cap']), ('dos', None))
        self.assertEqual(resultat['clau'], ['cedial-correccio-regles'])


class ServidorTests(unittest.TestCase):
    """Dues persones que desen alhora al servidor de l’aplicació: cap canvi no es perd ni se sobreescriu."""

    def setUp(self):
        patch = mock.patch.object(serveix.Peticio, 'log_message', lambda *args: None)
        patch.start()
        self.addCleanup(patch.stop)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dades = Path(tmp.name) / 'dades'
        self.dades.mkdir()
        lloc = Path(tmp.name) / 'lloc'
        lloc.mkdir()
        self.servidor = engega(
            self.addCleanup,
            lloc_de_prova(lloc),
            magatzem=serveix.Magatzem(self.dades),
            auditoria=auditoria.Auditoria(self.dades),
        )

    def test_two_reviewers_with_the_same_old_series_both_keep_their_change(self):
        base = 'http://127.0.0.1:%d/dades/regles/' % self.servidor.server_address[1]
        resultat = en_node(
            r"""
            const magatzem = C.magatzemServidor(fetch, DADES.base);
            const vol = text => () => ({ tipus: 'comenta', regla: 'M05-R03', text });
            const a = await C.desa({ magatzem, canvis: {}, persona: 'Jurista A', cataleg, ara: () => DATA(0), vol: vol('De la A.') });
            const b = await C.desa({ magatzem, canvis: {}, persona: 'Jurista B', cataleg, ara: () => DATA(1), vol: vol('De la B.') });
            const serie = await (await fetch(DADES.base.replace(/regles\/$/, 'regles.js'))).text();
            const window = {};
            new Function('window', serie)(window);
            const { estat } = C.reconstrueix(window.CEDIAL_CANVIS_REGLES.canvis, cataleg);
            return { a: a.desat.n, b: b.desat.n, comentaris: estat.regles['M05-R03'].comentaris.map(c => [c.persona, c.text]) };
            """,
            base=base,
        )
        self.assertEqual((resultat['a'], resultat['b']), (1, 2))
        self.assertEqual(resultat['comentaris'], [['Jurista A', 'De la A.'], ['Jurista B', 'De la B.']])
        self.assertEqual(
            sorted(path.name for path in (self.dades / 'regles').iterdir()), ['canvi-0001.md', 'canvi-0002.md']
        )


class DescarregaTests(unittest.TestCase):
    """La correcció es descarrega en md (que es torna a carregar) i en pdf, d’ara o d’un punt anterior."""

    PASSOS = r"""
        const canvis = serie([
          ['Jurista A', { tipus: 'aprova', regla: 'M05-R03', taula: '0.2.0' }],
          ['Jurista B', { tipus: 'comenta', regla: 'M05-R03', text: 'Línia u (amb parèntesis) i \\ barra.\nLínia dos.' }],
          ['Jurista B', { tipus: 'aprova', regla: 'M06-D08', taula: '0.2.0' }],
        ]);
        const r = C.reconstrueix(canvis, cataleg);
        const ara = '2026-12-15T12:00:00.000Z';
        const dades = fins => ({ estat: r.anteriors[fins], historial: r.historial, cataleg, fins, ara });
    """

    def test_the_md_of_the_correction_says_what_was_reviewed_and_loads_back(self):
        resultat = en_node(
            self.PASSOS
            + r"""
            const md = C.mdCorreccio(dades(3));
            const errors = [];
            for (const text of ['# Una altra cosa\n', md.replace('"M05-R03"', '"<b>"')]) {
              try { C.llegeixCorreccio(text); errors.push('acceptat'); } catch (e) { errors.push(e.message); }
            }
            return { md, abans: C.mdCorreccio(dades(1)), carregat: C.llegeixCorreccio(md), estat: r.estat, errors,
              r03: titol('M05-R03'), d08: titol('M06-D08') };
            """
        )
        md = resultat['md']
        self.assertTrue(md.startswith('# Correcció de les regles del motor CEDIAL\n\nEstat després del canvi 0003. '))
        self.assertIn('Descarregada el 15/12/2026 12:00 UTC.', md)
        self.assertIn(
            '- Regles aprovades a la revisió: 2 de 106.\n- Condicions aprovades a la revisió: 0 de 10.\n'
            '- Comentaris: 1.\n',
            md,
        )
        self.assertIn('- Canvis desats: 3.', md)
        self.assertIn(
            '- M05-R03 · %s — aprovada per Jurista A el 15/12/2026 10:00 UTC (taula 0.2.0)\n' % resultat['r03'], md
        )
        self.assertIn('  - Jurista B, 15/12/2026 10:01 UTC: Línia u (amb parèntesis) i \\ barra.\n    Línia dos.\n', md)
        self.assertIn('- M06-D08 · %s — aprovada per Jurista B' % resultat['d08'], md)
        self.assertIn('pendent d’aprovació', md)
        self.assertIn('## Historial de canvis\n\n- 0001 · 15/12/2026 10:00 UTC · Jurista A · Ha aprovat la regla', md)
        self.assertEqual(resultat['carregat'], resultat['estat'])
        # D’un punt anterior: el que hi havia llavors, i l’historial fins llavors.
        abans = resultat['abans']
        self.assertIn('Estat després del canvi 0001.', abans)
        self.assertIn(
            '- Regles aprovades a la revisió: 1 de 106.\n- Condicions aprovades a la revisió: 0 de 10.\n'
            '- Comentaris: 0.\n',
            abans,
        )
        self.assertNotIn('- 0002 ·', abans)
        self.assertEqual(
            resultat['errors'],
            [
                'Aquest fitxer no és una correcció de les regles descarregada d’aquesta pàgina.',
                'La regla no té un identificador vàlid.',
            ],
        )

    def test_a_condition_is_approved_and_commented_by_its_name_and_the_correction_lists_the_conditions(self):
        resultat = en_node(r"""
            const canvis = serie([
              ['Jurista A', { tipus: 'aprova', regla: 'M19-A26-01', taula: '1.0.13' }],
              ['Jurista B', { tipus: 'comenta', regla: 'M19-A27-01', text: 'Cal dir qui la coordina.' }],
            ]);
            const r = C.reconstrueix(canvis, cataleg);
            const dades = { estat: r.estat, historial: r.historial, cataleg, fins: 2, ara: DATA(20) };
            const blocs = C.documentCorreccio(dades);
            return { aprova: canvis['canvi-0001.md'], fets: r.historial.map(canvi => canvi.fet), md: C.mdCorreccio(dades),
              pdf: Buffer.from(P.pdf(blocs, 'Correcció de les regles')).toString('base64'), blocs: blocs.map(b => b.text),
              trobada: C.trobaCondicio(cataleg, 'M19-A26-01'), regla: C.trobaCondicio(cataleg, 'M19-R01') };
        """)
        self.assertEqual(
            resultat['fets'],
            [
                'Ha aprovat la condició «M19-A26-01 · Article 26(1)».',
                'Ha comentat la condició «M19-A27-01 · Article 27».',
            ],
        )
        self.assertEqual(resultat['trobada']['modul'], 'M19')
        self.assertIsNone(resultat['regla'])
        text = resultat['trobada']['condicio']['text']
        self.assertIn(
            '## Condició aprovada\n\nA la taula de decisió de M19, versió 1.0.13:\n\n- **Text:** %s\n' % text,
            resultat['aprova'],
        )
        md = resultat['md']
        self.assertIn(
            '- Regles aprovades a la revisió: 0 de 106.\n- Condicions aprovades a la revisió: 1 de 10.\n'
            '- Comentaris: 1.\n',
            md,
        )
        self.assertIn(
            '## Condicions prospectives\n\n### M19 · Revisar el software comercial amb IA (taula 1.0.13)\n\n'
            '- M19-A04-01 · Article 4 — pendent d’aprovació\n'
            '- M19-A26-01 · Article 26(1) — aprovada per Jurista A el 15/12/2026 10:00 UTC (taula 1.0.13)\n',
            md,
        )
        self.assertIn(
            '- M19-A27-01 · Article 27 — pendent d’aprovació\n'
            '  - Jurista B, 15/12/2026 10:01 UTC: Cal dir qui la coordina.\n',
            md,
        )
        self.assertIn('- M19-INT-INV · Criteri intern — pendent d’aprovació\n', md)
        # Una condició no és una regla que ja no és a les taules.
        self.assertNotIn('ja no són a les taules', md)
        linies, _ = textos_del_pdf(self, base64.b64decode(resultat['pdf']))
        seguit = re.sub(r'\s+', '', ''.join(linies))
        for text in ['Condicions prospectives', 'M19-A26-01 · Article 26(1) — aprovada per Jurista A']:
            self.assertIn(re.sub(r'\s+', '', en_winansi(text)), seguit)

    def test_loading_a_downloaded_correction_is_one_more_change(self):
        resultat = en_node(
            self.PASSOS
            + r"""
            const md = C.mdCorreccio(dades(3));
            const nova = serie([['Jurista C', { tipus: 'importa', origen: 'correccio-regles-0003.md', estat: C.llegeixCorreccio(md) }]]);
            const { estat, historial } = C.reconstrueix(nova, cataleg);
            return { estat, esperat: r.estat, text: nova['canvi-0001.md'], fet: historial[0].fet };
            """
        )
        self.assertEqual(resultat['estat'], resultat['esperat'])
        self.assertEqual(resultat['fet'], 'Ha carregat una correcció descarregada («correccio-regles-0003.md»).')
        self.assertIn(
            'Substitueix la correcció que hi havia: 2 regles aprovades, 1 comentari i 0 regles noves.', resultat['text']
        )

    def test_the_pdf_is_a_valid_document_with_the_same_content(self):
        resultat = en_node(
            self.PASSOS
            + r"""
            const blocs = C.documentCorreccio(dades(3));
            const octets = P.pdf(blocs, 'Correcció de les regles');
            const ample = 595.28 - 2 * 56;
            const parts = P.parteix('Paraula ' + 'x'.repeat(400) + ' final', ample, 10, false);
            return { pdf: Buffer.from(octets).toString('base64'), blocs: blocs.map(b => b.text),
              parts, mides: parts.map(l => P.mesura(l, 10, false)), ample };
            """
        )
        linies, pagines = textos_del_pdf(self, base64.b64decode(resultat['pdf']))
        self.assertGreater(pagines, 1)
        self.assertEqual(linies[-1], 'Pàgina %d de %d' % (pagines, pagines))
        seguit = re.sub(r'\s+', '', ''.join(linies))
        for text in resultat['blocs']:
            self.assertIn(re.sub(r'\s+', '', en_winansi(text)), seguit)
        self.assertTrue(all(mida <= resultat['ample'] for mida in resultat['mides']))
        self.assertEqual(resultat['parts'][0], 'Paraula')
        # Una paraula que no cap sola en una línia es talla, i el que en queda continua amb la paraula següent.
        self.assertGreater(len(resultat['parts']), 2)
        self.assertEqual(''.join(resultat['parts']).replace(' ', ''), 'Paraula' + 'x' * 400 + 'final')


class PaginaTests(unittest.TestCase):
    """La pàgina: el nom, el tic i els comentaris de cada regla, l’historial i les descàrregues."""

    @classmethod
    def setUpClass(cls):
        cls.serie = en_node(r"""
            const canvis = serie([
              ['Jurista A', { tipus: 'aprova', regla: 'M05-R03', taula: '0.2.0' }],
              ['Jurista B', { tipus: 'comenta', regla: 'M05-R03', text: '<img src=x onerror=alert(1)> Revisar.' }],
              ['Jurista B', { tipus: 'aprova', regla: 'M06-D08', taula: '0.1.0' }],
            ]);
            canvis['canvi-0004.md'] = '# Un canvi escrit a mà\n';
            const r = C.reconstrueix(canvis, cataleg);
            return { canvis, md: C.mdCorreccio({ estat: r.estat, historial: r.historial, cataleg, fins: 4, ara: DATA(20) }) };
        """)

    def sense_errors(self, informe):
        self.assertEqual(informe['errors'], [])
        self.assertEqual(informe['mancances'], [])

    def test_each_rule_has_its_tick_and_comment_box_and_the_page_says_where_it_saves(self):
        informe = escrita()
        self.sense_errors(informe)
        html = informe['html']
        panell = element(html, 'correccio')
        self.assertNotIn(' hidden', panell.split('>', 1)[0])
        self.assertIn('<label for="persona">El teu nom</label>', panell)
        self.assertIn('es desa només en aquesta pestanya', text_de(element(html, 'on-es-desa')))
        self.assertIn('El teu nom queda escrit a cada canvi', text_de(panell))
        ids = re.findall(r'<details class="regla" id="regla-([^"]+)"', html)
        self.assertEqual(len(ids), 106)
        for id_ in ids:
            with self.subTest(regla=id_):
                self.assertIn('<input type="checkbox" id="aprova-%s">' % id_, html)
                self.assertIn(
                    '<label for="aprova-%s">Aprovo aquesta regla tal com és a la taula de decisió</label>' % id_, html
                )
                self.assertIn('<textarea id="comentari-%s"' % id_, html)
                self.assertIn('<button type="button" id="comenta-%s">Afegeix el comentari</button>' % id_, html)
        self.assertIn('0 de 106 regles aprovades', text_de(element(html, 'recompte-correccio')))
        # Les condicions de M19 també tenen el seu tic i els seus comentaris (P-007).
        condicions = re.findall(r'<details class="condicio" id="condicio-([^"]+)"', html)
        self.assertEqual(len(condicions), 10)
        for id_ in condicions:
            with self.subTest(condicio=id_):
                self.assertIn('<input type="checkbox" id="aprova-%s">' % id_, html)
                self.assertIn(
                    '<label for="aprova-%s">Aprovo aquesta condició tal com és a la taula de decisió</label>' % id_,
                    html,
                )
                self.assertIn('<textarea id="comentari-%s"' % id_, html)
                self.assertIn('<button type="button" id="comenta-%s">Afegeix el comentari</button>' % id_, html)
        self.assertIn('0 de 10 condicions aprovades', text_de(element(html, 'recompte-correccio')))

    def test_in_the_tab_the_reviewer_approves_and_comments_a_condition(self):
        informe = escrita(
            amb_nom(
                {'clic': '#aprova-M19-A26-01'},
                {'escriu': '#comentari-M19-A49-03', 'valor': 'Cal concretar el <b>termini</b>.'},
                {'clic': '#comenta-M19-A49-03'},
            )
        )
        self.sense_errors(informe)
        html = informe['html']
        self.assertIn('checked', element(html, 'aprova-M19-A26-01'))
        self.assertEqual(text_de(element(html, 'insignia-M19-A26-01')), 'Aprovada a la revisió')
        self.assertEqual(text_de(element(html, 'insignia-M19-A49-03')), 'Pendent d’aprovació')
        self.assertEqual(text_de(element(html, 'quants-M19-A49-03')), '1 comentari')
        self.assertIn('Cal concretar el &lt;b&gt;termini&lt;/b&gt;.', element(html, 'comentaris-M19-A49-03'))
        historial = text_de(element(html, 'llista-canvis'))
        self.assertIn('Ha aprovat la condició «M19-A26-01 · Article 26(1)»', historial)
        self.assertIn('Ha comentat la condició «M19-A49-03 · Article 49(3)»', historial)
        recompte = text_de(element(html, 'recompte-correccio'))
        self.assertIn('0 de 106 regles aprovades · 1 de 10 condicions aprovades · 1 comentari', recompte)

    def test_without_a_name_the_tick_saves_nothing(self):
        informe = escrita([{'clic': '#aprova-M05-R03'}])
        self.sense_errors(informe)
        html = informe['html']
        self.assertEqual(text_de(element(html, 'error-correccio')), NOM)
        self.assertNotIn('checked', element(html, 'aprova-M05-R03'))
        self.assertEqual(text_de(element(html, 'llista-canvis')), '')

    def test_in_the_tab_the_reviewer_approves_comments_and_withdraws(self):
        informe = escrita(
            amb_nom(
                {'clic': '#aprova-M05-R03'},
                {'escriu': '#comentari-M05-R03', 'valor': 'Cal <b>citar</b> la font.'},
                {'clic': '#comenta-M05-R03'},
                {'clic': '#aprova-M06-D08'},
                {'clic': '#aprova-M06-D08'},
            )
        )
        self.sense_errors(informe)
        html = informe['html']
        self.assertIn('checked', element(html, 'aprova-M05-R03'))
        self.assertNotIn('checked', element(html, 'aprova-M06-D08'))
        self.assertRegex(
            text_de(element(html, 'estat-M05-R03')), r'^Aprovada per Jurista A el \d\d/\d\d/\d{4} \d\d:\d\d UTC\.$'
        )
        self.assertEqual(text_de(element(html, 'insignia-M05-R03')), 'Aprovada a la revisió')
        self.assertEqual(text_de(element(html, 'insignia-M06-D08')), 'Pendent d’aprovació')
        comentaris = element(html, 'comentaris-M05-R03')
        self.assertIn('Cal &lt;b&gt;citar&lt;/b&gt; la font.', comentaris)
        self.assertIn('Jurista A', comentaris)
        self.assertEqual(text_de(element(html, 'comentari-M05-R03')), '')
        historial = text_de(element(html, 'llista-canvis'))
        for numero in ['0001', '0002', '0003', '0004']:
            self.assertIn(numero, historial)
        self.assertIn('Ha tret l’aprovació de la regla «M06-D08', historial)
        self.assertIn('1 de 106 regles aprovades', text_de(element(html, 'recompte-correccio')))
        self.assertIn('4 canvis desats', text_de(element(html, 'recompte-correccio')))

    def test_on_the_application_server_the_page_shows_the_series_and_saves_the_next_number_there(self):
        fitxers = {construeix.SERIE_REGLES: serie_js(self.serie['canvis'])}
        informe = escrita(amb_nom({'clic': '#aprova-M07-G02'}), fitxers, servidor=True)
        self.sense_errors(informe)
        html = informe['html']
        self.assertIn('al servidor de l’aplicació', text_de(element(html, 'on-es-desa')))
        self.assertIn('checked', element(html, 'aprova-M05-R03'))
        self.assertIn('&lt;img src=x onerror=alert(1)&gt; Revisar.', element(html, 'comentaris-M05-R03'))
        self.assertNotIn('<img src=x', html)
        self.assertIn('El canvi 0004 no s’ha aplicat.', text_de(element(html, 'avisos-correccio')))
        # La regla aprovada sobre una altra versió de la taula s’ha de tornar a revisar.
        self.assertEqual(text_de(element(html, 'insignia-M06-D08')), 'Cal tornar-la a revisar')
        self.assertIn('versió 0.1.0', text_de(element(html, 'estat-M06-D08')))
        # El DOM mínim no desa res: la pàgina ho prova amb el número següent i diu que no s’ha pogut.
        self.assertIn('petició PUT ../dades/regles/canvi-0005.md, sense resposta', informe['avisos'])
        self.assertEqual(text_de(element(html, 'error-correccio')), 'El servidor no ha desat el canvi (404).')
        self.assertNotIn('checked', element(html, 'aprova-M07-G02'))

    def test_served_by_another_server_the_page_saves_in_the_tab(self):
        informe = escrita(amb_nom({'clic': '#aprova-M05-R03'}), servidor=True)
        self.sense_errors(informe)
        self.assertIn('es desa només en aquesta pestanya', text_de(element(informe['html'], 'on-es-desa')))
        self.assertIn('checked', element(informe['html'], 'aprova-M05-R03'))
        self.assertFalse([avis for avis in informe['avisos'] if avis.startswith('petició PUT')])

    def test_the_history_opens_downloads_and_recovers_each_change(self):
        informe = escrita(
            amb_nom(
                {'clic': '#aprova-M05-R03'},
                {'escriu': '#comentari-M05-R03', 'valor': 'Primer comentari.'},
                {'clic': '#comenta-M05-R03'},
                {'clic': '#obre-0001'},
                {'clic': '#baixa-0001'},
                {'clic': '#md-0001'},
                {'clic': '#pdf-0001'},
                {'clic': '#recupera-0001'},
            )
        )
        self.sense_errors(informe)
        html = informe['html']
        self.assertTrue(text_de(element(html, 'text-canvi')).startswith('# Canvi 0001 de la correcció de les regles'))
        for nom in ['canvi-0001.md', 'correccio-regles-0001.md', 'correccio-regles-0001.pdf']:
            self.assertIn('descàrrega de ' + nom, informe['avisos'])
        self.assertTrue([avis for avis in informe['avisos'] if avis.startswith('confirm: ') and '0001' in avis])
        # Recuperar és un canvi més: el comentari ja no hi és, i l’historial el conserva.
        historial = text_de(element(html, 'llista-canvis'))
        self.assertIn('Ha recuperat la correcció tal com era després del canvi 0001.', historial)
        self.assertIn('Ha comentat la regla', historial)
        self.assertNotIn('Primer comentari.', element(html, 'comentaris-M05-R03'))
        self.assertIn('checked', element(html, 'aprova-M05-R03'))

    def test_the_whole_correction_downloads_now_in_md_and_pdf(self):
        informe = escrita([{'clic': '#baixa-md'}, {'clic': '#baixa-pdf'}])
        self.sense_errors(informe)
        self.assertIn('descàrrega de correccio-regles-0000.md', informe['avisos'])
        self.assertIn('descàrrega de correccio-regles-0000.pdf', informe['avisos'])

    def test_a_downloaded_correction_loads_back_as_a_change_and_another_file_is_refused(self):
        fitxers = {'proves/correccio-regles-0004.md': self.serie['md'], 'proves/altre.md': '# Notes\n'}
        informe = escrita(amb_nom({'fitxer': '#carrega', 'ruta': 'proves/correccio-regles-0004.md'}), fitxers)
        self.sense_errors(informe)
        html = informe['html']
        self.assertIn('checked', element(html, 'aprova-M05-R03'))
        self.assertIn(
            'Ha carregat una correcció descarregada («correccio-regles-0004.md»).',
            text_de(element(html, 'llista-canvis')),
        )
        informe = escrita(amb_nom({'fitxer': '#carrega', 'ruta': 'proves/altre.md'}), fitxers)
        self.sense_errors(informe)
        self.assertEqual(
            text_de(element(informe['html'], 'error-correccio')),
            'Aquest fitxer no és una correcció de les regles descarregada d’aquesta pàgina.',
        )
        self.assertEqual(text_de(element(informe['html'], 'llista-canvis')), '')

    def test_the_site_with_the_engine_loads_the_series_and_the_home_page_says_what_can_be_done(self):
        amb_motor = construeix.amb_afegit(PAGINA, (ROOT / PAGINA).read_bytes()).decode('utf-8')
        self.assertIn('<script src="../dades/regles.js"></script>', amb_motor)
        for rel in ['regles/correccio.js', 'regles/pdf.js', 'regles/revisio.js']:
            self.assertIn(rel, construeix.PUBLICAT)
        portada = (ROOT / construeix.PORTADA).read_text(encoding='utf-8')
        pas = portada.split('<h3>Revisió de les regles</h3>', 1)[1].split('</li>', 1)[0]
        for text in ['aprovar cada regla', 'comentar-la', 'descarregar la correcció en md o pdf']:
            self.assertIn(text, pas)


if __name__ == '__main__':
    unittest.main()


# --- T-027: les regles noves -------------------------------------------------------------------------------------

# Una regla nova completa: tres variables (una que parteix d’una pregunta del formulari) i dos nivells de grups.
REGLA_NOVA = r"""
const N = require('./regles/noves.js');
const regla = (canvis = {}) => ({
  id: 'NOVA-001', modul: 'M08', titol: 'Sistemes d’IA que fan triatge',
  text: 'Si el programari fa triatge de pacients amb IA, cal revisar si és d’alt risc.',
  variables: [
    { nom: 'usa-ia', pregunta: 'El producte fa servir un sistema d’IA?', tipus: 'si-no', qui: 'sollicitant',
      revisio: 'Contrastar-ho amb la fitxa tècnica.' },
    { nom: 'funcio', pregunta: 'Quina funció clínica fa?', tipus: 'opcions', opcions: ['Triatge', 'Diagnòstic', 'Altres'],
      qui: 'revisor', origen: 'M08-Q01' },
    { nom: 'pacients', pregunta: 'Quants pacients a l’any?', tipus: 'nombre', qui: 'sollicitant' },
  ],
  logica: { tipus: 'grup', mode: 'totes', condicions: [
    { tipus: 'condicio', variable: 'usa-ia', operador: 'es', valor: true },
    { tipus: 'grup', mode: 'alguna', condicions: [
      { tipus: 'condicio', variable: 'funcio', operador: 'es', valor: 'Triatge' },
      { tipus: 'condicio', variable: 'pacients', operador: 'mes-gran', valor: '1000' },
    ] },
  ] },
  resultat: 'Revisar la classificació d’alt risc a M11.', altrament: 'No s’aplica.',
  si_desconegut: 'Demanar la dada a la persona sol·licitant.', fonts: 'AI Act, article 6.',
  ...canvis,
});
const error = funcio => { try { funcio(); return 'acceptada'; } catch (e) { return e.message; } };
"""


class ReglesNovesTests(unittest.TestCase):
    """Una regla nova: mòdul, títol, text, variables, marc lògic i resultat. És una proposta: el motor no l’aplica."""

    def test_a_new_rule_needs_a_module_a_title_a_text_and_a_result_and_gets_the_next_identifier(self):
        resultat = en_node(
            REGLA_NOVA
            + r"""
            const estat = C.buit();
            const primera = N.seguentId(estat);
            estat.noves['NOVA-001'] = { retirada: false };
            estat.noves['NOVA-004'] = { retirada: true };
            return {
              primera, seguent: N.seguentId(estat), valida: N.valida(regla()),
              errors: [{ modul: '' }, { modul: 'M19' }, { titol: '  ' }, { text: '' }, { resultat: '' }, { id: 'NOVA-1' },
                { titol: 'x'.repeat(201) }].map(canvi => error(() => N.valida(regla(canvi)))),
              senseOpcionals: N.valida(regla({ altrament: '', si_desconegut: null, fonts: undefined, logica: null })),
            };
            """
        )
        self.assertEqual((resultat['primera'], resultat['seguent']), ('NOVA-001', 'NOVA-005'))
        self.assertEqual(
            resultat['errors'],
            [
                'Tria el mòdul de la regla nova.',
                'Tria el mòdul de la regla nova.',
                'Falta el títol de la regla.',
                'Falta el text de la regla.',
                'Falta el resultat de la regla, el que passa quan es compleix.',
                'La regla nova no té un identificador vàlid.',
                'El títol de la regla és massa llarg.',
            ],
        )
        self.assertEqual(resultat['valida']['logica']['condicions'][1]['condicions'][1]['valor'], 1000)
        sense = resultat['senseOpcionals']
        self.assertEqual(
            (sense['altrament'], sense['si_desconegut'], sense['fonts'], sense['logica']), ('', '', '', None)
        )

    def test_variables_have_a_unique_name_a_question_a_type_and_their_options(self):
        resultat = en_node(
            REGLA_NOVA
            + r"""
            const amb = (lloc, canvi) => regla({ variables: regla().variables.map((una, i) => (i === lloc ? { ...una, ...canvi } : una)) });
            return {
              errors: [
                amb(1, { nom: 'usa-ia' }), amb(0, { nom: 'Usa IA' }), amb(0, { pregunta: '' }), amb(0, { tipus: 'data' }),
                amb(1, { opcions: ['Triatge'] }), amb(1, { opcions: ['Triatge', 'Triatge '] }), amb(1, { opcions: ['Triatge', ''] }),
                amb(0, { qui: 'jurista' }), amb(1, { origen: '<b>' }),
              ].map(una => error(() => N.valida(una))),
              valida: N.valida(amb(0, { opcions: ['sobra'] })).variables,
            };
            """
        )
        self.assertEqual(
            resultat['errors'],
            [
                'Hi ha dues variables que es diuen «usa-ia».',
                'El nom de la variable «Usa IA» només pot tenir lletres minúscules sense accents, xifres i guionets, i ha '
                'de començar per una lletra.',
                'Falta la pregunta de la variable «usa-ia».',
                'Tria de quin tipus és la variable «usa-ia».',
                'La variable «funcio» és d’opcions i necessita almenys dues opcions diferents, cadascuna amb text.',
                'La variable «funcio» és d’opcions i necessita almenys dues opcions diferents, cadascuna amb text.',
                'La variable «funcio» és d’opcions i necessita almenys dues opcions diferents, cadascuna amb text.',
                'Tria qui respon la pregunta de la variable «usa-ia».',
                'La pregunta d’origen de «funcio» no és vàlida.',
            ],
        )
        usa_ia, funcio, _ = resultat['valida']
        # Una variable que no és d’opcions no en guarda cap; la que parteix d’una pregunta en guarda l’origen.
        self.assertEqual(
            (usa_ia['opcions'], usa_ia['origen'], usa_ia['revisio']), ([], None, 'Contrastar-ho amb la fitxa tècnica.')
        )
        self.assertEqual(
            (funcio['opcions'], funcio['origen'], funcio['revisio']),
            (['Triatge', 'Diagnòstic', 'Altres'], 'M08-Q01', ''),
        )

    def test_the_logic_uses_only_the_rule_s_variables_with_operators_and_values_of_their_type_and_three_levels(self):
        resultat = en_node(
            REGLA_NOVA
            + r"""
            const c = (variable, operador, valor) => ({ tipus: 'condicio', variable, operador, valor });
            const g = (...condicions) => ({ tipus: 'grup', mode: 'totes', condicions });
            const amb = logica => regla({ logica });
            return {
              errors: [
                g(c('edat', 'es', 3)), g(c('usa-ia', 'mes-gran', 3)), g(c('usa-ia', 'es', 'sí')),
                g(c('funcio', 'es', 'Cirurgia')), g(c('pacients', 'es', 'molts')), g(c('funcio', 'conte', 'Tri')), g(),
                g(g(g(g(c('usa-ia', 'es', true))))), { tipus: 'grup', mode: 'cap', condicions: [c('usa-ia', 'es', true)] },
              ].map(logica => error(() => N.valida(amb(logica)))),
              tresNivells: error(() => N.valida(amb(g(g(g(c('usa-ia', 'desconegut', 'x'))))))),
              desconegut: N.valida(amb(g(c('pacients', 'desconegut', 'x')))).logica.condicions[0],
            };
            """
        )
        self.assertEqual(
            resultat['errors'],
            [
                'Una condició fa servir «edat», que no és cap variable de la regla.',
                '«és més gran que» no es pot fer servir amb «usa-ia», que és sí o no.',
                'Tria si la condició de «usa-ia» és sí o no.',
                'Tria una de les opcions de «funcio» a la condició.',
                'La condició de «pacients» necessita un nombre.',
                '«conté» no es pot fer servir amb «funcio», que és una de diverses opcions.',
                'Un grup del marc lògic no té cap condició.',
                'El marc lògic té com a molt 3 nivells de grups.',
                'Un grup del marc lògic no té el format esperat.',
            ],
        )
        self.assertEqual(resultat['tresNivells'], 'acceptada')
        self.assertEqual(
            resultat['desconegut'],
            {'tipus': 'condicio', 'variable': 'pacients', 'operador': 'desconegut', 'valor': None},
        )

    def test_the_rule_reads_in_words(self):
        resultat = en_node(REGLA_NOVA + 'return N.llegeix(N.valida(regla())).map(b => [b.tipus, b.nivell, b.text]);')
        self.assertEqual(
            resultat,
            [
                ['paragraf', 0, 'Si el programari fa triatge de pacients amb IA, cal revisar si és d’alt risc.'],
                ['paragraf', 0, 'Variables d’entrada:'],
                [
                    'element',
                    0,
                    '«usa-ia»: El producte fa servir un sistema d’IA? (sí o no; la respon la persona sol·licitant). '
                    'Què s’ha de revisar: Contrastar-ho amb la fitxa tècnica.',
                ],
                [
                    'element',
                    0,
                    '«funcio»: Quina funció clínica fa? (una de diverses opcions: «Triatge», «Diagnòstic», «Altres»; la '
                    'respon la persona revisora; parteix de la pregunta M08-Q01).',
                ],
                ['element', 0, '«pacients»: Quants pacients a l’any? (un nombre; la respon la persona sol·licitant).'],
                ['paragraf', 0, 'Quan s’aplica. Es compleixen totes aquestes condicions:'],
                ['element', 0, '«usa-ia» és sí'],
                ['element', 0, 'Alguna d’aquestes:'],
                ['element', 1, '«funcio» és «Triatge»'],
                ['element', 1, '«pacients» és més gran que 1000'],
                ['paragraf', 0, 'Llavors: Revisar la classificació d’alt risc a M11.'],
                ['paragraf', 0, 'Si no es compleix: No s’aplica.'],
                ['paragraf', 0, 'Si falta una dada: Demanar la dada a la persona sol·licitant.'],
                ['paragraf', 0, 'Fonts: AI Act, article 6.'],
            ],
        )

    def test_proposing_editing_and_withdrawing_write_the_whole_rule_and_it_is_reviewed_like_the_others(self):
        resultat = en_node(
            REGLA_NOVA
            + r"""
            const canvis = serie([
              ['Jurista A', { tipus: 'nova-regla', regla: regla() }],
              ['Jurista B', { tipus: 'aprova', regla: 'NOVA-001', taula: null }],
              ['Jurista B', { tipus: 'comenta', regla: 'NOVA-001', text: 'Falta el cas de l’urgència.' }],
              ['Jurista A', { tipus: 'edita-regla', regla: regla({ titol: 'IA de triatge' }) }],
              ['Jurista A', { tipus: 'retira-regla', regla: 'NOVA-001' }],
              ['Jurista A', { tipus: 'edita-regla', regla: regla() }],
              ['Jurista A', { tipus: 'nova-regla', regla: regla() }],
            ]);
            const r = C.reconstrueix(canvis, cataleg);
            return {
              textos: Object.values(canvis), avisos: r.avisos, nova: r.estat.noves['NOVA-001'], revisio: r.estat.regles['NOVA-001'],
              fets: r.historial.map(c => c.fet),
              md: C.mdCorreccio({ estat: r.estat, historial: r.historial, cataleg, fins: 7, ara: DATA(30) }),
              carregat: C.llegeixCorreccio(C.mdCorreccio({ estat: r.estat, historial: r.historial, cataleg, fins: 7, ara: DATA(30) })),
              estat: r.estat,
            };
            """
        )
        proposta, _, _, edicio, retirada = resultat['textos'][:5]
        self.assertIn(
            '- **Què ha fet:** Ha proposat la regla nova «NOVA-001 · Sistemes d’IA que fan triatge».', proposta
        )
        self.assertIn('## Regla proposada\n\nMòdul: M08.\n\nSi el programari fa triatge', proposta)
        self.assertIn('- «usa-ia»: El producte fa servir un sistema d’IA?', proposta)
        self.assertIn(
            'Quan s’aplica. Es compleixen totes aquestes condicions:\n\n- «usa-ia» és sí\n- Alguna d’aquestes:\n'
            '  - «funcio» és «Triatge»\n  - «pacients» és més gran que 1000\n',
            proposta,
        )
        self.assertIn('Llavors: Revisar la classificació d’alt risc a M11.', proposta)
        self.assertIn('Ha editat la regla nova «NOVA-001 · IA de triatge».', edicio)
        self.assertIn('La regla estava aprovada: l’aprovació era de la redacció anterior i es treu.', edicio)
        self.assertIn('Ha retirat la regla nova «NOVA-001 · IA de triatge».', retirada)
        self.assertEqual(
            resultat['avisos'],
            [
                'El canvi 0006 no s’ha aplicat. La regla nova NOVA-001 està retirada: no es pot editar.',
                'El canvi 0007 no s’ha aplicat. Ja hi ha una regla nova amb l’identificador NOVA-001.',
            ],
        )
        nova = resultat['nova']
        self.assertEqual((nova['titol'], nova['retirada']), ('IA de triatge', True))
        self.assertEqual(
            (nova['proposada']['persona'], nova['editada']['persona'], nova['editada']['n']),
            ('Jurista A', 'Jurista A', 4),
        )
        self.assertIsNone(resultat['revisio']['aprovacio'])
        self.assertEqual([c['text'] for c in resultat['revisio']['comentaris']], ['Falta el cas de l’urgència.'])
        self.assertIn('Ha aprovat la regla «NOVA-001 · Sistemes d’IA que fan triatge».', resultat['fets'][1])
        md = resultat['md']
        self.assertIn('- Regles noves proposades: 0.', md)
        self.assertIn('## Regles noves proposades\n\n### NOVA-001 · IA de triatge (M08) — retirada\n', md)
        self.assertIn(
            'Proposada per Jurista A el 15/12/2026 10:00 UTC; editada per Jurista A el 15/12/2026 10:03 UTC.', md
        )
        self.assertIn('  - «funcio» és «Triatge»', md)
        self.assertIn(
            '- Revisió — pendent d’aprovació\n  - Jurista B, 15/12/2026 10:02 UTC: Falta el cas de l’urgència.', md
        )
        self.assertEqual(resultat['carregat'], resultat['estat'])

    def test_a_downloaded_correction_with_a_broken_new_rule_is_refused(self):
        resultat = en_node(
            REGLA_NOVA
            + r"""
            const canvis = serie([['Jurista A', { tipus: 'nova-regla', regla: regla() }]]);
            const r = C.reconstrueix(canvis, cataleg);
            const md = C.mdCorreccio({ estat: r.estat, historial: r.historial, cataleg, fins: 1, ara: DATA(9) });
            return error(() => C.llegeixCorreccio(md.replace('"usa-ia","pregunta"', '"usa ia","pregunta"')));
            """
        )
        self.assertTrue(resultat.startswith('El nom de la variable «usa ia»'), resultat)


def omple_regla_nova(*final):
    """Les accions per proposar, des de la pàgina, la regla de `REGLA_NOVA` (sense la variable de nombre)."""
    return amb_nom(
        {'clic': '#nova'},
        {'escriu': '#nova-modul', 'valor': 'M08'},
        {'escriu': '#nova-titol', 'valor': 'Sistemes d’IA que fan triatge'},
        {'escriu': '#nova-text', 'valor': 'Si el programari fa triatge amb IA, cal revisar si és d’alt risc.'},
        {'clic': '#afegeix-variable'},
        {'escriu': '#variable-0-nom', 'valor': 'usa-ia'},
        {'escriu': '#variable-0-pregunta', 'valor': 'El producte fa servir un sistema d’IA?'},
        {'escriu': '#pregunta-existent', 'valor': 'M08-Q03'},
        {'clic': '#afegeix-de-pregunta'},
        {'escriu': '#variable-1-tipus', 'valor': 'opcions'},
        {'escriu': '#variable-1-opcions', 'valor': 'Sí, del tot\nNomés en part\nNo'},
        {'clic': '#afegeix-condicio-g'},
        {'clic': '#afegeix-grup-g'},
        {'escriu': '#mode-g-1', 'valor': 'alguna'},
        {'clic': '#afegeix-condicio-g-1'},
        {'escriu': '#variable-g-1-0', 'valor': 'm08-q03'},
        {'escriu': '#valor-g-1-0', 'valor': 'Només en part'},
        {'clic': '#afegeix-grup-g-1'},
        {'clic': '#afegeix-condicio-g-1-1'},
        {'escriu': '#operador-g-1-1-0', 'valor': 'desconegut'},
        {'escriu': '#nova-resultat', 'valor': 'Revisar la classificació <b>d’alt risc</b> a M11.'},
        *final,
    )


class EditorTests(unittest.TestCase):
    """La pàgina: l’editor de regles noves dibuixa el marc lògic en blocs i el llegeix en paraules."""

    def test_the_editor_draws_the_logic_in_blocks_and_reads_it_in_words(self):
        informe = escrita(omple_regla_nova())
        self.assertEqual(informe['errors'], [])
        html = informe['html']
        logica = element(html, 'grup-g')
        # Els grups es dibuixen un dins de l’altre, cadascun amb el seu «totes» o «alguna» i les seves condicions.
        self.assertIn('id="grup-g-1"', logica)
        self.assertIn('id="grup-g-1-1"', element(html, 'grup-g-1'))
        self.assertIn('for="mode-g"', logica)
        self.assertIn('id="afegeix-grup-g-1"', logica)
        # El tercer nivell ja no pot tenir més grups.
        self.assertNotIn('id="afegeix-grup-g-1-1"', logica)
        self.assertIn('id="afegeix-condicio-g-1-1"', logica)
        lectura = text_de(element(html, 'lectura'))
        for text in [
            'Quan s’aplica. Es compleixen totes aquestes condicions:',
            '«usa-ia» és sí',
            'Alguna d’aquestes:',
            '«m08-q03» és «Només en part»',
            'Totes aquestes:',
            '«usa-ia» no se sap',
            'parteix de la pregunta M08-Q03',
            'El component avaluat és un sistema basat en màquina',
            'Llavors: Revisar la classificació &lt;b&gt;d’alt risc&lt;/b&gt; a M11.',
        ]:
            self.assertIn(text, lectura)
        self.assertEqual(text_de(element(html, 'llista-canvis')), '')

    def test_saving_the_rule_writes_a_change_and_the_rule_is_reviewed_like_the_others(self):
        informe = escrita(
            omple_regla_nova(
                {'clic': '#desa-nova'},
                {'clic': '#aprova-NOVA-001'},
                {'escriu': '#comentari-NOVA-001', 'valor': 'Hi estic d’acord.'},
                {'clic': '#comenta-NOVA-001'},
            )
        )
        self.assertEqual(informe['errors'], [])
        html = informe['html']
        self.assertIn(' hidden', element(html, 'editor').split('>', 1)[0])
        regla = element(html, 'regla-NOVA-001')
        self.assertIn('Sistemes d’IA que fan triatge', regla)
        self.assertIn('«m08-q03» és «Només en part»', text_de(regla))
        self.assertIn('Proposada per Jurista A', text_de(regla))
        self.assertIn('checked', element(html, 'aprova-NOVA-001'))
        # Una regla nova no té taula: el que s’aprova és la seva redacció.
        self.assertIn('<label for="aprova-NOVA-001">Aprovo aquesta regla nova tal com està redactada</label>', regla)
        self.assertIn('Hi estic d’acord.', element(html, 'comentaris-NOVA-001'))
        historial = text_de(element(html, 'llista-canvis'))
        self.assertIn('Ha proposat la regla nova «NOVA-001 · Sistemes d’IA que fan triatge».', historial)
        self.assertIn('Ha aprovat la regla «NOVA-001', historial)
        self.assertIn('1 regla nova', text_de(element(html, 'recompte-correccio')))

    def test_a_rule_that_is_not_complete_is_not_saved_and_the_editor_says_why(self):
        informe = escrita(amb_nom({'clic': '#nova'}, {'escriu': '#nova-modul', 'valor': 'M08'}, {'clic': '#desa-nova'}))
        self.assertEqual(informe['errors'], [])
        self.assertEqual(text_de(element(informe['html'], 'error-editor')), 'Falta el títol de la regla.')
        self.assertEqual(text_de(element(informe['html'], 'llista-canvis')), '')
        # Sense nom, tampoc: el diu l’editor, que és on es mira.
        informe = escrita(omple_regla_nova({'escriu': '#persona', 'valor': ''}, {'clic': '#desa-nova'}))
        self.assertEqual(text_de(element(informe['html'], 'error-editor')), NOM)

    def test_the_rule_is_edited_and_withdrawn_from_the_page(self):
        informe = escrita(
            omple_regla_nova(
                {'clic': '#desa-nova'},
                {'clic': '#aprova-NOVA-001'},
                {'clic': '#edita-NOVA-001'},
                {'escriu': '#nova-titol', 'valor': 'IA de triatge'},
                {'clic': '#treu-g-1'},
                {'clic': '#desa-nova'},
                {'clic': '#retira-NOVA-001'},
            )
        )
        self.assertEqual(informe['errors'], [])
        html = informe['html']
        regla = element(html, 'regla-NOVA-001')
        self.assertIn('IA de triatge', regla)
        self.assertIn('Retirada', text_de(regla))
        self.assertNotIn('Alguna d’aquestes', text_de(regla))
        self.assertNotIn('id="edita-NOVA-001"', regla)
        self.assertNotIn('checked', element(html, 'aprova-NOVA-001'))
        historial = text_de(element(html, 'llista-canvis'))
        self.assertIn('Ha editat la regla nova «NOVA-001 · IA de triatge».', historial)
        self.assertIn('Ha retirat la regla nova «NOVA-001 · IA de triatge».', historial)
        self.assertTrue([avis for avis in informe['avisos'] if avis.startswith('confirm: ') and 'NOVA-001' in avis])

    def test_the_site_publishes_the_editor_and_the_home_page_says_new_rules_can_be_proposed(self):
        for rel in ['regles/noves.js', 'regles/editor.js']:
            self.assertIn(rel, construeix.PUBLICAT)
        portada = (ROOT / construeix.PORTADA).read_text(encoding='utf-8')
        pas = portada.split('<h3>Revisió de les regles</h3>', 1)[1].split('</li>', 1)[0]
        self.assertIn('proposar-ne de noves amb el seu marc lògic', pas)
