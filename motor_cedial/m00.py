"""M00: reproducible package context; no regulatory inference."""
import hashlib
import json
from pathlib import Path

from .m05 import InputError, PackageError, digest, nonempty, require, valid_date

ROOT = Path(__file__).resolve().parents[1]
VERSION = '0.1.0'
LOCKS = [f'motor_cedial/paquet-m{number:02d}.lock.json' for number in range(5, 14)]


def load_package(root=ROOT):
    try:
        lock = json.loads((root / 'motor_cedial/paquet-m00.lock.json').read_text(encoding='utf-8'))
        required = {'motor_cedial/contracte-m00.md', 'disseny/decisions/P-M00-001-context.md', *LOCKS}
        require(lock['modul'] == 'M00' and lock['versio'] == VERSION, 'Paquet M00 incompatible.')
        paths = [item['ruta'] for item in lock['fitxers']]
        require(set(paths) == required and len(paths) == len(required), 'Inventari M00 incomplet.')
        for item in lock['fitxers']:
            path = (root / item['ruta']).resolve()
            require(root.resolve() in path.parents and path.is_file() and
                    hashlib.sha256(path.read_bytes()).hexdigest() == item['sha256'],
                    'Paquet M00 modificat: ' + item['ruta'])
        return lock
    except (OSError, KeyError, TypeError, InputError, json.JSONDecodeError) as exc:
        raise PackageError('No es pot llegir M00: ' + str(exc)) from exc


def validate(data):
    require(isinstance(data, dict) and set(data) == {'schema_version', 'expedient', 'data_avaluacio'},
            'M00: camps arrel invàlids.')
    require(data['schema_version'] == 'M00-1.0' and nonempty(data['expedient']) and
            valid_date(data['data_avaluacio']), 'M00: capçalera invàlida.')


def evaluate(data):
    lock = load_package(); validate(data)
    packages = []
    for item in lock['fitxers']:
        if item['ruta'] in LOCKS:
            package = json.loads((ROOT / item['ruta']).read_text(encoding='utf-8'))
            module = package.get('modul') or 'M' + item['ruta'].split('paquet-m', 1)[1][:2]
            packages.append({'modul': module, 'versio': package['versio'],
                             'estat': package['estat'], 'lock_sha256': item['sha256']})
    return {'modul': 'M00', 'versio_motor': VERSION, 'mode': 'prototip_no_aprovat',
            'habilitat_per_dictamens': False, 'expedient': data['expedient'],
            'data_avaluacio': data['data_avaluacio'], 'estat': 'resolt', 'paquets': packages,
            'reproduccio': {'entrada_sha256': digest(data), 'paquet_sha256': digest(lock),
                             'motor_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},
            'limits': ['No avalua requisits ni autenticitat de documents.',
                       'No substitueix una aprovació institucional del paquet.']}


def report(result):
    lines = ['# Context de prova — M00', '', '**PROTOTIP NO APROVAT.**', '',
             '- Expedient: ' + result['expedient'], '- Data: ' + result['data_avaluacio'],
             '', '## Paquets fixats', '']
    lines += [f"- {row['modul']} {row['versio']} · {row['estat']} · `{row['lock_sha256']}`" for row in result['paquets']]
    return '\n'.join(lines) + '\n'
