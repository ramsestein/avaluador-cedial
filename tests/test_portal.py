"""El lloc sense motor només publica la llista tancada de fitxers i una demostració calculada pel motor.

L’aplicació completa (amb el motor al navegador) es comprova a tests/test_motor_navegador.py i
tests/test_expedient_navegador.py.
"""

import json
import re
import subprocess
import tempfile
import unittest
import zlib
from pathlib import Path

from portal import construeix, expedient_demo

ROOT = Path(__file__).resolve().parents[1]
MODULS = ['M%02d' % n for n in range(19)]
# Estat i conclusió de cada mòdul de l’expedient sintètic: un canvi aquí és un canvi de comportament del motor.
ESPERAT = {
    'M00': ('resolt', 'context_fixat'),
    'M01': ('resolt', 'expedient_delimitat'),
    'M02': ('resolt', 'fets_validats'),
    'M03': ('resolt', 'dimensions_reutilitzables'),
    'M04': ('resolt', 'rols_revisats'),
    'M05': ('resolt', 'mdsw_propi'),
    'M06': ('resolt', 'IIa'),
    'M07': ('resolt', 'ordinaria'),
    'M08': ('sistema_ia', 'sistema_ia'),
    'M09': ('resolt', 'dins_ambit'),
    'M10': ('resolt', 'sense_indici_identificat'),
    'M11': ('resolt', 'alt_risc_via_producte'),
    'M12': ('resolt', 'no_alt_risc_via_us'),
    'M13': ('resolt', 'sense_disparador'),
    'M14': ('pendent_informacio', 'pendent/revisió'),
    'M15': ('pendent_informacio', 'pendent/revisió'),
    'M16': ('pendent_informacio', 'pendent/revisió'),
    'M17': ('pendent_informacio', 'pendent/revisió'),
    'M18': ('seguiment_actiu', 'seguiment_actiu'),
}

NODE = r'''
const fs=require('fs'),vm=require('vm');
const site=process.argv[1],evil=process.argv[2];
const elements={};
const element=()=>({hidden:true,innerHTML:'',textContent:'',dataset:{},addEventListener:()=>{},querySelectorAll:()=>[],
  getBoundingClientRect:()=>({top:0}),scrollIntoView:()=>{},setAttribute:()=>{}});
global.window={addEventListener:()=>{},innerHeight:800};
global.document={getElementById:id=>elements[id]||(elements[id]=element())};
global.location={hash:'#M07'};global.history={replaceState:()=>{}};
vm.runInThisContext(fs.readFileSync(site+'/demo/dades.js','utf8'));
vm.runInThisContext(fs.readFileSync(site+'/demo/index.html','utf8').match(/<script>\r?\n([\s\S]*?)\r?\n<\/script>/)[1]);
const visor=window.CEDIAL_DEMO_VISOR;
const hostile={modul:evil,titol:evil,grup:evil,descripcio:evil,nota:evil,estat:evil,conclusio:evil,regim:evil,
  informe:'# '+evil+'\n\n- '+evil+'\n\n| '+evil+' | `'+evil+'` |\n|---|---|\n| **'+evil+'** | x |\n\n'+evil};
process.stdout.write(JSON.stringify({buttons:(elements.nav.innerHTML.match(/<button /g)||[]).length,
  shown:elements.detail.innerHTML.slice(0,400),contentHidden:elements.content.hidden,missingHidden:document.getElementById('missing').hidden,
  hostile:visor.detail(hostile,hostile,hostile),
  markdown:visor.markdown('# Títol\n\nText amb **negreta**, `codi` i 1 &lt; 2.\n\n- un\n- dos\n\n| a | b |\n|---|---|\n| 1 | x \\| y |')}));
'''


def files(folder):
    return sorted(path.relative_to(folder).as_posix() for path in folder.rglob('*') if path.is_file())


