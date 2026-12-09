"""Construeix el lloc estàtic del portal CEDIAL, per exemple per a GitHub Pages.

Ús, des de l’arrel del projecte:

    python portal/construeix.py                       # escriu a _site/
    python portal/construeix.py --sortida CARPETA --versio IDENTIFICADOR
    python portal/construeix.py --amb-motor           # hi afegeix el motor executable al navegador

El lloc conté només:

- els fitxers de `PUBLICAT`, copiats byte a byte del repositori;
- la demostració (`demo/`), generada executant el motor sobre un expedient sintètic.

No s’hi publica cap altra part del repositori (fonts, disseny, codi del motor o sortides).

Amb `--amb-motor`, i només llavors, el lloc inclou també la pàgina `motor/`, que executa el motor dins del
navegador. Això comporta publicar el codi del motor i tots els fitxers que els paquets verifiquen (disseny i
fonts), a més de l’intèrpret Pyodide, que s’ha d’haver obtingut abans amb `python portal/obte_pyodide.py`.
En aquest lloc, el formulari i el revisor reben a més el pont cap al motor (`AFEGITS`) i la portada, l’enllaç a
l’expedient al navegador; fora d’això són els mateixos fitxers.
"""
import argparse
import hashlib
import json
import os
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
    'revisor/criteris-rols.js',
    'revisor/guia-extraccio.js',
    'revisor/identitat-m06.js',
    'revisor/m06-cribratge.js',
    'revisor/objectes-m06.js',
    'pipeline/index.html',
    'exemples/formulari-peticionari-complet-sintetic.json',
    'marca/clinic-barcelona.png',
]
# Fitxer que identifica una carpeta escrita per aquest programa: només aquestes es poden reescriure.
MARCA = '.portal-cedial'
# Pàgina que executa el motor dins del navegador. Només es publica amb --amb-motor.
MOTOR_PAGINA = [
    'motor/index.html',
    'motor/executor.mjs',
    'motor/treballador.mjs',
    'motor/expedient.js',
    'motor/pont.js',
]
# El que el lloc amb motor afegeix a tres pàgines publicades: pàgina → (text davant del qual s’afegeix, afegit).
# El formulari i el revisor carreguen el pont cap al motor; la portada enllaça l’expedient al navegador.
PONT = '<script src="../motor/expedient.js"></script>\n<script src="../motor/pont.js"></script>\n'
PORTADA = '''    <h2>Tot el circuit en aquest navegador</h2>
    <div class="panel">
      <p>Aquesta còpia del portal inclou el motor. El formulari passa les respostes al revisor, el revisor avalua M04, M05 i M06 aquí mateix i la pàgina de l’expedient encadena la resta de mòduls, sense baixar fitxers ni fer servir la línia d’ordres. És un prototip no aprovat.</p>
      <p><a class="button" href="motor/index.html">Obre l’expedient al navegador</a></p>
    </div>

'''
AFEGITS = {
    'formulari/index.html': ('</body>', PONT),
    'revisor/index.html': ('</body>', PONT),
    'index.html': ('    <h2>Com es tramita un expedient</h2>', PORTADA),
}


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
        if '\\' in rel or not all(part and part not in {'.', '..'} for part in parts) \
                or ROOT not in fitxer.parents or not fitxer.is_file():
            raise ErrorPortal('Un paquet del motor enumera un fitxer que no és dins del repositori: ' + rel)
    return sorted(rutes)


def amb_afegit(rel, contingut):
    """La pàgina publicada amb el que hi afegeix el lloc amb motor, i res més."""
    davant, afegit = (text.encode('utf-8') for text in AFEGITS[rel])
    if contingut.count(davant) != 1:
        raise ErrorPortal(f'{rel} no té, una sola vegada, el punt on s’hi afegeix l’enllaç amb el motor.')
    return contingut.replace(davant, afegit + davant)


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
    for rel in AFEGITS:
        fitxers[rel] = amb_afegit(rel, (ROOT / rel).read_bytes())
    manifest = {'versio': versio, 'pyodide': {'versio': lock['versio'], 'python': lock['python']}, 'fitxers': []}
    for rel in fitxers_motor():
        contingut = (ROOT / rel).read_bytes()
        fitxers['motor/paquet/' + rel] = contingut
        manifest['fitxers'].append({'ruta': rel, 'mida': len(contingut), 'sha256': hashlib.sha256(contingut).hexdigest()})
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
        moduls.append({clau: pas[clau] for clau in
                       ['modul', 'titol', 'grup', 'descripcio', 'nota', 'estat', 'conclusio', 'regim', 'informe']})
    dades = {'versio': versio, 'expedient': expedient_demo.EXPEDIENT,
             'data_avaluacio': expedient_demo.DATA_AVALUACIO, 'unitat': expedient_demo.UNITAT, 'moduls': moduls}
    fitxers['demo/dades.js'] = ('// Generat per portal/construeix.py. No l’editis a mà.\n'
                                'window.CEDIAL_DEMO = '
                                + json.dumps(dades, ensure_ascii=False, sort_keys=True, indent=1) + ';\n')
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

    Amb `motor`, hi afegeix la pàgina que executa el motor al navegador, el codi i els paquets del motor i
    l’intèrpret Pyodide de la carpeta `pyodide`, verificat contra el seu lock, i enllaça la portada, el formulari
    i el revisor amb aquesta pàgina.
    """
    sortida = Path(sortida).resolve()
    if sortida == ROOT or sortida in ROOT.parents:
        raise ErrorPortal('La sortida no pot ser el repositori ni una carpeta que el contingui.')
    generats = fitxers_demo(versio)  # abans de tocar la sortida: si el motor falla, no es destrueix res
    executable = lloc_motor(versio, pyodide, lock_pyodide) if motor else {}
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
    parser.add_argument('--versio', default=os.environ.get('GITHUB_SHA', '')[:7],
                        help='Identificador del codi publicat, per exemple el commit.')
    parser.add_argument('--amb-motor', action='store_true',
                        help='Hi afegeix el motor executable al navegador. Publica el codi del motor, el disseny i les fonts.')
    parser.add_argument('--pyodide', type=Path, default=obte_pyodide.DESTI,
                        help='Carpeta amb Pyodide, obtingut amb portal/obte_pyodide.py; per defecte, .pyodide/.')
    args = parser.parse_args()
    try:
        publicats = construeix(args.sortida, args.versio, motor=args.amb_motor, pyodide=args.pyodide)
    except ErrorPortal as exc:
        print('No s’ha construït el portal: ' + str(exc), file=sys.stderr)
        return 2
    print(f'{len(publicats)} fitxers a {args.sortida}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
