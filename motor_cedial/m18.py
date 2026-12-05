"""M18: seguiment determinista i obertura de tasques, sense recalcul automàtic."""
import hashlib, json
from pathlib import Path
from .m05 import InputError, PackageError, digest, nonempty, require, valid_date

ROOT = Path(__file__).resolve().parents[1]; VERSION = '0.1.0'; DESIGN = 'disseny/M18-seguiment/'

def load_package(root=ROOT):
    try:
        lock = json.loads((root / 'motor_cedial/paquet-m18.lock.json').read_text(encoding='utf-8')); require(lock['modul'] == 'M18' and lock['versio'] == VERSION, 'Paquet M18 incompatible.')
        required = {DESIGN + 'formulari.json', DESIGN + 'taules-decisio.json', 'motor_cedial/contracte-m18.md'}; paths = [row['ruta'] for row in lock['fitxers']]
        require(set(paths) == required and len(paths) == len(required), 'Inventari M18 incomplet.')
        for row in lock['fitxers']:
            path = (root / row['ruta']).resolve(); require(root.resolve() in path.parents and path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == row['sha256'], 'Paquet M18 modificat: ' + row['ruta'])
        return lock
    except (OSError, KeyError, TypeError, InputError, json.JSONDecodeError) as exc: raise PackageError('No es pot llegir M18: ' + str(exc)) from exc

def _list(value, keys, label):
    require(isinstance(value, list), 'M18: ' + label + ' ha de ser una llista.')
    ids = set()
    for row in value:
        require(isinstance(row, dict) and set(row) == set(keys) and nonempty(row['id']) and row['id'] not in ids, 'M18: ' + label + ' invàlid o duplicat.')
        ids.add(row['id'])
    return ids

def validate(data):
    required = {'schema_version', 'expedient', 'data_avaluacio', 'decisio_m17', 'condicions', 'incidents', 'canvis', 'fonts_noves'}
    require(isinstance(data, dict) and set(data) == required, 'M18: camps arrel invàlids.')
    require(data['schema_version'] == 'M18-1.0' and nonempty(data['expedient']) and valid_date(data['data_avaluacio']), 'M18: capçalera invàlida.')
    decision = data['decisio_m17']; require(isinstance(decision, dict) and set(decision) == {'estat', 'proposta_id', 'versio'} and decision['estat'] in {'pendent', 'registre_preparat', 'favorable', 'favorable_amb_condicions', 'no_favorable'} and nonempty(decision['proposta_id']) and nonempty(decision['versio']), 'M18: decisió M17 invàlida.')
    _list(data['condicions'], {'id', 'text', 'termini', 'estat'}, 'condicions')
    _list(data['incidents'], {'id', 'gravetat', 'descripcio', 'estat'}, 'incidents')
    _list(data['canvis'], {'id', 'tipus', 'descripcio', 'data'}, 'canvis')
    _list(data['fonts_noves'], {'id', 'versio', 'estat'}, 'fonts_noves')
    for row in data['condicions']: require(nonempty(row['text']) and valid_date(row['termini']) and row['estat'] in {'oberta', 'en_curs', 'tancada'}, 'M18: condició invàlida.')
    for row in data['incidents']: require(row['gravetat'] in {'baixa', 'mitjana', 'alta', 'critica'} and nonempty(row['descripcio']) and row['estat'] in {'obert', 'en_curs', 'tancat'}, 'M18: incident invàlid.')
    for row in data['canvis']: require(nonempty(row['tipus']) and nonempty(row['descripcio']) and valid_date(row['data']) and row['data'] <= data['data_avaluacio'], 'M18: canvi invàlid.')
    for row in data['fonts_noves']: require(nonempty(row['versio']) and row['estat'] in {'pendent_revisio', 'revisada', 'aprovada'}, 'M18: font nova invàlida.')

def evaluate(data):
    lock = load_package(); validate(data); tasks = []
    for row in data['condicions']:
        if row['estat'] != 'tancada': tasks.append({'id': 'COND-' + row['id'], 'tipus': 'seguiment_condicio', 'origen': row['id']})
    for label, rows, task_type in [('incidents', data['incidents'], 'reavaluacio_incident'), ('canvis', data['canvis'], 'reavaluacio_canvi'), ('fonts_noves', data['fonts_noves'], 'revisio_font')]:
        for row in rows: tasks.append({'id': label.upper() + '-' + row['id'], 'tipus': task_type, 'origen': row['id']})
    tasks.sort(key=lambda row: (row['tipus'], row['id']))
    need = bool(tasks)
    return {'modul': 'M18', 'versio_motor': VERSION, 'mode': 'prototip_no_aprovat', 'habilitat_per_dictamens': False, 'expedient': data['expedient'], 'data_avaluacio': data['data_avaluacio'], 'estat': 'reavaluacio_requerida' if need else 'seguiment_actiu', 'tasques_seguiment': tasks, 'necessitat_nova_avaluacio': need, 'recalcul_automatic': False, 'reproduccio': {'entrada_sha256': digest(data), 'paquet_sha256': digest(lock), 'motor_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}, 'limits': ['M18 obre tasques però no recalcula classificacions o obligacions.', 'Una font nova requereix revisió, adaptació, versionat i aprovació del paquet.', 'Prototip no aprovat.']}

def report(result):
    return '# Seguiment i reavaluació — M18\n\n**PROTOTIP NO APROVAT.**\n\n- Expedient: ' + result['expedient'] + '\n- Estat: **' + result['estat'] + '**\n- Tasques: **' + str(len(result['tasques_seguiment'])) + '**\n'
