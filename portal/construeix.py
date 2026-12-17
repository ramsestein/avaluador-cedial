"""Construeix el lloc estàtic del portal CEDIAL, per exemple per a GitHub Pages.

Ús, des de l’arrel del projecte:

    python portal/obte_pyodide.py                     # un sol cop: l’intèrpret de Python per al navegador
    python portal/construeix.py                       # escriu l’aplicació completa a _site/
    python portal/construeix.py --sortida CARPETA --versio IDENTIFICADOR
    python portal/construeix.py --sense-motor         # només les eines i la demostració

El lloc és l’aplicació completa: tot el circuit (formulari, revisió i avaluació) funciona al navegador. Servit
amb `portal/serveix.py`, l’expedient es desa a les carpetes del servidor; servit per qualsevol altre servidor de
fitxers, es queda a la pestanya. Conté:

- els fitxers de `PUBLICAT`, copiats byte a byte del repositori;
- la demostració (`demo/`), generada executant el motor sobre un expedient sintètic;
- el motor (`motor/`): la pàgina de l’expedient, el codi de `motor_cedial/` amb tots els fitxers que els seus
  paquets verifiquen (disseny i fonts) i l’intèrpret Pyodide, obtingut abans amb `python portal/obte_pyodide.py`
  i verificat contra el seu lock. El formulari i el revisor hi reben el pont cap al motor (`AFEGITS`);
- `CARPETES`, que les pàgines carreguen per saber què hi ha desat a l’expedient.

No s’hi publica cap altra part del repositori (tests, exemples, sortides o eines).

Amb `--sense-motor`, el lloc porta només les eines i la demostració: no publica el motor ni cap font, i la
portada explica el circuit amb el motor a la línia d’ordres (`SENSE_MOTOR`).
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from motor_cedial.__main__ import serialize  # noqa: E402
from portal import expedient_demo, obte_pyodide  # noqa: E402

# Únics fitxers del repositori que es publiquen. Les pàgines no carreguen res més.
PUBLICAT = [
    'index.html',
    'demo/index.html',
    'formulari/index.html',
    'revisor/index.html',
    'revisor/actors-rols.js',
    'revisor/antecedents.js',
    'revisor/cataleg-fets.js',
    'revisor/esborrany-sessio.js',
    'revisor/criteris-rols.js',
    'revisor/guia-extraccio.js',
    'revisor/identitat-m06.js',
    'revisor/m06-cribratge.js',
    'revisor/objectes-m06.js',
    'pipeline/index.html',
    'regles/index.html',
    'regles/pagina.js',
    'regles/cataleg-regles.js',
    'regles/correccio.js',
    'regles/pdf.js',
    'regles/revisio.js',
    'regles/noves.js',
    'regles/editor.js',
    'exemples/formulari-peticionari-complet-sintetic.json',
    'exemples/M19/baix-risc.json',
    'marca/clinic-barcelona.png',
    'marca/clinic.css',
]
# Fitxer que identifica una carpeta escrita per aquest programa: només aquestes es poden reescriure.
MARCA = '.portal-cedial'
# Pàgines que executen el motor dins del navegador. No es publiquen amb --sense-motor.
MOTOR_PAGINA = [
    'motor/index.html',
    'motor/executor.mjs',
    'motor/treballador.mjs',
    'motor/expedient.js',
    'motor/pont.js',
]
# El que el lloc amb motor afegeix a tres pàgines publicades: pàgina → (text davant del qual s’afegeix, afegit).
# El formulari, el revisor i el pipeline carreguen el pont cap al motor; el pipeline, a més, les empremtes
# (el revisor ja les carrega), per saber quins mòduls avaluats són vigents. Al repositori no el porten: així es
# poden obrir sols, amb doble clic, on el motor no es pot carregar.
PONT = (
    '<script src="../dades/expedient.js"></script>\n<script src="../motor/expedient.js"></script>\n'
    '<script src="../motor/pont.js"></script>\n'
)
# El que hi ha desat a les carpetes de l’expedient. El servidor de l’aplicació (portal/serveix.py) respon en
# aquesta ruta amb el contingut de les carpetes. Al lloc hi ha aquest fitxer, que no defineix res: és el que
# reben les pàgines quan el lloc el serveix un altre servidor, i llavors desen l’expedient a la pestanya.
CARPETES = 'dades/expedient.js'
SENSE_CARPETES = (
    '// Aquest lloc no el serveix portal/serveix.py: no hi ha carpetes de l’expedient al servidor,\n'
    '// i les pàgines desen l’expedient a la pestanya del navegador.\n'
)
# La sèrie de canvis de la correcció de les regles (P-005, ADR-011): el servidor de l’aplicació la serveix en aquesta
# ruta. Al lloc hi ha aquest fitxer, que no defineix res: servida per un altre servidor, la pàgina de regles desa la
# sèrie a la pestanya.
SERIE_REGLES = 'dades/regles.js'
SENSE_SERIE = (
    '// Aquest lloc no el serveix portal/serveix.py: no hi ha sèrie de canvis de les regles al servidor,\n'
    '// i la pàgina de regles la desa a la pestanya del navegador.\n'
)
AFEGITS = {
    'formulari/index.html': ('</body>', PONT),
    'revisor/index.html': ('</body>', PONT),
    'pipeline/index.html': ('</body>', '<script src="../revisor/antecedents.js"></script>\n' + PONT),
    # La pàgina de regles rep la sèrie de canvis de la correcció (ADR-011): sense, la desa a la pestanya.
    'regles/index.html': ('</body>', '<script src="../dades/regles.js"></script>\n'),
}
# La portada del repositori és la de l’aplicació completa. Sense motor, el que hi ha entre aquestes dues marques
# (el circuit al navegador) se substitueix pel circuit amb el motor a la línia d’ordres.
PORTADA = 'index.html'
CIRCUIT = ('<!-- circuit -->', '<!-- /circuit -->')
SENSE_MOTOR = 'portal/circuit-sense-motor.html'


class ErrorPortal(Exception):
    pass


def fitxers_motor():
    """Fitxers que el motor llegeix en executar-se: el seu codi, els paquets i tot el que els paquets enumeren."""
    rutes = {path.relative_to(ROOT).as_posix() for path in (ROOT / 'motor_cedial').glob('*.py')}
    for lock in sorted((ROOT / 'motor_cedial').glob('paquet-*.lock.json')):
        rutes.add(lock.relative_to(ROOT).as_posix())
        rutes.update(item['ruta'] for item in json.loads(lock.read_text(encoding='utf-8'))['fitxers'])
    for rel in rutes:
        parts = rel.split('/')
        fitxer = (ROOT / rel).resolve()
        if (
            '\\' in rel
            or not all(part and part not in {'.', '..'} for part in parts)
            or ROOT not in fitxer.parents
            or not fitxer.is_file()
        ):
            raise ErrorPortal('Un paquet del motor enumera un fitxer que no és dins del repositori: ' + rel)
    return sorted(rutes)


def amb_afegit(rel, contingut):
    """La pàgina publicada amb el que hi afegeix el lloc amb motor, i res més."""
    davant, afegit = (text.encode('utf-8') for text in AFEGITS[rel])
    if contingut.count(davant) != 1:
        raise ErrorPortal(f'{rel} no té, una sola vegada, el punt on s’hi afegeix l’enllaç amb el motor.')
    return contingut.replace(davant, afegit + davant)


def portada_sense_motor(contingut):
    """La portada del lloc sense motor: canvia el circuit, i res més."""
    inici, fi = (re.escape(marca.encode('utf-8')) for marca in CIRCUIT)
    regio = re.compile(rb'(' + inici + rb'\r?\n)(.*?)([ \t]*' + fi + rb')', re.S)
    if len(regio.findall(contingut)) != 1 or contingut.count(CIRCUIT[0].encode('utf-8')) != 1:
        raise ErrorPortal(f'{PORTADA} no té, una sola vegada, les marques del circuit.')
    circuit = (ROOT / SENSE_MOTOR).read_bytes()
    return regio.sub(lambda trobat: trobat.group(1) + circuit + trobat.group(3), contingut)


def lloc_motor(versio='', pyodide=None, lock=None):
    """Fitxers del motor al navegador: ruta relativa al lloc → contingut en bytes.

    Inclou les pàgines publicades que canvien en el lloc amb motor (`AFEGITS`).
    """
    lock = lock or obte_pyodide.carrega_lock()
    try:
        interpret = obte_pyodide.verifica(pyodide or obte_pyodide.DESTI, lock)
    except obte_pyodide.ErrorPyodide as exc:
        raise ErrorPortal(str(exc)) from exc
    fitxers = {rel: (ROOT / rel).read_bytes() for rel in MOTOR_PAGINA}
    fitxers[CARPETES] = SENSE_CARPETES.encode('utf-8')
    fitxers[SERIE_REGLES] = SENSE_SERIE.encode('utf-8')
    for rel in AFEGITS:
        fitxers[rel] = amb_afegit(rel, (ROOT / rel).read_bytes())
    manifest = {'versio': versio, 'pyodide': {'versio': lock['versio'], 'python': lock['python']}, 'fitxers': []}
    for rel in fitxers_motor():
        contingut = (ROOT / rel).read_bytes()
        fitxers['motor/paquet/' + rel] = contingut
        manifest['fitxers'].append(
            {'ruta': rel, 'mida': len(contingut), 'sha256': hashlib.sha256(contingut).hexdigest()}
        )
    for nom, contingut in interpret.items():
        fitxers['motor/pyodide/' + nom] = contingut
    fitxers['motor/paquet.json'] = serialize(manifest).encode('utf-8')
    return fitxers


def fitxers_demo(versio=''):
    """Fitxers generats de la demostració: ruta relativa al lloc → text."""
    passos = expedient_demo.executa()
    fitxers, moduls = {}, []
    for pas in passos:
        carpeta = 'demo/' + pas['modul'] + '/'
        fitxers[carpeta + 'entrada.json'] = serialize(pas['entrada'])
        fitxers[carpeta + 'resultat.json'] = serialize(pas['resultat'])
        fitxers[carpeta + 'informe.md'] = pas['informe']
        moduls.append(
            {
                clau: pas[clau]
                for clau in ['modul', 'titol', 'grup', 'descripcio', 'nota', 'estat', 'conclusio', 'regim', 'informe']
            }
        )
    dades = {
        'versio': versio,
        'expedient': expedient_demo.EXPEDIENT,
        'data_avaluacio': expedient_demo.DATA_AVALUACIO,
        'unitat': expedient_demo.UNITAT,
        'moduls': moduls,
    }
    fitxers['demo/dades.js'] = (
        '// Generat per portal/construeix.py. No l’editis a mà.\n'
        'window.CEDIAL_DEMO = ' + json.dumps(dades, ensure_ascii=False, sort_keys=True, indent=1) + ';\n'
    )
    return fitxers


def prepara_carpeta(sortida):
    """Buida la carpeta de sortida només si la va escriure aquest programa."""
    if sortida.exists():
        if not sortida.is_dir():
            raise ErrorPortal(f'{sortida} no és una carpeta.')
        if any(sortida.iterdir()):
            if not (sortida / MARCA).is_file():
                raise ErrorPortal(f'{sortida} no és buida i no l’ha escrit aquest programa; no s’esborra.')
            shutil.rmtree(sortida)
    sortida.mkdir(parents=True, exist_ok=True)


def escriu(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as handle:
        handle.write(text)


def construeix(sortida, versio='', motor=False, pyodide=None, lock_pyodide=None):
    """Escriu el lloc a `sortida` i retorna les rutes relatives publicades, ordenades.

    Amb `motor`, hi afegeix les pàgines que executen el motor al navegador, el codi i els paquets del motor i
    l’intèrpret Pyodide de la carpeta `pyodide`, verificat contra el seu lock, i enllaça el formulari i el revisor
    amb el motor. Sense, la portada explica el circuit amb el motor a la línia d’ordres. Des de la línia
    d’ordres, el lloc amb motor és el que es construeix per defecte.
    """
    sortida = Path(sortida).resolve()
    if sortida == ROOT or sortida in ROOT.parents:
        raise ErrorPortal('La sortida no pot ser el repositori ni una carpeta que el contingui.')
    generats = fitxers_demo(versio)  # abans de tocar la sortida: si el motor falla, no es destrueix res
    executable = (
        lloc_motor(versio, pyodide, lock_pyodide)
        if motor
        else {PORTADA: portada_sense_motor((ROOT / PORTADA).read_bytes())}
    )
    prepara_carpeta(sortida)
    escriu(sortida / MARCA, 'Carpeta generada per portal/construeix.py.\n')
    escriu(sortida / '.nojekyll', '')
    for rel in PUBLICAT:
        desti = sortida / rel
        desti.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / rel, desti)
    for rel, text in generats.items():
        escriu(sortida / rel, text)
    for rel, contingut in executable.items():
        (sortida / rel).parent.mkdir(parents=True, exist_ok=True)
        (sortida / rel).write_bytes(contingut)
    return sorted(set(PUBLICAT) | set(generats) | set(executable))


def main():
    parser = argparse.ArgumentParser(description='Construeix el lloc estàtic del portal CEDIAL.')
    parser.add_argument('--sortida', type=Path, default=ROOT / '_site', help='Carpeta del lloc; per defecte, _site/.')
    parser.add_argument(
        '--versio',
        default=os.environ.get('GITHUB_SHA', '')[:7],
        help='Identificador del codi publicat, per exemple el commit.',
    )
    parser.add_argument(
        '--sense-motor',
        action='store_true',
        help='Només les eines i la demostració: no publica el motor, el disseny ni les fonts.',
    )
    parser.add_argument(
        '--amb-motor', action='store_true', help='Ja és el comportament per defecte; es conserva per compatibilitat.'
    )
    parser.add_argument(
        '--pyodide',
        type=Path,
        default=obte_pyodide.DESTI,
        help='Carpeta amb Pyodide, obtingut amb portal/obte_pyodide.py; per defecte, .pyodide/.',
    )
    args = parser.parse_args()
    try:
        if args.sense_motor and args.amb_motor:
            raise ErrorPortal('--sense-motor i --amb-motor no es poden demanar alhora.')
        publicats = construeix(args.sortida, args.versio, motor=not args.sense_motor, pyodide=args.pyodide)
    except ErrorPortal as exc:
        print('No s’ha construït el portal: ' + str(exc), file=sys.stderr)
        return 2
    print(f'{len(publicats)} fitxers a {args.sortida}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
