"""M15: verificació determinista de cobertura d'evidències, sense interpretació normativa."""
from copy import deepcopy
import hashlib, json
from pathlib import Path
from . import m14
from .m05 import InputError, PackageError, digest, nonempty, require, valid_date

ROOT = Path(__file__).resolve().parents[1]
VERSION = '0.2.0'
DESIGN = 'disseny/M15-evidencies/'

def load_package(root=ROOT):
    try:
        lock = json.loads((root / 'motor_cedial/paquet-m15.lock.json').read_text(encoding='utf-8'))
        require(lock['modul'] == 'M15' and lock['versio'] == VERSION, 'Paquet M15 incompatible.')
        required = {DESIGN + 'formulari.json', DESIGN + 'taules-decisio.json', 'motor_cedial/contracte-m15.md',
                    'motor_cedial/paquet-m14.lock.json'}
        paths = [row['ruta'] for row in lock['fitxers']]
        require(set(paths) == required and len(paths) == len(required), 'Inventari M15 incomplet.')
        for row in lock['fitxers']:
            path = (root / row['ruta']).resolve()
            require(root.resolve() in path.parents and path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == row['sha256'], 'Paquet M15 modificat: ' + row['ruta'])
        return lock
    except (OSError, KeyError, TypeError, InputError, json.JSONDecodeError) as exc:
        raise PackageError('No es pot llegir M15: ' + str(exc)) from exc

def _unit(value):
    keys = {'id', 'solucio', 'versio', 'funcio', 'finalitat', 'context_us'}
    return isinstance(value, dict) and set(value) == keys and all(nonempty(item) for item in value.values())

def validate(data):
    required = {'schema_version', 'expedient', 'data_avaluacio', 'unitat', 'entrada_m14', 'resultat_m14_sha256', 'evidencies', 'revisions', 'derivacions'}
    require(isinstance(data, dict) and set(data) == required, 'M15: camps arrel invàlids.')
    require(data['schema_version'] == 'M15-2.0' and nonempty(data['expedient']) and valid_date(data['data_avaluacio']) and _unit(data['unitat']), 'M15: capçalera o unitat invàlida.')
    m14.validate(data['entrada_m14'])
    require(data['data_avaluacio'] >= data['entrada_m14']['data_avaluacio'], 'M15 no pot precedir M14.')
    sha = data['resultat_m14_sha256']
    require(isinstance(sha, str) and len(sha) == 64 and all(c in '0123456789abcdef' for c in sha), 'M15: empremta M14 invàlida.')
    require(isinstance(data['evidencies'], list) and isinstance(data['revisions'], list) and isinstance(data['derivacions'], list), 'M15: llistes requerides.')
    evidence_ids = set()
    for row in data['evidencies']:
        require(isinstance(row, dict) and set(row) == {'id', 'referencia', 'localitzador'} and all(nonempty(item) for item in row.values()) and row['id'] not in evidence_ids, 'M15: evidència invàlida o duplicada.')
        evidence_ids.add(row['id'])
    revision_ids = set()
    for row in data['revisions']:
        require(isinstance(row, dict) and set(row) == {'obligacio_id', 'estat', 'revisor', 'data', 'justificacio', 'evidencies'}, 'M15: revisió invàlida.')
        require(nonempty(row['obligacio_id']) and row['obligacio_id'] not in revision_ids and row['estat'] in {'conforme', 'no_conforme', 'pendent', 'no_verificable'} and nonempty(row['revisor']) and valid_date(row['data']) and row['data'] <= data['data_avaluacio'] and nonempty(row['justificacio']) and isinstance(row['evidencies'], list) and all(isinstance(item, str) and item in evidence_ids for item in row['evidencies']), 'M15: revisió incompleta o inconsistent.')
        revision_ids.add(row['obligacio_id'])
    derivation_ids = set()
    for row in data['derivacions']:
        require(isinstance(row, dict) and set(row) == {'id', 'destinatari', 'motiu', 'estat'} and nonempty(row['id']) and row['id'] not in derivation_ids and nonempty(row['destinatari']) and nonempty(row['motiu']) and row['estat'] in {'oberta', 'en_curs', 'tancada'}, 'M15: derivació invàlida.')
        derivation_ids.add(row['id'])

def validate_obligations(obligations):
    """Les obligacions arriben de la matriu M14 recalculada; es revalida la seva forma."""
    require(isinstance(obligations, list), 'M15: matriu M14 invàlida.')
    obligation_ids = set()
    for row in obligations:
        require(isinstance(row, dict) and set(row) == {'id', 'subjecte', 'criteri_acceptacio', 'evidencies_requerides', 'estat_aplicabilitat'}, 'M15: obligació invàlida.')
        require(nonempty(row['id']) and row['id'] not in obligation_ids and nonempty(row['subjecte']) and nonempty(row['criteri_acceptacio']), 'M15: identificació d’obligació invàlida.')
        require(row['estat_aplicabilitat'] in {'aplicable', 'no_aplicable', 'pendent_informacio', 'fora_cobertura'} and isinstance(row['evidencies_requerides'], list) and all(nonempty(item) for item in row['evidencies_requerides']), 'M15: aplicabilitat o evidències requerides invàlides.')
        obligation_ids.add(row['id'])
    return obligation_ids

