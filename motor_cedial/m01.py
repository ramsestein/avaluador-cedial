"""M01: deterministic admission and scope preparation; no institutional decision."""
import hashlib
import json
from pathlib import Path
from .m05 import InputError, PackageError, digest, nonempty, require, valid_date

ROOT = Path(__file__).resolve().parents[1]
VERSION = '0.1.0'
DESIGN = 'disseny/M01-admissio/'
PHASES = {'idea', 'recerca', 'desenvolupament', 'pilot', 'validacio', 'us_assistencial', 'canvi_substancial'}
REFERRALS = {'privacitat', 'CEIm', 'seguretat', 'arquitectura', 'compres', 'juridic', 'altre'}


def load_package(root=ROOT):
    try:
        lock = json.loads((root / 'motor_cedial/paquet-m01.lock.json').read_text(encoding='utf-8'))
        require(lock['modul'] == 'M01' and lock['versio'] == VERSION, 'Paquet M01 incompatible.')
        required = {DESIGN + 'formulari.json', 'motor_cedial/contracte-m01.md'}
        paths = [item['ruta'] for item in lock['fitxers']]
        require(set(paths) == required and len(paths) == len(required), 'Inventari M01 incomplet.')
        for item in lock['fitxers']:
            path = (root / item['ruta']).resolve()
            require(root.resolve() in path.parents and path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == item['sha256'], 'Paquet M01 modificat: ' + item['ruta'])
        return lock
    except (OSError, KeyError, TypeError, InputError, json.JSONDecodeError) as exc:
        raise PackageError('No es pot llegir M01: ' + str(exc)) from exc


def validate(data):
    required = {'schema_version', 'expedient', 'data_avaluacio', 'unitat', 'fase', 'sollicitant', 'responsables', 'conflictes_interes', 'derivacions_inicials', 'evidencies'}
    require(isinstance(data, dict) and set(data) == required, 'M01: camps arrel invàlids.')
    require(data['schema_version'] == 'M01-1.0' and nonempty(data['expedient']) and valid_date(data['data_avaluacio']), 'M01: capçalera invàlida.')
    unit_keys = {'id', 'solucio', 'versio', 'funcio', 'finalitat', 'context_us'}
    require(isinstance(data['unitat'], dict) and set(data['unitat']) == unit_keys and all(nonempty(value) for value in data['unitat'].values()), 'M01: unitat invàlida.')
    require(data['fase'] in PHASES and nonempty(data['sollicitant']), 'M01: fase o sol·licitant invàlid.')
    require(isinstance(data['responsables'], list) and data['responsables'] and all(nonempty(value) for value in data['responsables']), 'M01: responsables invàlids.')
    require(isinstance(data['conflictes_interes'], list) and all(nonempty(value) for value in data['conflictes_interes']), 'M01: conflictes d’interès invàlids.')
    require(isinstance(data['derivacions_inicials'], list) and all(value in REFERRALS for value in data['derivacions_inicials']), 'M01: derivacions invàlides.')
    require(isinstance(data['evidencies'], list), 'M01: evidències invàlides.')
    ids = set()
    for item in data['evidencies']:
        require(isinstance(item, dict) and set(item) == {'id', 'referencia', 'localitzador'} and all(nonempty(value) for value in item.values()) and item['id'] not in ids, 'M01: evidència invàlida o duplicada.')
        ids.add(item['id'])


def evaluate(data):
    lock = load_package(); validate(data); missing = []
    if not data['unitat']['funcio'].strip() or not data['unitat']['finalitat'].strip() or not data['unitat']['context_us'].strip(): missing.append('objecte_avaluacio')
    if not data['conflictes_interes']: missing.append('declaracio_conflictes_interes')
    state = 'pendent_informacio' if missing else 'resolt'
    return {'modul': 'M01', 'versio_motor': VERSION, 'mode': 'prototip_no_aprovat', 'habilitat_per_dictamens': False, 'expedient': data['expedient'], 'data_avaluacio': data['data_avaluacio'], 'unitat': data['unitat'], 'estat': state, 'abast_cedial': 'pendent_acceptacio_institucional', 'objecte_avaluacio': {'fase': data['fase'], 'sollicitant': data['sollicitant'], 'responsables': data['responsables']}, 'derivacions_inicials': data['derivacions_inicials'], 'mancances': missing, 'conflictes_interes': data['conflictes_interes'], 'reproduccio': {'entrada_sha256': digest(data), 'paquet_sha256': digest(lock), 'motor_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}, 'limits': ['M01 no és una decisió d’admissió del CEDIAL.', 'No resol conflictes d’interès: els registra perquè s’apliqui abstenció o revisió institucional.', 'Prototip no aprovat: no emet dictàmens.']}


def report(result):
    return '# Preparació d’expedient — M01\n\n**PROTOTIP NO APROVAT.**\n\n- Expedient: ' + result['expedient'] + '\n- Estat: **' + result['estat'] + '**\n- Abast: **' + result['abast_cedial'] + '**\n'
