"""El motor dins del navegador és el mateix motor: mateix codi, mateixos paquets i mateix resultat, byte a byte.

Tres coses es comproven aquí:

- `portal/obte_pyodide.py` només accepta l’intèrpret que fixa `portal/pyodide.lock.json`;
- el lloc sense motor (`--sense-motor`) no en publica res, i el lloc complet hi publica exactament la pàgina, els
  fitxers que el motor llegeix i l’intèrpret;
- cada entrada avaluada amb l’intèrpret del navegador, carregat del lloc construït, dona el mateix codi de
  sortida, el mateix text i els mateixos tres fitxers que la línia d’ordres;
- l’expedient encadenat al navegador (cada mòdul amb els antecedents que la pàgina hi incorpora) dona els
  resultats que el lloc publica.

L’última necessita `node` i Pyodide a `.pyodide/` (`python portal/obte_pyodide.py`). Si falten, se salta; amb
`CEDIAL_EXIGEIX_PYODIDE=1`, com a la integració contínua, saltar-la és un error.
"""

import base64
import contextlib
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import tarfile
import tempfile
import unittest
from pathlib import Path

from motor_cedial.__main__ import MAX_NESTING, main, serialize
from motor_cedial.m05 import digest
from portal import construeix, expedient_demo, obte_pyodide
from test_revisor_antecedents import expedient_antecedents

ROOT = Path(__file__).resolve().parents[1]
EXIGIT = os.environ.get('CEDIAL_EXIGEIX_PYODIDE') == '1'
PAGINA = ['motor/index.html', 'motor/executor.mjs', 'motor/treballador.mjs', 'motor/expedient.js', 'motor/pont.js']
REBUIG = 'No s’ha completat l’avaluació: '

# Executa cada cas amb el motor del lloc construït, com ho fa el treballador de la pàgina, llegint del disc.
NODE = r'''
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { pathToFileURL } from 'node:url';
const [site, jobsPath, outPath] = process.argv.slice(1);
const jobs = JSON.parse(fs.readFileSync(jobsPath, 'utf8'));
const motor = path.join(site, 'motor');
const out = { casos: {} };
try {
  const { loadPyodide } = await import(pathToFileURL(path.join(motor, 'pyodide', 'pyodide.mjs')).href);
  const executor = await import(pathToFileURL(path.join(motor, 'executor.mjs')).href);
  const { munta, avalua, MIDA_MAXIMA } = executor;
  const manifest = JSON.parse(fs.readFileSync(path.join(motor, 'paquet.json'), 'utf8'));
  const pyodide = await loadPyodide({ indexURL: path.join(motor, 'pyodide') + path.sep, stdout: () => {}, stderr: () => {} });
  const llegeix = async ruta => {
    const dades = new Uint8Array(await fs.promises.readFile(path.join(motor, 'paquet', ruta)));
    if (ruta === jobs.altera) dades[0] ^= 1;
    return dades;
  };
  out.muntat = await munta(pyodide, manifest, llegeix);
  out.midaMaxima = MIDA_MAXIMA;
  for (const cas of jobs.casos) {
    const resultat = avalua(pyodide, cas.modul, new Uint8Array(fs.readFileSync(cas.entrada)));
    out.casos[cas.nom] = { codi: resultat.codi, stdout: resultat.stdout, stderr: resultat.stderr,
      fitxers: Object.fromEntries(Object.entries(resultat.fitxers).map(([nom, dades]) => [nom, Buffer.from(dades).toString('base64')])) };
  }
  // La firma de M19: el resultat i el dictamen tal com els ha escrit el motor, i les dades de qui signa.
  out.firmes = {};
  for (const firma of jobs.firmes || []) {
    try {
      const resultat = executor.signa(pyodide, new Uint8Array(fs.readFileSync(firma.resultat)), new Uint8Array(fs.readFileSync(firma.dictamen)), firma.signant);
      out.firmes[firma.nom] = { codi: resultat.codi, stdout: resultat.stdout, stderr: resultat.stderr,
        fitxers: Object.fromEntries(Object.entries(resultat.fitxers).map(([nom, dades]) => [nom, Buffer.from(dades).toString('base64')])) };
    } catch (error) {
      out.firmes[firma.nom] = { error: String(error && error.message || error) };
    }
  }
  if (jobs.cadena) {
    // L’expedient de la pàgina: els mateixos dos scripts, una sessió a la memòria i el motor sense el fil
    // (la funció que crida el treballador).
    globalThis.window = {};
    for (const rel of ['revisor/antecedents.js', 'motor/expedient.js']) vm.runInThisContext(fs.readFileSync(path.join(site, rel), 'utf8'), { filename: rel });
    const E = window.CEDIAL_EXPEDIENT;
    const sessio = () => {
      const dades = new Map();
      return E.obre({ getItem: clau => dades.has(clau) ? dades.get(clau) : null, setItem: (clau, valor) => { dades.set(clau, String(valor)); } });
    };
    const fil = { avalua: async (modul, entrada) => avalua(pyodide, modul, new Uint8Array(entrada)) };
    const estats = estat => Object.fromEntries(Object.entries(E.vigencia(estat)).map(([modul, valor]) => [modul, valor.estat]));
    const cadena = out.cadena = { passos: {}, desat: {} };
    const primera = sessio();
    async function pas(modul, text) {
      const preparat = E.incorpora(modul, text, primera.estat());
      const avaluacio = await E.avalua(fil, modul, E.bytes(preparat.text));
      if (avaluacio.acceptat) primera.anota(modul, avaluacio.pas);
      return { incorporats: preparat.incorporats, acceptat: avaluacio.acceptat, missatge: avaluacio.missatge, empremta: avaluacio.empremta, ...(avaluacio.pas || {}) };
    }
    for (const feina of jobs.cadena) cadena.passos[feina.modul] = await pas(feina.modul, feina.entrada);
    cadena.vigencia = estats(primera.estat());
    // Desat en un fitxer i carregat en una sessió buida: el motor torna a avaluar cada entrada.
    const segona = sessio();
    for (const desat of E.llegeixDesat(E.exporta(primera.estat()))) {
      const avaluacio = await E.avalua(fil, desat.modul, E.bytes(desat.entrada));
      if (avaluacio.acceptat) segona.anota(desat.modul, avaluacio.pas);
      cadena.desat[desat.modul] = avaluacio.acceptat && avaluacio.pas.resultat === desat.resultat;
    }
    cadena.vigenciaDesat = estats(segona.estat());
    // Un altre M05: el que en depèn queda desfasat fins que es torna a avaluar amb el nou.
    cadena.altre = await pas('M05', jobs.altreM05);
    cadena.vigenciaAltre = estats(primera.estat());
    cadena.m06Nou = await pas('M06', jobs.cadena.find(feina => feina.modul === 'M06').entrada);
    cadena.vigenciaM06Nou = estats(primera.estat());
  }
} catch (error) {
  out.error = String(error && error.message || error);
}
fs.writeFileSync(outPath, JSON.stringify(out));
'''