def colors_del_png(octets):
    """Amplada, alçada i píxels (r, g, b, a) d’un PNG RGBA de 8 bits sense entrellaçar, amb els cinc filtres."""
    assert octets[:8] == b'\x89PNG\r\n\x1a\n'
    pos, idat = 8, b''
    while pos < len(octets):
        mida = int.from_bytes(octets[pos : pos + 4], 'big')
        tipus, dades = octets[pos + 4 : pos + 8], octets[pos + 8 : pos + 8 + mida]
        if tipus == b'IHDR':
            amplada, alcada = int.from_bytes(dades[:4], 'big'), int.from_bytes(dades[4:8], 'big')
            assert dades[8:13] == bytes([8, 6, 0, 0, 0]), 'RGBA de 8 bits'
        elif tipus == b'IDAT':
            idat += dades
        pos += 12 + mida
    cru, fila, anterior, pixels = zlib.decompress(idat), amplada * 4, bytearray(amplada * 4), []
    for y in range(alcada):
        filtre, linia = cru[y * (fila + 1)], bytearray(cru[y * (fila + 1) + 1 : (y + 1) * (fila + 1)])
        for i in range(fila):
            a, b = (linia[i - 4] if i >= 4 else 0), anterior[i]
            c = anterior[i - 4] if i >= 4 else 0
            p = a + b - c
            prediccio = [0, a, b, (a + b) // 2, min((a, b, c), key=lambda v: abs(p - v))][filtre]
            linia[i] = (linia[i] + prediccio) & 255
        pixels += [tuple(linia[i : i + 4]) for i in range(0, fila, 4)]
        anterior = linia
    return amplada, alcada, pixels


def barra_identitat(text, rel):
    """Què li falta a una pàgina per portar la barra d’identitat: el logotip, una sola vegada, amb l’estat de les regles."""
    prefix = '' if rel == 'index.html' else '../'
    # El logotip del Clínic no apareix mai sense l’avís que les regles no estan aprovades.
    barra = re.search(
        r'<div class="clinic-barra" id="clinic-barra">\s*<a class="clinic-marca" href="'
        + re.escape(prefix)
        + r'index\.html">'
        r'<img src="'
        + re.escape(prefix)
        + r'marca/clinic-barcelona\.png" width="105" height="40" alt="Clínic Barcelona">'
        r'<span>Avaluador CEDIAL</span></a>\s*<span class="clinic-estat">Regles pendents d’aprovació</span>\s*</div>',
        text,
    )
    falta = [] if barra else ['barra']
    if text.count('marca/clinic-barcelona.png') != 1:
        falta.append('un sol logotip')
    if '<body>\n  <div class="clinic-barra"' not in text.replace('\r\n', '\n'):
        falta.append('a dalt de tot')
    return falta


class PortalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.site = Path(cls.tmp.name) / 'lloc'
        cls.published = construeix.construeix(cls.site, versio='prova', motor=False)
        cls.dades = json.loads(
            (cls.site / 'demo/dades.js')
            .read_text(encoding='utf-8')
            .split('window.CEDIAL_DEMO = ', 1)[1]
            .rstrip()
            .rstrip(';')
        )

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_site_contains_only_the_allowlist_and_the_generated_demo(self):
        demo = {'demo/dades.js'} | {
            'demo/%s/%s' % (modul, name) for modul in MODULS for name in ['entrada.json', 'resultat.json', 'informe.md']
        }
        self.assertEqual(set(files(self.site)), set(construeix.PUBLICAT) | demo | {'.nojekyll', construeix.MARCA})
        self.assertEqual(self.published, sorted(set(construeix.PUBLICAT) | demo))
        # Ni el motor, ni les fonts, ni el disseny, ni les sortides, ni els tests: només les eines i un exemple.
        self.assertEqual(
            {path.split('/')[0] for path in files(self.site)},
            {
                'index.html',
                'demo',
                'formulari',
                'revisor',
                'pipeline',
                'regles',
                'exemples',
                'marca',
                '.nojekyll',
                construeix.MARCA,
            },
        )
        self.assertEqual(
            [path for path in files(self.site) if path.startswith('exemples/')],
            # L’exemple sintètic de software comercial és l’entrada de M19 a la pàgina de l’expedient (T-032).
            ['exemples/M19/baix-risc.json', 'exemples/formulari-peticionari-complet-sintetic.json'],
        )

    def test_published_files_are_byte_identical_copies(self):
        for rel in construeix.PUBLICAT:
            if rel != construeix.PORTADA:
                with self.subTest(fitxer=rel):
                    self.assertEqual((self.site / rel).read_bytes(), (ROOT / rel).read_bytes())

    def test_without_the_engine_the_home_page_changes_only_the_circuit(self):
        original = (ROOT / construeix.PORTADA).read_text(encoding='utf-8')
        publicada = (self.site / construeix.PORTADA).read_text(encoding='utf-8')
        circuit = (ROOT / construeix.SENSE_MOTOR).read_text(encoding='utf-8')
        inici, fi = construeix.CIRCUIT
        self.assertEqual((original.count(inici), original.count(fi)), (1, 1))
        abans, _, resta = original.partition(inici)
        _, _, despres = resta.partition(fi)
        mig = publicada[len(abans) + len(inici) : len(publicada) - len(despres) - len(fi)]
        # Tot el que hi ha fora de les marques és igual; a dins, el circuit amb el motor a la línia d’ordres.
        self.assertTrue(publicada.startswith(abans + inici) and publicada.endswith(fi + despres))
        self.assertEqual(mig.strip(), circuit.strip())
        self.assertIn('python -m motor_cedial', circuit)
        self.assertNotIn('motor/', publicada.replace('python -m motor_cedial', ''))
        # A la portada de l’aplicació completa, el pas del motor és una pàgina, no una ordre que s’hagi d’executar.
        self.assertIn('<a class="button" href="motor/index.html">', original)
        self.assertEqual(original.count('<li>'), 4)
        self.assertEqual(circuit.count('<li>'), 4)
        for cas, contingut in [
            ('sense marques', '<html></html>'),
            ('repetides', original + original),
            ('girades', fi + '\n' + inici),
        ]:
            with self.subTest(cas=cas), self.assertRaises(construeix.ErrorPortal):
                construeix.portada_sense_motor(contingut.encode('utf-8'))

    def test_the_home_page_of_the_full_application_does_not_send_to_the_command_line(self):
        # Qui valida fa servir l’aplicació sense terminal (USR-010, P-004). L’ordre només és a la portada sense motor,
        # on és l’única manera d’avaluar.
        original = (ROOT / construeix.PORTADA).read_text(encoding='utf-8')
        circuit = (ROOT / construeix.SENSE_MOTOR).read_text(encoding='utf-8')
        for text in ['Fora del navegador', 'python -m motor_cedial', 'class="clinic-nota fora"']:
            with self.subTest(text=text):
                self.assertEqual(original.count(text), 0)
        self.assertIn('python -m motor_cedial', circuit)
        self.assertIn('href="pipeline/index.html"', circuit)

    def test_the_home_page_names_m19_and_says_that_its_prepared_dictamen_needs_signing(self):
        original = (ROOT / construeix.PORTADA).read_text(encoding='utf-8')
        for nom, text in [
            ('original', original),
            ('publicada', (self.site / 'index.html').read_text(encoding='utf-8')),
        ]:
            with self.subTest(portada=nom):
                avis = re.search(r'<aside class="notice" role="note">(.*?)</aside>', text, re.S).group(1)
                for frase in (
                    'M19',
                    'software comercial amb IA',
                    'necessita la firma',
                    'no és una firma electrònica qualificada',
                ):
                    self.assertIn(frase, avis)
        inici, fi = construeix.CIRCUIT
        passos = re.findall(r'<li>(.*?)</li>', original.split(inici, 1)[1].split(fi, 1)[0], re.S)
        # La revisió comercial porta a M19, i a l’expedient s’avalua i se signa.
        self.assertIn('M19', passos[1])
        self.assertIn('M19', passos[2])
        self.assertIn('firma', passos[2])

    def test_the_fourth_step_of_the_home_page_is_the_review_of_the_rules(self):
        # P-005: el quart pas del circuit porta a la pàgina de regles, i la taula «Què fa cada mòdul» hi passa.
        original = (ROOT / construeix.PORTADA).read_text(encoding='utf-8')
        inici, fi = construeix.CIRCUIT
        circuit = original.split(inici, 1)[1].split(fi, 1)[0]
        passos = re.findall(r'<li>(.*?)</li>', circuit, re.S)
        self.assertEqual(len(passos), 4)
        self.assertIn('<a class="button" href="regles/index.html">', passos[3])
        self.assertIn('<h3>Revisió de les regles</h3>', passos[3])
        self.assertNotIn('Què fa cada mòdul', original)
        self.assertNotIn('<table', original)
        self.assertIn('regles/index.html', construeix.PUBLICAT)

    def test_every_link_resolves_inside_the_site_and_nothing_is_loaded_from_the_network(self):
        for rel in [path for path in files(self.site) if path.endswith('.html')]:
            text = (self.site / rel).read_text(encoding='utf-8')
            self.assertNotRegex(text, r'(?:src|href|action)\s*=\s*["\'](?:https?:)?//', rel)
            self.assertNotRegex(text, r'\bfetch\(|XMLHttpRequest|\bimport\(|@import|url\(', rel)
            self.assertIn(
                '<link rel="stylesheet" href="%smarca/clinic.css">' % ('' if rel == 'index.html' else '../'), text
            )
            for target in re.findall(r'(?:href|src)="([^"#$][^"]*)"', text):
                with self.subTest(pagina=rel, enllac=target):
                    resolved = (self.site / rel).parent.joinpath(target.split('#')[0]).resolve()
                    self.assertTrue(resolved.is_file() and self.site.resolve() in resolved.parents, target)

    def test_every_page_shows_the_logo_next_to_the_approval_label(self):
        pages = [path for path in files(self.site) if path.endswith('.html')]
        self.assertEqual(
            pages,
            [
                'demo/index.html',
                'formulari/index.html',
                'index.html',
                'pipeline/index.html',
                'regles/index.html',
                'revisor/index.html',
            ],
        )
        for rel in pages:
            with self.subTest(pagina=rel):
                self.assertEqual(barra_identitat((self.site / rel).read_text(encoding='utf-8'), rel), [])
        self.assertEqual((self.site / 'marca/clinic-barcelona.png').read_bytes()[:8], b'\x89PNG\r\n\x1a\n')
        # El logotip en color de la branca de l’equip (T-033): el verd del símbol i el blau pissarra del nom, a tres
        # vegades la mida de la barra (105 × 40) perquè es vegi nítid en pantalles de densitat alta.
        amplada, alcada, pixels = colors_del_png((self.site / 'marca/clinic-barcelona.png').read_bytes())
        self.assertEqual((amplada, alcada), (315, 120))
        opacs = [(r, g, b) for r, g, b, a in pixels if a > 200]
        self.assertTrue(any(g > r + 40 and g > b + 60 for r, g, b in opacs), 'verd')
        self.assertTrue(any(b > r + 30 and b > g + 10 for r, g, b in opacs), 'blau')
        self.assertEqual(
            [path for path in files(self.site) if path.startswith('marca/')],
            ['marca/clinic-barcelona.png', 'marca/clinic.css'],
        )

    def test_the_shared_stylesheet_loads_nothing_and_no_page_calls_itself_a_prototype(self):
        estils = (ROOT / 'marca/clinic.css').read_text(encoding='utf-8')
        self.assertNotRegex(estils, r'@import|url\(|https?:|expression\(')
        # Els colors del playbook: blau pissarra, verd, indi i magenta.
        for color in ['#34506e', '#8dc971', '#3f7d2b', '#5b62c0', '#c0185a', '#dce3ea']:
            self.assertIn(color, estils)
        # L’aplicació no es presenta com una maqueta: el que està pendent d’aprovació són les regles. L’única
        # menció que queda de «prototip» és la que el motor escriu a cada resultat.
        for rel in [
            'index.html',
            'formulari/index.html',
            'revisor/index.html',
            'pipeline/index.html',
            'demo/index.html',
            'motor/index.html',
            'motor/pont.js',
            'motor/expedient.js',
            'regles/index.html',
            'regles/pagina.js',
            construeix.SENSE_MOTOR,
        ]:
            with self.subTest(fitxer=rel):
                self.assertNotRegex((ROOT / rel).read_text(encoding='utf-8'), r'(?i)prototip|maqueta|mockup')

    def test_demo_is_the_engine_output_for_the_19_modules(self):
        moduls = self.dades['moduls']
        self.assertEqual([item['modul'] for item in moduls], MODULS)
        self.assertEqual({item['modul']: (item['estat'], item['conclusio']) for item in moduls}, ESPERAT)
        self.assertEqual(self.dades['versio'], 'prova')
        for pas in expedient_demo.executa():
            folder = self.site / 'demo' / pas['modul']
            with self.subTest(modul=pas['modul']):
                self.assertEqual(json.loads((folder / 'resultat.json').read_text(encoding='utf-8')), pas['resultat'])
                self.assertEqual(json.loads((folder / 'entrada.json').read_text(encoding='utf-8')), pas['entrada'])
                self.assertEqual((folder / 'informe.md').read_text(encoding='utf-8'), pas['informe'])
                self.assertFalse(pas['resultat'].get('habilitat_per_dictamens', False))

    def test_build_is_reproducible_and_embeds_no_machine_paths(self):
        again = Path(self.tmp.name) / 'segon'
        construeix.construeix(again, versio='prova', motor=False)
        self.assertEqual(files(again), files(self.site))
        pattern = re.compile(r'/Users/|/home/|\b[A-Za-z]:\\\\?[A-Za-z]')
        for rel in files(self.site):
            with self.subTest(fitxer=rel):
                self.assertEqual((again / rel).read_bytes(), (self.site / rel).read_bytes())
                if rel.startswith('demo/'):
                    self.assertIsNone(pattern.search((self.site / rel).read_text(encoding='utf-8')))

    def test_builder_never_writes_over_the_repository_or_foreign_folders(self):
        for target in [ROOT, ROOT.parent]:
            with self.subTest(sortida=str(target)), self.assertRaises(construeix.ErrorPortal):
                construeix.construeix(target)
        foreign = Path(self.tmp.name) / 'alie'
        foreign.mkdir()
        (foreign / 'document.txt').write_text('no és del portal', encoding='utf-8')
        with self.assertRaises(construeix.ErrorPortal):
            construeix.construeix(foreign)
        self.assertEqual(files(foreign), ['document.txt'])
        construeix.construeix(
            self.site, versio='prova', motor=False
        )  # una carpeta pròpia sí que es pot tornar a escriure

    def test_demo_viewer_renders_the_reports_and_escapes_every_value(self):
        evil = '"><img src=x onerror=alert(1)>'
        result = subprocess.run(
            ['node', '-e', NODE, str(self.site), evil],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding='utf-8',
            check=True,
        )
        out = json.loads(result.stdout)
        self.assertEqual(out['buttons'], 19)
        self.assertIn('M07', out['shown'])
        self.assertFalse(out['contentHidden'])
        self.assertTrue(out['missingHidden'])
        self.assertNotIn('<img', out['hostile'])
        self.assertIn('&lt;img src=x onerror=alert(1)&gt;', out['hostile'])
        for fragment in ['<strong>negreta</strong>', '<code>codi</code>', '1 &lt; 2', '<li>un</li>', '<td>x | y</td>']:
            self.assertIn(fragment, out['markdown'])
        self.assertNotIn('&amp;lt;', out['markdown'])

    def test_the_synthetic_case_page_does_not_call_the_application_a_prototype(self):
        # RF-024, CA-024 (T-016): el que escriu el constructor per a la pàgina tampoc presenta l’aplicació com a
        # prototip. El que escriu el motor («Prototip no aprovat») no es toca: és dins de cada resultat (ADR-004).
        for item in self.dades['moduls']:
            for camp in ['titol', 'grup', 'descripcio', 'nota']:
                with self.subTest(modul=item['modul'], camp=camp):
                    self.assertNotRegex(item[camp], r'(?i)prototip|maqueta|mockup')

    def test_the_example_case_page_and_its_files_do_not_call_it_a_demonstration(self):
        # RF-024, CA-024 (T-017): la pàgina es diu «Expedient d’exemple», i ni ella ni els fitxers que publica a demo/
        # (els que enllaça a cada pas) parlen de «demostració». L’identificador del cas i la ruta /demo/ no es miren.
        for path in [ROOT / 'demo/index.html', *sorted((self.site / 'demo').rglob('*'))]:
            if path.is_file():
                with self.subTest(fitxer=path.relative_to(path.parents[1]).as_posix()):
                    self.assertNotRegex(path.read_text(encoding='utf-8'), r'(?i)demostraci')


if __name__ == '__main__':
    unittest.main()
