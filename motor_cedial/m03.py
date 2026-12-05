"""M03: deterministic review of prior classifications; no automatic reuse."""
import hashlib
import json
from pathlib import Path
from .m05 import InputError, PackageError, digest, nonempty, require, valid_date

ROOT = Path(__file__).resolve().parents[1]
VERSION = '0.1.0'
DESIGN = 'disseny/M03-classificacions-previes/'
FACTS = {'mateixa_unitat', 'mateix_context', 'mateix_regim', 'emissor_identificat', 'canvis_materials'}


def load_package(root=ROOT):
    try:
        lock = json.loads((root / 'motor_cedial/paquet-m03.lock.json').read_text(encoding='utf-8'))
        require(lock['modul'] == 'M03' and lock['versio'] == VERSION, 'Paquet M03 incompatible.')
        required = {DESIGN + 'formulari.json', 'motor_cedial/contracte-m03.md'}
        paths = [item['ruta'] for item in lock['fitxers']]
        require(set(paths) == required and len(paths) == len(required), 'Inventari M03 incomplet.')
        for item in lock['fitxers']:
            path = (root / item['ruta']).resolve()
            require(root.resolve() in path.parents and path.is_file() and
                    hashlib.sha256(path.read_bytes()).hexdigest() == item['sha256'],
                    'Paquet M03 modificat: ' + item['ruta'])
        return lock, json.loads((root / (DESIGN + 'formulari.json')).read_text(encoding='utf-8'))['preguntes']
    except (OSError, KeyError, TypeError, InputError, json.JSONDecodeError) as exc:
        raise PackageError('No es pot llegir M03: ' + str(exc)) from exc


def validate(data, questions=None):
    if questions is None:
        _, questions = load_package()
    required = {'schema_version', 'expedient', 'data_avaluacio', 'unitat', 'classificacio_previa', 'evidencies', 'fets'}
    require(isinstance(data, dict) and set(data) == required, 'M03: camps arrel invàlids.')
    require(data['schema_version'] == 'M03-1.0' and nonempty(data['expedient']) and valid_date(data['data_avaluacio']), 'M03: capçalera invàlida.')
    unit_keys = {'id', 'solucio', 'versio', 'funcio', 'finalitat', 'context_us'}
    require(isinstance(data['unitat'], dict) and set(data['unitat']) == unit_keys and all(nonempty(value) for value in data['unitat'].values()), 'M03: unitat invàlida.')
    previous_keys = {'id', 'regim', 'categoria', 'emissor', 'data', 'document', 'versio', 'unitat', 'justificacio'}
    previous = data['classificacio_previa']
    require(isinstance(previous, dict) and set(previous) == previous_keys and all(nonempty(previous[key]) for key in previous_keys - {'unitat'}), 'M03: classificació prèvia invàlida.')
    require(valid_date(previous['data']) and isinstance(previous['unitat'], dict) and set(previous['unitat']) == unit_keys and all(nonempty(value) for value in previous['unitat'].values()), 'M03: unitat prèvia invàlida.')
    require(isinstance(data['evidencies'], list), 'M03: evidències invàlides.')
    ids = set()
    for evidence in data['evidencies']:
        require(isinstance(evidence, dict) and set(evidence) == {'id', 'referencia', 'localitzador'} and all(nonempty(value) for value in evidence.values()) and evidence['id'] not in ids, 'M03: evidència invàlida o duplicada.')
        ids.add(evidence['id'])
    require(isinstance(data['fets'], dict) and set(data['fets']) <= FACTS, 'M03: fet desconegut.')
    for name, observation in data['fets'].items():
        require(isinstance(observation, dict) and set(observation) <= {'valor', 'estat', 'evidencies', 'revisor', 'data_revisio', 'justificacio'} and observation.get('estat') in {'verificat', 'declarat', 'desconegut', 'contradictori'}, name + ': observació invàlida.')
        value = observation.get('valor')
        require(value is None or type(value) is bool, name + ': valor invàlid.')
        require(observation['estat'] != 'desconegut' or value is None, name + ': desconegut requereix null.')
        links = observation.get('evidencies', [])
        require(isinstance(links, list) and all(isinstance(item, str) and item in ids for item in links), name + ': evidència inexistent.')
        if observation['estat'] == 'verificat':
            require(value is not None and links and all(key in observation for key in ['revisor', 'data_revisio', 'justificacio']) and nonempty(observation['revisor']) and nonempty(observation['justificacio']) and valid_date(observation['data_revisio']) and observation['data_revisio'] <= data['data_avaluacio'], name + ': verificació incompleta.')


def evaluate(data):
    lock, questions = load_package(); validate(data, questions)
    used = {}; missing = []; conflicts = []
    for name in FACTS:
        observation = data['fets'].get(name, {'valor': None, 'estat': 'desconegut'})
        used[name] = observation
        if observation['estat'] in {'desconegut', 'declarat'}:
            missing.append(name)
        elif observation['estat'] == 'contradictori' or (name == 'canvis_materials' and observation['valor'] is True):
            conflicts.append(name)
    same_unit = data['classificacio_previa']['unitat'] == data['unitat']
    if not same_unit:
        conflicts.append('unitat_documental')
    state = 'revisio_experta' if conflicts else 'pendent_informacio' if missing else 'resolt'
    reusable = []
    if state == 'resolt' and all(used[name]['valor'] is True for name in ['mateixa_unitat', 'mateix_context', 'mateix_regim', 'emissor_identificat']) and used['canvis_materials']['valor'] is False:
        reusable = [data['classificacio_previa']['regim'] + ':' + data['classificacio_previa']['categoria']]
    return {'modul': 'M03', 'versio_motor': VERSION, 'mode': 'prototip_no_aprovat', 'habilitat_per_dictamens': False, 'expedient': data['expedient'], 'data_avaluacio': data['data_avaluacio'], 'unitat': data['unitat'], 'estat': state, 'dimensions_reutilitzables': reusable, 'fets_utilitzats': used, 'mancances': sorted(set(missing)), 'contradiccions': sorted(set(conflicts)), 'classificacio_previa': data['classificacio_previa'], 'reproduccio': {'entrada_sha256': digest(data), 'paquet_sha256': digest(lock), 'motor_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}, 'limits': ['Una classificació prèvia no substitueix la revisió actual.', 'La reutilització queda limitada a la dimensió, règim i versió comprovats.', 'Prototip no aprovat: no emet dictàmens CEDIAL.']}


def report(result):
    return '# Revisió de classificació prèvia — M03\n\n**PROTOTIP NO APROVAT.**\n\n- Expedient: ' + result['expedient'] + '\n- Estat: **' + result['estat'] + '**\n- Dimensions potencialment reutilitzables: **' + (', '.join(result['dimensions_reutilitzables']) or 'cap') + '**\n'