def files(folder):
    return sorted(path.relative_to(folder).as_posix() for path in folder.rglob('*') if path.is_file())


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def arxiu_fals(fitxers, extres=None):
    """Un arxiu amb la forma del de Pyodide i el lock que el fixa."""
    dades = io.BytesIO()
    with tarfile.open(fileobj=dades, mode='w:bz2') as tar:
        for nom, contingut in {**{'pyodide/' + nom: valor for nom, valor in fitxers.items()}, **(extres or {})}.items():
            info = tarfile.TarInfo(nom)
            info.size = len(contingut)
            tar.addfile(info, io.BytesIO(contingut))
    arxiu = dades.getvalue()
    lock = {
        'versio': '0.0.0',
        'python': '3.0.0',
        'origen': obte_pyodide.ORIGEN + '0.0.0/fals.tar.bz2',
        'mida': len(arxiu),
        'sha256': sha256(arxiu),
        'prefix': 'pyodide/',
        'fitxers': [{'ruta': nom, 'mida': len(valor), 'sha256': sha256(valor)} for nom, valor in fitxers.items()],
    }
    return arxiu, lock


FALS = {'pyodide.mjs': b'// interpret fals\n', 'pyodide.asm.wasm': b'\x00asm fals'}


class ObtePyodideTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.desti = Path(self.tmp.name) / 'pyodide'
        # L’arxiu porta més coses que les que el lock enumera: un executable i un nom que surt de la carpeta.
        self.arxiu, self.lock = arxiu_fals(
            FALS, {'pyodide/python.exe': b'MZ', '../fora.txt': b'x', 'pyodide/../../fora.txt': b'x'}
        )
        self.demanades = []

    def obre(self, arxiu):
        def obre(adreca):
            self.demanades.append(adreca)
            return contextlib.closing(io.BytesIO(arxiu))

        return obre

    def test_only_the_locked_files_are_extracted_and_a_complete_folder_is_not_downloaded_again(self):
        self.assertTrue(obte_pyodide.obte(self.desti, self.lock, obre=self.obre(self.arxiu)))
        self.assertEqual(files(Path(self.tmp.name)), ['pyodide/pyodide.asm.wasm', 'pyodide/pyodide.mjs'])
        self.assertEqual(obte_pyodide.verifica(self.desti, self.lock), FALS)
        self.assertEqual(self.demanades, [self.lock['origen']])
        self.assertFalse(obte_pyodide.obte(self.desti, self.lock, obre=self.obre(self.arxiu)))
        self.assertEqual(len(self.demanades), 1)

    def test_an_archive_that_is_not_the_locked_one_is_refused_and_nothing_is_written(self):
        altre, _ = arxiu_fals({**FALS, 'pyodide.mjs': b'// alterat\n'})
        for nom, arxiu in [
            ('altre contingut', altre),
            ('tallat', self.arxiu[:-1]),
            ('amb cua', self.arxiu + b'x' * 1000),
        ]:
            with self.subTest(cas=nom), self.assertRaises(obte_pyodide.ErrorPyodide):
                obte_pyodide.obte(self.desti, self.lock, obre=self.obre(arxiu))
        self.assertFalse(self.desti.exists())

    def test_a_file_that_does_not_match_the_lock_is_refused_and_nothing_is_written(self):
        canvis = {
            'empremta': lambda item: item.update(sha256='0' * 64),
            'mida': lambda item: item.update(mida=item['mida'] + 1),
            'absent': lambda item: item.update(ruta='no-hi-es.js'),
            'fora de la carpeta': lambda item: item.update(ruta='../fora.txt', mida=1, sha256=sha256(b'x')),
            'subcarpeta': lambda item: item.update(ruta='a/b.js'),
        }
        for nom, canvia in canvis.items():
            lock = json.loads(json.dumps(self.lock))
            canvia(lock['fitxers'][0])
            with self.subTest(cas=nom), self.assertRaises(obte_pyodide.ErrorPyodide):
                obte_pyodide.obte(self.desti, lock, obre=self.obre(self.arxiu))
        self.assertEqual(files(Path(self.tmp.name)), [])

    def test_only_pyodide_releases_are_downloaded(self):
        for origen in [
            'https://example.org/pyodide-core.tar.bz2',
            'http://github.com/pyodide/pyodide/releases/download/x.tar.bz2',
            'file:///tmp/pyodide.tar.bz2',
        ]:
            with self.subTest(origen=origen), self.assertRaises(obte_pyodide.ErrorPyodide):
                obte_pyodide.obte(self.desti, {**self.lock, 'origen': origen}, obre=self.obre(self.arxiu))
        self.assertEqual(self.demanades, [])

    def test_a_local_archive_is_verified_like_a_download(self):
        arxiu = Path(self.tmp.name) / 'arxiu.tar.bz2'
        arxiu.write_bytes(self.arxiu + b'x')
        with self.assertRaises(obte_pyodide.ErrorPyodide):
            obte_pyodide.obte(self.desti, self.lock, arxiu=arxiu)
        arxiu.write_bytes(self.arxiu)
        self.assertTrue(obte_pyodide.obte(self.desti, self.lock, arxiu=arxiu))
        self.assertEqual(self.demanades, [])

    def test_a_tampered_folder_is_not_accepted(self):
        obte_pyodide.obte(self.desti, self.lock, obre=self.obre(self.arxiu))
        (self.desti / 'pyodide.mjs').write_bytes(b'// alterat\n')
        self.assertEqual(obte_pyodide.falten(self.desti, self.lock), ['pyodide.mjs'])
        with self.assertRaises(obte_pyodide.ErrorPyodide):
            obte_pyodide.verifica(self.desti, self.lock)

    def test_the_lock_of_the_repository_pins_one_release_and_plain_file_names(self):
        lock = obte_pyodide.carrega_lock()
        self.assertTrue(lock['origen'].startswith(obte_pyodide.ORIGEN + lock['versio'] + '/'), lock['origen'])
        self.assertRegex(lock['sha256'], r'^[0-9a-f]{64}$')
        self.assertGreater(lock['mida'], 0)
        self.assertEqual(
            sorted(item['ruta'] for item in lock['fitxers']),
            ['pyodide-lock.json', 'pyodide.asm.mjs', 'pyodide.asm.wasm', 'pyodide.mjs', 'python_stdlib.zip'],
        )
        for item in lock['fitxers']:
            with self.subTest(fitxer=item['ruta']):
                self.assertTrue(obte_pyodide.nom_segur(item['ruta']))
                self.assertRegex(item['sha256'], r'^[0-9a-f]{64}$')
                self.assertGreater(item['mida'], 0)


class LlocAmbMotorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        tmp = Path(cls.tmp.name)
        # Un intèrpret fals: aquests tests miren què es publica, no l’executen.
        arxiu, cls.lock = arxiu_fals(FALS)
        cls.interpret = tmp / 'interpret'
        obte_pyodide.obte(cls.interpret, cls.lock, obre=lambda adreca: contextlib.closing(io.BytesIO(arxiu)))
        cls.sense, cls.amb = tmp / 'sense', tmp / 'amb'
        construeix.construeix(cls.sense, versio='prova', motor=False)
        cls.publicats = construeix.construeix(
            cls.amb, versio='prova', motor=True, pyodide=cls.interpret, lock_pyodide=cls.lock
        )
        cls.manifest = json.loads((cls.amb / 'motor/paquet.json').read_text(encoding='utf-8'))
        cls.paquet = construeix.fitxers_motor()

    def test_without_the_option_nothing_of_the_engine_is_published(self):
        publicat = files(self.sense)
        self.assertEqual([path for path in publicat if path.startswith('motor')], [])
        self.assertEqual(
            [path for path in publicat if path.endswith(('.py', '.pdf', '.mjs', '.wasm', '.lock.json'))], []
        )

    def test_the_published_site_is_the_complete_application(self):
        # L’aplicació és autocontinguda: el workflow obté l’intèrpret verificat i construeix el lloc complet.
        portal = (ROOT / '.github/workflows/portal.yml').read_text(encoding='utf-8')
        self.assertNotIn('--sense-motor', portal)
        self.assertLess(
            portal.index('run: python portal/obte_pyodide.py'), portal.index('run: python portal/construeix.py')
        )
        # Des de la línia d’ordres, el lloc complet és el que es construeix si no es demana res més.
        codi = (ROOT / 'portal/construeix.py').read_text(encoding='utf-8')
        self.assertIn('motor=not args.sense_motor', codi)

    def test_with_the_option_the_site_adds_only_the_page_the_package_and_the_interpreter(self):
        afegit = (
            set(PAGINA)
            | {'motor/paquet.json', construeix.CARPETES, construeix.SERIE_REGLES}
            | {'motor/paquet/' + rel for rel in self.paquet}
            | {'motor/pyodide/' + nom for nom in FALS}
        )
        self.assertEqual(set(files(self.amb)), set(files(self.sense)) | afegit)
        self.assertEqual(self.publicats, sorted(set(files(self.amb)) - {'.nojekyll', construeix.MARCA}))
        self.assertEqual(construeix.MOTOR_PAGINA, PAGINA)
        # Tot el que ja es publicava és igual, tret de les dues eines que s’enllacen amb el motor
        # (tests/test_expedient_navegador.py comprova què se’ls afegeix) i de la portada, que sense motor
        # explica el circuit amb la línia d’ordres (tests/test_portal.py).
        for rel in files(self.sense):
            if rel not in construeix.AFEGITS and rel != construeix.PORTADA:
                with self.subTest(fitxer=rel):
                    self.assertEqual((self.amb / rel).read_bytes(), (self.sense / rel).read_bytes())

    def test_the_package_is_the_engine_code_and_everything_its_locks_verify(self):
        codi = {path.relative_to(ROOT).as_posix() for path in (ROOT / 'motor_cedial').glob('*.py')}
        locks = sorted(path.relative_to(ROOT).as_posix() for path in (ROOT / 'motor_cedial').glob('paquet-*.lock.json'))
        self.assertEqual(len(locks), 20)
        verificats = {
            item['ruta'] for lock in locks for item in json.loads((ROOT / lock).read_text(encoding='utf-8'))['fitxers']
        }
        self.assertEqual(set(self.paquet), codi | set(locks) | verificats)
        # Ni tests, ni exemples, ni sortides, ni eines: només el que el motor llegeix.
        self.assertEqual({rel.split('/')[0] for rel in self.paquet}, {'motor_cedial', 'disseny', 'referencies'})
        self.assertEqual([item['ruta'] for item in self.manifest['fitxers']], self.paquet)
        for item in self.manifest['fitxers']:
            with self.subTest(fitxer=item['ruta']):
                contingut = (self.amb / 'motor/paquet' / item['ruta']).read_bytes()
                self.assertEqual(contingut, (ROOT / item['ruta']).read_bytes())
                self.assertEqual((item['mida'], item['sha256']), (len(contingut), sha256(contingut)))
        self.assertEqual(self.manifest['versio'], 'prova')
        self.assertEqual(self.manifest['pyodide'], {'versio': self.lock['versio'], 'python': self.lock['python']})

    def test_the_interpreter_is_copied_only_if_it_matches_its_lock(self):
        for nom, contingut in FALS.items():
            self.assertEqual((self.amb / 'motor/pyodide' / nom).read_bytes(), contingut)
        tmp = Path(self.tmp.name)
        alterat = tmp / 'alterat'
        shutil.copytree(self.interpret, alterat)
        (alterat / 'pyodide.mjs').write_bytes(b'// alterat\n')
        abans = files(self.amb)
        for nom, carpeta in [('alterat', alterat), ('absent', tmp / 'no-hi-es')]:
            with self.subTest(cas=nom), self.assertRaises(construeix.ErrorPortal):
                construeix.construeix(self.amb, versio='prova', motor=True, pyodide=carpeta, lock_pyodide=self.lock)
        # El lloc que ja hi havia no s’ha tocat.
        self.assertEqual(files(self.amb), abans)

    def test_the_page_asks_only_for_files_of_its_own_site(self):
        for rel in PAGINA:
            text = (ROOT / rel).read_text(encoding='utf-8')
            with self.subTest(fitxer=rel):
                self.assertNotRegex(
                    text, r'https?:|["\'`]//|\bimportScripts\b|XMLHttpRequest|WebSocket|sendBeacon|EventSource'
                )
        pagina = (self.amb / 'motor/index.html').read_text(encoding='utf-8')
        for target in re.findall(r'(?:href|src)="([^"#$][^"]*)"', pagina):
            with self.subTest(enllac=target):
                resolt = (self.amb / 'motor').joinpath(target).resolve()
                self.assertTrue(resolt.is_file() and self.amb.resolve() in resolt.parents, target)
        # La pàgina només demana l’entrada de la demostració o, per a M19, l’exemple de software comercial que el lloc
        # publica (T-032); el treballador, fitxers sota la seva carpeta.
        self.assertEqual(
            re.findall(r'fetch\(([^,)]*)', pagina),
            ["modul === 'M19' ? '../exemples/M19/baix-risc.json' : '../demo/' + modul + '/entrada.json'"],
        )
        self.assertTrue((self.amb / 'exemples/M19/baix-risc.json').is_file())
        # Abans de res, les pàgines carreguen el que hi ha a les carpetes de l’expedient.
        self.assertEqual(
            re.findall(r'<script src="([^"]+)"', pagina),
            ['../dades/expedient.js', '../revisor/antecedents.js', 'expedient.js', 'pont.js'],
        )
        self.assertTrue(construeix.PONT.startswith('<script src="../%s"></script>' % construeix.CARPETES))
        # Al lloc, aquest fitxer no defineix res: és el servidor de l’aplicació qui hi respon amb les carpetes.
        self.assertEqual((self.amb / construeix.CARPETES).read_text(encoding='utf-8'), construeix.SENSE_CARPETES)
        self.assertEqual([linia[:2] for linia in construeix.SENSE_CARPETES.splitlines()], ['//', '//'])
        # L’únic fil és el treballador del motor, tant des de la pàgina com des del pont del revisor.
        client, pont = (
            (ROOT / 'motor/expedient.js').read_text(encoding='utf-8'),
            (ROOT / 'motor/pont.js').read_text(encoding='utf-8'),
        )
        self.assertEqual(re.findall(r'new Worker\(([^,)]*)', client), ['url'])
        self.assertEqual(re.findall(r'E\.client\(([^)]*)\)', pagina), ["'treballador.mjs'"])
        self.assertEqual(re.findall(r'E\.client\(([^)]*)\)', pont), ["'../motor/treballador.mjs'"])
        self.assertNotRegex(pagina + pont, r'new Worker\(')
        # Fora del motor, només es parla amb les carpetes de l’expedient (el client) i es demana el formulari
        # sintètic (el pont): tot dins d’aquest mateix lloc.
        self.assertEqual(re.findall(r'fetch\(([^,)]*)', client), ['DADES + ruta'])
        self.assertEqual(re.findall(r'fetch\(([^,)]*)', pont), ['SINTETIC'])
        treballador = (ROOT / 'motor/treballador.mjs').read_text(encoding='utf-8')
        self.assertEqual(re.findall(r'fetch\(([^,)]*)', treballador), ['adreca'])
        self.assertEqual(re.findall(r"from '([^']+)'", treballador), ['./pyodide/pyodide.mjs', './executor.mjs'])
        self.assertNotIn('fetch(', (ROOT / 'motor/executor.mjs').read_text(encoding='utf-8'))
        for modul in expedient_demo.MODULS:
            self.assertTrue((self.amb / 'demo' / modul / 'entrada.json').is_file())

    def test_the_page_keeps_the_approval_notice_and_never_builds_html_from_values(self):
        pagina = (ROOT / 'motor/index.html').read_text(encoding='utf-8')
        self.assertIn('<strong>Regles pendents d’aprovació.</strong> El resultat no és cap dictamen del CEDIAL', pagina)
        self.assertIn('href="../index.html"', pagina)
        for rel in PAGINA:
            with self.subTest(fitxer=rel):
                self.assertNotRegex(
                    (ROOT / rel).read_text(encoding='utf-8'),
                    r'innerHTML|outerHTML|insertAdjacentHTML|document\.write|\beval\(|new Function',
                )

    def test_the_page_names_the_modules_like_the_pipeline(self):
        def titols(rel, nom):
            return re.search(r'const %s\s*=\s*(\{[^}]*\})' % nom, (ROOT / rel).read_text(encoding='utf-8')).group(1)

        self.assertEqual(titols('motor/index.html', 'TITOLS'), titols('pipeline/index.html', 'titles'))
        # Els de l’expedient sintètic i M19, la revisió de software comercial (T-032).
        self.assertEqual(
            re.findall(r'\bM\d\d(?=:)', titols('motor/index.html', 'TITOLS')), [*expedient_demo.MODULS, 'M19']
        )