def verify(obligations, revisions):
    """Contrasta cada obligació amb la seva revisió. Retorna files, mancances i conflictes."""
    by_revision = {row['obligacio_id']: row for row in revisions}
    rows, missing, conflicts = [], [], []
    for obligation in obligations:
        oid = obligation['id']; revision = by_revision.get(oid)
        state = obligation['estat_aplicabilitat']
        reason = 'obligació no aplicable dins l’entrada' if state in {'no_aplicable', 'fora_cobertura'} else ''
        if state == 'pendent_informacio':
            result = 'pendent_informacio'; missing.append(oid); reason = 'aplicabilitat pendent'
        elif state == 'aplicable' and revision is None:
            result = 'pendent_informacio'; missing.append(oid); reason = 'falta revisió'
        elif state == 'aplicable' and revision['estat'] == 'conforme':
            required = set(obligation['evidencies_requerides'])
            if not required.issubset(revision['evidencies']):
                result = 'pendent_informacio'; missing.append(oid); reason = 'falta evidència requerida'
            else:
                result = 'conforme'; reason = revision['justificacio']
        elif state == 'aplicable' and revision['estat'] == 'no_conforme':
            result = 'revisio_experta'; conflicts.append(oid); reason = revision['justificacio']
        elif state == 'aplicable':
            result = 'pendent_informacio'; missing.append(oid); reason = revision['justificacio']
        else:
            result = 'no_aplicable'
        rows.append({'obligacio_id': oid, 'resultat': result, 'motiu': reason})
    return rows, missing, conflicts

def evaluate(data):
    lock = load_package(); validate(data)
    upstream = m14.evaluate(data['entrada_m14'])
    require(digest(upstream) == data['resultat_m14_sha256'], 'M15: empremta M14 diferent del resultat recalculat.')
    data = deepcopy(data)
    rows, missing, conflicts = [], [], []
    if data['expedient'] != upstream['expedient'] or data['unitat'] != upstream['unitat']:
        conflicts.append('unitat_o_expedient')
    if upstream['estat'] != 'resolt' or not upstream['matriu_obligacions']:
        # Sense matriu M14 resolta no hi ha obligacions a verificar; les revisions aportades no s’utilitzen.
        missing.append('matriu_obligacions_m14')
    else:
        obligation_ids = validate_obligations(upstream['matriu_obligacions'])
        require({row['obligacio_id'] for row in data['revisions']} <= obligation_ids, 'M15: revisió d’una obligació que no és a la matriu M14.')
        rows, row_missing, row_conflicts = verify(upstream['matriu_obligacions'], data['revisions'])
        missing += row_missing; conflicts += row_conflicts
    if conflicts:
        state = 'revisio_experta'
    elif missing or any(row['resultat'] not in {'conforme', 'no_aplicable'} for row in rows):
        state = 'pendent_informacio'
    else:
        state = 'resolt'
    return {'modul': 'M15', 'versio_motor': VERSION, 'mode': 'prototip_no_aprovat', 'habilitat_per_dictamens': False,
            'expedient': data['expedient'], 'data_avaluacio': data['data_avaluacio'], 'unitat': data['unitat'],
            'estat': state, 'estat_compliment': 'conforme' if state == 'resolt' else state,
            'verificacions': rows, 'mancances_materials': sorted(set(missing)), 'conflictes': sorted(set(conflicts)),
            'derivacions': data['derivacions'], 'bloqueig_resolutiu': state != 'resolt',
            'resultat_m14': upstream, 'resultat_m14_sha256': digest(upstream),
            'reproduccio': {'entrada_sha256': digest(data), 'paquet_sha256': digest(lock), 'motor_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},
            'limits': ['M15 no interpreta normativa ni crea obligacions.', 'Les obligacions provenen de la matriu M14 recalculada; no s’accepten obligacions escrites a l’entrada.', 'No es pot declarar conformitat sense una matriu M14 aplicable.', 'Prototip no aprovat: no emet dictàmens.']}

def report(result):
    return '# Verificació d’evidències — M15\n\n**PROTOTIP NO APROVAT.**\n\n- Expedient: ' + result['expedient'] + '\n- Estat: **' + result['estat'] + '**\n- Mancances materials: **' + str(len(result['mancances_materials'])) + '**\n'
