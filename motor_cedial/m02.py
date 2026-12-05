"""M02: generic deterministic validation of reviewed facts and evidence."""
import hashlib
import json
from pathlib import Path
from .m05 import InputError, PackageError, digest, nonempty, require, valid_date

ROOT = Path(__file__).resolve().parents[1]
VERSION = '0.1.0'
DESIGN = 'disseny/M02-fets/'
OBS_KEYS = {'valor', 'estat', 'evidencies', 'revisor', 'data_revisio', 'justificacio'}
STATES = {'verificat', 'declarat', 'desconegut', 'contradictori'}


def load_package(root=ROOT):
    try:
        lock = json.loads((root / 'motor_cedial/paquet-m02.lock.json').read_text(encoding='utf-8'))
        require(lock['modul'] == 'M02' and lock['versio'] == VERSION, 'Paquet M02 incompatible.')
        required = {DESIGN + 'formulari.json', 'motor_cedial/contracte-m02.md'}
        paths = [item['ruta'] for item in lock['fitxers']]
        require(set(paths) == required and len(paths) == len(required), 'Inventari M02 incomplet.')
        for item in lock['fitxers']:
            path = (root / item['ruta']).resolve()
            require(root.resolve() in path.parents and path.is_file() and
                    hashlib.sha256(path.read_bytes()).hexdigest() == item['sha256'],
                    'Paquet M02 modificat: ' + item['ruta'])
        return lock
    except (OSError, KeyError, TypeError, InputError, json.JSONDecodeError) as exc:
        raise PackageError('No es pot llegir M02: ' + str(exc)) from exc


def validate(data):
    required = {'schema_version', 'expedient', 'data_avaluacio', 'unitat', 'evidencies', 'fets'}
    require(isinstance(data, dict) and set(data) == required, 'M02: camps arrel invàlids.')
    require(data['schema_version'] == 'M02-1.0' and nonempty(data['expedient']) and
            valid_date(data['data_avaluacio']), 'M02: capçalera invàlida.')
    unit_keys = {'id', 'solucio', 'versio', 'funcio', 'finalitat', 'context_us'}
    require(isinstance(data['unitat'], dict) and set(data['unitat']) == unit_keys and
            all(nonempty(value) for value in data['unitat'].values()), 'M02: unitat invàlida.')
    require(isinstance(data['evidencies'], list), 'M02: evidències invàlides.')
    evidence_ids = set()
    for evidence in data['evidencies']:
        require(isinstance(evidence, dict) and set(evidence) == {'id', 'referencia', 'localitzador'} and
                all(nonempty(value) for value in evidence.values()) and evidence['id'] not in evidence_ids,
                'M02: evidència invàlida o duplicada.')
        evidence_ids.add(evidence['id'])
    require(isinstance(data['fets'], dict), 'M02: fets invàlids.')
    for name, observation in data['fets'].items():
        require(nonempty(name) and isinstance(observation, dict) and set(observation) <= OBS_KEYS,
                name + ': observació invàlida.')
        state = observation.get('estat')
        require(state in STATES, name + ': estat invàlid.')
        value = observation.get('valor')
        require(state != 'desconegut' or value is None, name + ': desconegut requereix valor nul.')
        links = observation.get('evidencies', [])
        require(isinstance(links, list) and all(isinstance(item, str) and item in evidence_ids for item in links),
                name + ': evidència inexistent.')
        for field in ['revisor', 'justificacio']:
            if field in observation:
                require(nonempty(observation[field]), name + ': metadada buida.')
        if 'data_revisio' in observation:
            require(valid_date(observation['data_revisio']) and
                    observation['data_revisio'] <= data['data_avaluacio'], name + ': data de revisió invàlida.')
        if state == 'verificat':
            require(value is not None and links and all(field in observation for field in
                    ['revisor', 'data_revisio', 'justificacio']), name + ': verificació incompleta.')


def evaluate(data):
    lock = load_package(); validate(data)
    missing = sorted(name for name, observation in data['fets'].items()
                     if observation['estat'] in {'declarat', 'desconegut'})
    conflicts = sorted(name for name, observation in data['fets'].items()
                       if observation['estat'] == 'contradictori')
    state = 'revisio_experta' if conflicts else 'pendent_informacio' if missing else 'resolt'
    return {'modul': 'M02', 'versio_motor': VERSION, 'mode': 'prototip_no_aprovat',
            'habilitat_per_dictamens': False, 'expedient': data['expedient'],
            'data_avaluacio': data['data_avaluacio'], 'unitat': data['unitat'], 'estat': state,
            'fets_validats': sorted(name for name, item in data['fets'].items() if item['estat'] == 'verificat'),
            'mancances': missing, 'contradiccions': conflicts,
            'evidencies': data['evidencies'],
            'reproduccio': {'entrada_sha256': digest(data), 'paquet_sha256': digest(lock),
                            'motor_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},
            'limits': ['M02 valida estructura i estat de coneixement, no contingut jurídic.',
                       'La presència d’una evidència no acredita la seva autenticitat o suficiència.',
                       'Prototip no aprovat: no emet dictamens CEDIAL.']}


def report(result):
    lines = ['# Validació de fets — M02', '', '**PROTOTIP NO APROVAT.**', '',
             '- Expedient: ' + result['expedient'], '- Estat: **' + result['estat'] + '**',
             '- Fets verificats: ' + str(len(result['fets_validats'])),
             '- Mancances: ' + str(len(result['mancances'])),
             '- Contradiccions: ' + str(len(result['contradiccions']))]
    return '\n'.join(lines) + '\n'