# Qui signa, als casos de firma de M19: dades sintètiques. «guionet» comprova que un valor que comença amb «-» no
# es llegeix com una opció de la línia d’ordres.
SIGNANT = {
    'nom': 'Persona Signant Sintètica',
    'carrec': 'Responsable sintètic',
    'data_firma': '2026-12-17',
    'firma': 'CONF-SINT-001',
}
FIRMES = {
    'completa': SIGNANT,
    'guionet': {**SIGNANT, 'nom': '--modul M05', 'firma': '-x'},
    'data-invalida': {**SIGNANT, 'data_firma': '17/12/2026'},
}


def natiu_firma(origen, carpeta, signant):
    """El que fa `--signar-m19` amb el resultat i el document que hi ha a «origen»: codi, text i fitxers nous."""
    carpeta.mkdir()
    for nom in ('resultat.json', 'dictamen.md'):
        (carpeta / nom).write_bytes((origen / nom).read_bytes())
    abans = set(path.name for path in carpeta.iterdir())
    out, err = io.StringIO(), io.StringIO()
    argv = [
        '--signar-m19',
        str(carpeta),
        '--nom-signant=' + signant['nom'],
        '--carrec-signant=' + signant['carrec'],
        '--data-firma=' + signant['data_firma'],
        '--firma=' + signant['firma'],
    ]
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        codi = main(argv)
    fitxers = {path.name: path.read_bytes() for path in carpeta.iterdir() if path.name not in abans}
    return {'codi': codi, 'stdout': out.getvalue(), 'stderr': err.getvalue(), 'fitxers': fitxers}


