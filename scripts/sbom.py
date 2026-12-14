"""Inventari de components del projecte (SBOM), en format CycloneDX 1.5.

    python scripts/sbom.py              # escriu docs/generada/sbom.json
    python scripts/sbom.py --comprova   # surt amb 1 si el fitxer desat no és el que es generaria ara

L’aplicació només té un component de tercers: Pyodide, l’intèrpret de Python que executa el motor al navegador,
fixat per versió, mida i empremta a portal/pyodide.lock.json. La resta és la biblioteca estàndard de Python.
Les eines de requirements-dev.txt s’hi llisten a part, com a components que no formen part del que es desplega.
El resultat és determinista: no porta data ni número de sèrie, i canvia només si canvia algun dels dos fitxers.
"""

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DESTI = ROOT / 'docs/generada/sbom.json'
PYODIDE = ROOT / 'portal/pyodide.lock.json'
EINES = ROOT / 'requirements-dev.txt'


def pyodide():
    lock = json.loads(PYODIDE.read_text(encoding='utf-8'))
    return {
        'type': 'framework',
        'bom-ref': f'pyodide@{lock["versio"]}',
        'name': 'pyodide',
        'version': lock['versio'],
        'scope': 'required',
        'description': f'Intèrpret de Python {lock["python"]} per al navegador. Se’n publiquen {len(lock["fitxers"])} fitxers.',
        'licenses': [{'license': {'id': lock['llicencia']}}],
        'hashes': [{'alg': 'SHA-256', 'content': lock['sha256']}],
        'externalReferences': [{'type': 'distribution', 'url': lock['origen']}],
    }


def eines():
    """Els paquets de requirements-dev.txt, amb la primera empremta que hi té fixada cada un."""
    text = EINES.read_text(encoding='utf-8') if EINES.is_file() else ''
    components = []
    for nom, versio, resta in re.findall(r'^([A-Za-z0-9_.\-]+)==([^\s\\;]+)((?:.*\\\n)*.*)$', text, re.M):
        empremta = re.search(r'--hash=sha256:([0-9a-f]{64})', resta)
        component = {
            'type': 'library',
            'bom-ref': f'pkg:pypi/{nom.lower()}@{versio}',
            'name': nom.lower(),
            'version': versio,
            'scope': 'excluded',
            'purl': f'pkg:pypi/{nom.lower()}@{versio}',
        }
        if empremta:
            component['hashes'] = [{'alg': 'SHA-256', 'content': empremta.group(1)}]
        components.append(component)
    return sorted(components, key=lambda component: component['name'])


def genera():
    document = {
        'bomFormat': 'CycloneDX',
        'specVersion': '1.5',
        'version': 1,
        'metadata': {
            'component': {'type': 'application', 'bom-ref': 'avaluador-cedial', 'name': 'avaluador-cedial'},
            'properties': [
                {
                    'name': 'cedial:execucio',
                    'value': 'Biblioteca estàndard de Python 3.9 o posterior; cap paquet de tercers.',
                },
                {
                    'name': 'cedial:eines',
                    'value': 'Els components amb scope «excluded» només s’usen en desenvolupament i al CI.',
                },
            ],
        },
        'components': [pyodide(), *eines()],
    }
    return json.dumps(document, ensure_ascii=False, indent=2) + '\n'


def main(argv=None):
    parser = argparse.ArgumentParser(description='Genera o comprova l’inventari de components (SBOM).')
    parser.add_argument(
        '--comprova', action='store_true', help='No escriu res: comprova que el fitxer desat és vigent.'
    )
    args = parser.parse_args(argv)
    text = genera()
    if not args.comprova:
        DESTI.parent.mkdir(parents=True, exist_ok=True)
        DESTI.write_text(text, encoding='utf-8', newline='\n')
        print(f'{DESTI.relative_to(ROOT).as_posix()}: {len(json.loads(text)["components"])} components')
        return 0
    vigent = DESTI.is_file() and DESTI.read_text(encoding='utf-8') == text
    print(
        'L’inventari de components és vigent.'
        if vigent
        else 'L’inventari de components no és vigent: cal python scripts/sbom.py'
    )
    return 0 if vigent else 1


if __name__ == '__main__':
    sys.exit(main())
