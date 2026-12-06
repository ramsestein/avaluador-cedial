"""Construeix el lloc estàtic del portal CEDIAL, per exemple per a GitHub Pages.

Ús, des de l’arrel del projecte:

    python portal/construeix.py                       # escriu a _site/
    python portal/construeix.py --sortida CARPETA --versio IDENTIFICADOR

El lloc conté només:

- els fitxers de `PUBLICAT`, copiats byte a byte del repositori;
- la demostració (`demo/`), generada executant el motor sobre un expedient sintètic.

No s’hi publica cap altra part del repositori (fonts, disseny, codi del motor o sortides).
"""
import argparse
import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from motor_cedial.__main__ import serialize  # noqa: E402
from portal import expedient_demo  # noqa: E402

# Únics fitxers del repositori que es publiquen. Les eines HTML no carreguen res més.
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
]
# Fitxer que identifica una carpeta escrita per aquest programa: només aquestes es poden reescriure.
MARCA = '.portal-cedial'


class ErrorPortal(Exception):
    pass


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


def construeix(sortida, versio=''):
    """Escriu el lloc a `sortida` i retorna les rutes relatives publicades, ordenades."""
    sortida = Path(sortida).resolve()
    if sortida == ROOT or sortida in ROOT.parents:
        raise ErrorPortal('La sortida no pot ser el repositori ni una carpeta que el contingui.')
    generats = fitxers_demo(versio)  # abans de tocar la sortida: si el motor falla, no es destrueix res
    prepara_carpeta(sortida)
    escriu(sortida / MARCA, 'Carpeta generada per portal/construeix.py.\n')
    escriu(sortida / '.nojekyll', '')
    for rel in PUBLICAT:
        desti = sortida / rel
        desti.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / rel, desti)
    for rel, text in generats.items():
        escriu(sortida / rel, text)
    return sorted(PUBLICAT + list(generats))


def main():
    parser = argparse.ArgumentParser(description='Construeix el lloc estàtic del portal CEDIAL.')
    parser.add_argument('--sortida', type=Path, default=ROOT / '_site', help='Carpeta del lloc; per defecte, _site/.')
    parser.add_argument('--versio', default=os.environ.get('GITHUB_SHA', '')[:7],
                        help='Identificador del codi publicat, per exemple el commit.')
    args = parser.parse_args()
    try:
        publicats = construeix(args.sortida, args.versio)
    except ErrorPortal as exc:
        print('No s’ha construït el portal: ' + str(exc), file=sys.stderr)
        return 2
    print(f'{len(publicats)} fitxers a {args.sortida}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