def natiu(modul, entrada, sortida):
    """El que fa la línia d’ordres amb una entrada: codi, text i fitxers escrits."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        codi = main([str(entrada), '--modul', modul, '--sortida', str(sortida)])
    fitxers = {path.name: path.read_bytes() for path in sortida.iterdir()} if sortida.is_dir() else {}
    return {'codi': codi, 'stdout': out.getvalue(), 'stderr': err.getvalue(), 'fitxers': fitxers}


def casos():
    """(nom, mòdul, bytes de l’entrada, el missatge de rebuig el redacta Python?)."""
    passos = expedient_demo.executa()
    entrades = {pas['modul']: serialize(pas['entrada']).encode('utf-8') for pas in passos}
    m05 = entrades['M05']
    # El primer cas aturava l’intèrpret del navegador abans del límit de nivells: tots els altres venen després.
    llista = [('niat-100000', 'M05', b'[' * 100000 + b']' * 100000, False)]
    llista += [('demo-' + modul, modul, entrada, False) for modul, entrada in entrades.items()]
    llista += [
        ('exemple-%s-%s' % (path.parent.name, path.stem), path.parent.name, path.read_bytes(), False)
        for path in sorted((ROOT / 'exemples').glob('M[0-9][0-9]/*.json'))
    ]
    llista += [
        ('niat-limit-mes-un', 'M14', b'[' * (MAX_NESTING + 1) + b']' * (MAX_NESTING + 1), False),
        ('clau-repetida', 'M05', b'{"schema_version": "2.0", "schema_version": "2.0"}', False),
        ('nan', 'M05', m05.replace(b'{', b'{"x": NaN,', 1), False),
        ('no-objecte', 'M05', b'[1, 2, 3]', False),
        ('modul-equivocat', 'M06', m05, False),
        ('json-tallat', 'M05', m05[: len(m05) // 2], True),
        ('buit', 'M05', b'', True),
        ('utf8-invalid', 'M05', b'\xff\xfe{"a": 1}', True),
        ('enter-desmesurat', 'M05', m05.replace(b'{', b'{"x": ' + b'9' * 5000 + b',', 1), True),
        ('camp-mal-tipat', 'M01', json.dumps({**json.loads(entrades['M01']), 'fase': []}).encode('utf-8'), True),
    ]
    return llista


class MotorAlNavegadorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        lock = obte_pyodide.carrega_lock()
        falta = (
            'no hi ha `node`'
            if not shutil.which('node')
            else 'Pyodide no és a .pyodide/ (python portal/obte_pyodide.py)'
            if obte_pyodide.falten(obte_pyodide.DESTI, lock)
            else ''
        )
        if falta and EXIGIT:
            raise AssertionError('CEDIAL_EXIGEIX_PYODIDE=1 però ' + falta)
        if falta:
            raise unittest.SkipTest('El motor no s’executa amb l’intèrpret del navegador: ' + falta)
        cls.lock = lock
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        tmp = Path(cls.tmp.name)
        cls.site = tmp / 'lloc'
        construeix.construeix(cls.site, versio='prova', motor=True)
        cls.casos = casos()
        cls.natiu, feines = {}, []
        for index, (nom, modul, entrada, _) in enumerate(cls.casos):
            fitxer = tmp / ('entrada-%d.json' % index)
            fitxer.write_bytes(entrada)
            cls.natiu[nom] = natiu(modul, fitxer, tmp / ('sortida-%d' % index))
            feines.append({'nom': nom, 'modul': modul, 'entrada': str(fitxer)})
        cls.feines = feines
        # La firma de M19 (T-032): sobre el dictamen que el motor ha escrit per a un exemple de l’equip, i sobre un
        # informe que no és de M19, que la firma ha de rebutjar com la línia d’ordres.
        index_m19 = next(index for index, (nom, *_) in enumerate(cls.casos) if nom == 'exemple-M19-baix-risc')
        index_m05 = next(index for index, (nom, *_) in enumerate(cls.casos) if nom == 'demo-M05')
        m19, m05 = tmp / ('sortida-%d' % index_m19), tmp / ('sortida-%d' % index_m05)
        (tmp / 'no-m19').mkdir()
        (tmp / 'no-m19/resultat.json').write_bytes((m05 / 'resultat.json').read_bytes())
        (tmp / 'no-m19/dictamen.md').write_bytes((m05 / 'informe.md').read_bytes())
        origens = {nom: m19 for nom in FIRMES}
        origens['no-m19'] = tmp / 'no-m19'
        signants = {**FIRMES, 'no-m19': SIGNANT, 'incompleta': {**SIGNANT, 'carrec': '  '}}
        origens['incompleta'] = m19
        cls.firma_natiu = {
            nom: natiu_firma(origens[nom], tmp / ('firma-%s' % nom), signants[nom])
            for nom in FIRMES.keys() | {'no-m19'}
        }
        firmes = [
            {
                'nom': nom,
                'resultat': str(origens[nom] / 'resultat.json'),
                'dictamen': str(origens[nom] / 'dictamen.md'),
                'signant': signants[nom],
            }
            for nom in signants
        ]
        # L’expedient sintètic sense els antecedents: la pàgina els hi ha d’incorporar a partir del que avalua.
        cls.demo = {pas['modul']: pas for pas in expedient_demo.executa()}
        cls.antecedents = expedient_antecedents(cls.demo)
        cadena = []
        for modul, pas in cls.demo.items():
            pelada = {
                clau: valor
                for clau, valor in pas['entrada'].items()
                if clau
                not in {'entrada_' + anterior.lower() for anterior in cls.antecedents.get(modul, {})}
                | set(cls.antecedents.get(modul, {}).values())
            }
            cadena.append({'modul': modul, 'entrada': json.dumps(pelada, ensure_ascii=False, indent=2)})
        cls.navegador = cls.executa(
            feines,
            cadena=cadena,
            altre_m05=(ROOT / 'exemples/M05/diagnostic-sintetic.json').read_text(encoding='utf-8'),
            firmes=firmes,
        )

    @classmethod
    def executa(cls, feines, altera='', cadena=None, altre_m05='', firmes=None):
        tmp = Path(cls.tmp.name)
        jobs, out = tmp / 'feines.json', tmp / 'resultats.json'
        jobs.write_text(
            json.dumps(
                {'casos': feines, 'altera': altera, 'cadena': cadena, 'altreM05': altre_m05, 'firmes': firmes or []}
            ),
            encoding='utf-8',
        )
        subprocess.run(
            ['node', '--input-type=module', '-e', NODE, str(cls.site), str(jobs), str(out)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding='utf-8',
            check=True,
        )
        return json.loads(out.read_text(encoding='utf-8'))

    def test_the_engine_of_the_built_site_loads_and_verifies_itself(self):
        self.assertNotIn('error', self.navegador)
        manifest = json.loads((self.site / 'motor/paquet.json').read_text(encoding='utf-8'))
        self.assertEqual(self.navegador['muntat']['fitxers'], len(manifest['fitxers']))
        self.assertEqual(self.navegador['muntat']['bytes'], sum(item['mida'] for item in manifest['fitxers']))
        self.assertEqual(self.navegador['muntat']['python'], self.lock['python'])
        self.assertEqual(sorted(self.navegador['casos']), sorted(nom for nom, *_ in self.casos))

    def test_every_entry_gives_the_same_bytes_as_the_command_line(self):
        acceptats = 0
        for nom, modul, _, missatge_de_python in self.casos:
            with self.subTest(cas=nom, modul=modul):
                esperat, obtingut = self.natiu[nom], self.navegador['casos'][nom]
                self.assertEqual(obtingut['codi'], esperat['codi'])
                self.assertEqual(obtingut['stdout'], esperat['stdout'])
                self.assertEqual(
                    {nom: base64.b64decode(dades) for nom, dades in obtingut['fitxers'].items()}, esperat['fitxers']
                )
                if esperat['codi'] == 0:
                    acceptats += 1
                    self.assertEqual(obtingut['stderr'], '')
                    # M19 escriu dictamen.md o orientacio.md en lloc d’informe.md (T-028).
                    document = (
                        'informe.md'
                        if modul != 'M19'
                        else next(n for n in obtingut['fitxers'] if n in {'dictamen.md', 'orientacio.md', 'informe.md'})
                    )
                    self.assertEqual(sorted(obtingut['fitxers']), sorted(['entrada.json', document, 'resultat.json']))
                else:
                    self.assertEqual((esperat['codi'], esperat['fitxers'], esperat['stdout']), (2, {}, ''))
                    self.assertTrue(obtingut['stderr'].startswith(REBUIG), obtingut['stderr'])
                    self.assertEqual(len(obtingut['stderr'].splitlines()), 1, obtingut['stderr'])
                    if not missatge_de_python:
                        # El missatge el redacta el motor: ha de ser el mateix. Quan cita un error de Python,
                        # el text depèn de la versió de l’intèrpret i només se’n compara l’inici.
                        self.assertEqual(obtingut['stderr'], esperat['stderr'])
        # Els 19 mòduls de l’expedient sintètic s’accepten; si no, la comparació no provaria res.
        self.assertGreaterEqual(acceptats, 19)

    def test_signing_m19_in_the_browser_writes_what_the_command_line_writes(self):
        firmes = self.navegador['firmes']
        for nom, esperat in self.firma_natiu.items():
            with self.subTest(cas=nom):
                obtingut = firmes[nom]
                self.assertNotIn('error', obtingut)
                self.assertEqual((obtingut['codi'], obtingut['stderr']), (esperat['codi'], esperat['stderr']))
                self.assertEqual(
                    {nom: base64.b64decode(dades) for nom, dades in obtingut['fitxers'].items()}, esperat['fitxers']
                )
        # La signatura completa escriu el dictamen signat i el registre, i diu on (la carpeta és la de cada lloc).
        self.assertEqual(sorted(self.firma_natiu['completa']['fitxers']), ['dictamen-signat.md', 'signatura.json'])
        self.assertTrue(firmes['completa']['stdout'].startswith('Firma M19 registrada: '), firmes['completa']['stdout'])
        self.assertEqual(sorted(self.firma_natiu['guionet']['fitxers']), ['dictamen-signat.md', 'signatura.json'])
        self.assertIn(
            '- **Persona signant:** --modul M05',
            self.firma_natiu['guionet']['fitxers']['dictamen-signat.md'].decode('utf-8'),
        )
        for nom in ('data-invalida', 'no-m19'):
            self.assertEqual((self.firma_natiu[nom]['codi'], self.firma_natiu[nom]['fitxers']), (2, {}), nom)
        # Sense totes les dades, la línia d’ordres les demana a la consola; al navegador no hi ha consola i no se signa.
        self.assertEqual(
            firmes['incompleta'],
            {
                'codi': 2,
                'stdout': '',
                'fitxers': {},
                'stderr': REBUIG + 'M19: cal informar nom, càrrec, data de firma i confirmació interna.\n',
            },
        )

    def test_the_synthetic_file_gives_the_results_the_site_publishes(self):
        for pas in expedient_demo.executa():
            with self.subTest(modul=pas['modul']):
                fitxers = self.navegador['casos']['demo-' + pas['modul']]['fitxers']
                self.assertEqual(
                    base64.b64decode(fitxers['resultat.json']),
                    (self.site / 'demo' / pas['modul'] / 'resultat.json').read_bytes(),
                )
                self.assertEqual(
                    base64.b64decode(fitxers['informe.md']),
                    (self.site / 'demo' / pas['modul'] / 'informe.md').read_bytes(),
                )

    def test_the_file_chained_in_the_browser_gives_the_results_the_site_publishes(self):
        cadena = self.navegador['cadena']
        self.assertEqual(list(cadena['passos']), list(expedient_demo.MODULS))
        for modul, pas in self.demo.items():
            with self.subTest(modul=modul):
                obtingut = cadena['passos'][modul]
                self.assertTrue(obtingut['acceptat'], obtingut['missatge'])
                self.assertEqual(obtingut['incorporats'], list(self.antecedents.get(modul, {})))
                # L’entrada que la pàgina ha muntat és la de l’expedient, i el motor n’escriu el mateix.
                self.assertEqual(json.loads(obtingut['entrada']), pas['entrada'])
                self.assertEqual(
                    obtingut['resultat'].encode('utf-8'), (self.site / 'demo' / modul / 'resultat.json').read_bytes()
                )
                self.assertEqual(
                    obtingut['informe'].encode('utf-8'), (self.site / 'demo' / modul / 'informe.md').read_bytes()
                )
                self.assertEqual(obtingut['empremta'], digest(pas['resultat']))
                self.assertEqual(obtingut['resum'], self.natiu['demo-' + modul]['stdout'].splitlines()[0])
        # M19, la revisió de software comercial, no és a l’expedient sintètic: queda per avaluar (T-032).
        tots = {**dict.fromkeys(expedient_demo.MODULS, 'avaluat'), 'M19': 'a_punt'}
        self.assertEqual(cadena['vigencia'], tots)
        # Desat i tornat a carregar: totes les entrades es tornen a avaluar i donen el que hi havia desat.
        self.assertEqual(cadena['desat'], dict.fromkeys(expedient_demo.MODULS, True))
        self.assertEqual(cadena['vigenciaDesat'], tots)

    def test_another_m05_leaves_what_depends_on_it_out_of_date_until_it_is_evaluated_again(self):
        cadena = self.navegador['cadena']
        self.assertTrue(cadena['altre']['acceptat'], cadena['altre']['missatge'])
        self.assertNotEqual(cadena['altre']['resultat'], cadena['passos']['M05']['resultat'])
        desfasats = {modul for modul, estat in cadena['vigenciaAltre'].items() if estat == 'desfasat'}
        self.assertEqual(desfasats, {'M06', 'M07', 'M11'})
        self.assertEqual(
            {estat for modul, estat in cadena['vigenciaAltre'].items() if modul not in desfasats | {'M19'}}, {'avaluat'}
        )
        # M06 tornat a avaluar amb el M05 nou queda al dia; M07 encara incorpora el M06 anterior.
        self.assertTrue(cadena['m06Nou']['acceptat'], cadena['m06Nou']['missatge'])
        self.assertEqual(json.loads(cadena['m06Nou']['entrada'])['resultat_m05_sha256'], cadena['altre']['empremta'])
        self.assertEqual(
            {modul for modul, estat in cadena['vigenciaM06Nou'].items() if estat == 'desfasat'}, {'M07', 'M11'}
        )

    def test_an_entry_that_stopped_the_interpreter_is_now_rejected_and_the_engine_goes_on(self):
        primer = self.navegador['casos'][self.casos[0][0]]
        self.assertEqual((primer['codi'], primer['stderr']), (2, REBUIG + 'L’entrada té massa nivells niats.\n'))
        self.assertEqual(self.navegador['casos']['demo-M18']['codi'], 0)

    def test_a_package_file_altered_on_the_way_is_refused_before_evaluating(self):
        resultat = self.executa(self.feines[1:2], altera='motor_cedial/m05.py')
        self.assertEqual(
            resultat.get('error'), 'Un fitxer del motor no coincideix amb l’empremta publicada (motor_cedial/m05.py).'
        )
        self.assertEqual(resultat['casos'], {})

    def test_an_oversized_entry_is_rejected_without_reaching_the_engine(self):
        gran = Path(self.tmp.name) / 'gran.json'
        gran.write_bytes(b'"' + b'x' * self.navegador['midaMaxima'] + b'"')
        resultat = self.executa([{'nom': 'gran', 'modul': 'M05', 'entrada': str(gran)}])['casos']['gran']
        self.assertEqual((resultat['codi'], resultat['fitxers'], resultat['stdout']), (2, {}, ''))
        self.assertTrue(resultat['stderr'].startswith(REBUIG + 'l’entrada fa més de 5 MB'), resultat['stderr'])


class CredencialTests(unittest.TestCase):
    """Amb usuari i contrasenya, el servidor respon 401 al que no porta la credencial (RF-029). Les pàgines i el fil
    del motor han de demanar els fitxers del lloc amb la credencial que ja té la pàgina: si no, el motor no es carrega.
    """

    PAGINES = ('index.html', 'formulari', 'revisor', 'motor', 'pipeline', 'demo', 'marca')

    def fitxers(self):
        for nom in self.PAGINES:
            cami = ROOT / nom
            for fitxer in [cami] if cami.is_file() else sorted(cami.rglob('*')):
                if fitxer.suffix in ('.html', '.js', '.mjs') and 'pyodide' not in fitxer.parts:
                    yield fitxer

    def test_no_request_to_the_site_leaves_the_password_behind(self):
        trobats = {}
        for fitxer in self.fitxers():
            valors = re.findall(r"credentials\s*:\s*['\"]([\w-]+)['\"]", fitxer.read_text(encoding='utf-8'))
            if valors:
                trobats[fitxer.relative_to(ROOT).as_posix()] = sorted(set(valors))
        self.assertTrue(trobats)
        self.assertEqual({fitxer: valors for fitxer, valors in trobats.items() if valors != ['same-origin']}, {})

    def test_the_engine_thread_asks_for_its_files_with_the_password_of_the_page(self):
        treballador = (ROOT / 'motor/treballador.mjs').read_text(encoding='utf-8')
        (opcions,) = re.findall(r'fetch\(adreca, (\{[^}]*\})\)', treballador)
        self.assertIn("credentials: 'same-origin'", opcions)
        # I continua demanant només el que és sota la seva carpeta, en aquest mateix lloc.
        self.assertIn('adreca.origin !== BASE.origin', treballador)


if __name__ == '__main__':
    unittest.main()
