"""M17: registre formal de validació institucional, sense decisió automàtica."""
import hashlib, json
from pathlib import Path
from .m05 import InputError, PackageError, digest, nonempty, require, valid_date

ROOT = Path(__file__).resolve().parents[1]; VERSION = '0.1.0'; DESIGN = 'disseny/M17-validacio/'

def load_package(root=ROOT):
    try:
        lock = json.loads((root / 'motor_cedial/paquet-m17.lock.json').read_text(encoding='utf-8')); require(lock['modul'] == 'M17' and lock['versio'] == VERSION, 'Paquet M17 incompatible.')
        required = {DESIGN + 'formulari.json', DESIGN + 'taules-decisio.json', 'motor_cedial/contracte-m17.md'}; paths = [row['ruta'] for row in lock['fitxers']]
        require(set(paths) == required and len(paths) == len(required), 'Inventari M17 incomplet.')
        for row in lock['fitxers']:
            path = (root / row['ruta']).resolve(); require(root.resolve() in path.parents and path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == row['sha256'], 'Paquet M17 modificat: ' + row['ruta'])
        return lock
    except (OSError, KeyError, TypeError, InputError, json.JSONDecodeError) as exc: raise PackageError('No es pot llegir M17: ' + str(exc)) from exc

def validate(data):
    required = {'schema_version', 'expedient', 'data_avaluacio', 'proposta_id', 'deliberacio', 'participants', 'abstencions', 'decisio_institucional', 'condicions'}
    require(isinstance(data, dict) and set(data) == required, 'M17: camps arrel invàlids.')
    require(data['schema_version'] == 'M17-1.0' and nonempty(data['expedient']) and valid_date(data['data_avaluacio']) and nonempty(data['proposta_id']), 'M17: capçalera invàlida.')
    require(isinstance(data['deliberacio'], dict) and isinstance(data['participants'], list) and all(nonempty(x) for x in data['participants']) and isinstance(data['abstencions'], list) and all(nonempty(x) for x in data['abstencions']) and isinstance(data['condicions'], list), 'M17: deliberació o participants invàlids.')
    decision = data['decisio_institucional']; require(isinstance(decision, dict) and set(decision) == {'estat', 'data', 'responsable', 'justificacio', 'signatura'} and decision['estat'] in {'pendent', 'favorable', 'favorable_amb_condicions', 'no_favorable'}, 'M17: decisió invàlida.')
    if decision['estat'] != 'pendent':
        require(valid_date(decision['data']) and decision['data'] <= data['data_avaluacio'] and nonempty(decision['responsable']) and nonempty(decision['justificacio']) and nonempty(decision['signatura']), 'M17: decisió adoptada incompleta.')

def evaluate(data):
    lock = load_package(); validate(data); decision = data['decisio_institucional']; adopted = decision['estat'] != 'pendent'
    state = 'registre_preparat' if adopted else 'pendent_informacio'
    return {'modul': 'M17', 'versio_motor': VERSION, 'mode': 'institucional_no_automatitzable', 'habilitat_per_dictamens': False, 'expedient': data['expedient'], 'data_avaluacio': data['data_avaluacio'], 'estat': state, 'decisio_registrada': decision['estat'], 'registre': {'proposta_id': data['proposta_id'], 'deliberacio': data['deliberacio'], 'participants': data['participants'], 'abstencions': data['abstencions'], 'condicions': data['condicions']}, 'reproduccio': {'entrada_sha256': digest(data), 'paquet_sha256': digest(lock), 'motor_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}, 'limits': ['M17 no adopta ni recomana la decisió.', 'El registre no substitueix signatura, acta ni procediment institucional.', 'Prototip no aprovat.']}

def report(result):
    return '# Validació institucional — M17\n\n**DECISIÓ NO AUTOMATITZABLE.**\n\n- Expedient: ' + result['expedient'] + '\n- Estat del registre: **' + result['estat'] + '**\n- Decisió registrada: **' + result['decisio_registrada'] + '**\n'
