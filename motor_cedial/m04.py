"""M04: deterministic actor/role inventory; no legal role inference."""
import hashlib
import json
from pathlib import Path
from .m05 import InputError, PackageError, digest, nonempty, require, valid_date

ROOT = Path(__file__).resolve().parents[1]
VERSION = '0.3.0'
DESIGN = 'disseny/M04-actors-rols/'
STATES = {'verificat', 'declarat', 'desconegut', 'contradictori'}
REGIMES = {'MDR', 'AI_ACT', 'COMU'}


def load_package(root=ROOT):
    try:
        lock = json.loads((root / 'motor_cedial/paquet-m04.lock.json').read_text(encoding='utf-8'))
        require(lock['modul'] == 'M04' and lock['versio'] == VERSION, 'Paquet M04 incompatible.')
        required = {DESIGN + 'formulari.json', DESIGN + 'criteris-rols.json', 'motor_cedial/contracte-m04.md', 'disseny/decisions/P-M04-001-rols.md', 'disseny/decisions/P-SCOPE-001-software-mdr-only.md'}
        paths = [item['ruta'] for item in lock['fitxers']]
        require(set(paths) == required and len(paths) == len(required), 'Inventari M04 incomplet.')
        for item in lock['fitxers']:
            path = (root / item['ruta']).resolve()
            require(root.resolve() in path.parents and path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == item['sha256'], 'Paquet M04 modificat: ' + item['ruta'])
        return lock
    except (OSError, KeyError, TypeError, InputError, json.JSONDecodeError) as exc:
        raise PackageError('No es pot llegir M04: ' + str(exc)) from exc


def _review(value, name, evidence_ids, evaluation_date):
    require(isinstance(value, dict) and set(value) <= {'estat', 'evidencies', 'revisor', 'data_revisio', 'justificacio'}, name + ': revisió invàlida.')
    state = value.get('estat')
    require(state in STATES, name + ': estat invàlid.')
    links = value.get('evidencies', [])
    require(isinstance(links, list) and all(isinstance(item, str) and item in evidence_ids for item in links), name + ': evidència inexistent.')
    if 'revisor' in value: require(nonempty(value['revisor']), name + ': revisor buit.')
    if 'justificacio' in value: require(nonempty(value['justificacio']), name + ': justificació buida.')
    if 'data_revisio' in value: require(valid_date(value['data_revisio']) and value['data_revisio'] <= evaluation_date, name + ': data invàlida.')
    if state == 'verificat': require(links and all(key in value for key in ['revisor', 'data_revisio', 'justificacio']), name + ': revisió incompleta.')


def validate(data):
    criteria = json.loads((ROOT / DESIGN / 'criteris-rols.json').read_text(encoding='utf-8'))['regims']
    required = {'schema_version', 'expedient', 'data_avaluacio', 'unitat', 'actors', 'evidencies', 'rols'}
    require(isinstance(data, dict) and set(data) == required, 'M04: camps arrel invàlids.')
    require(data['schema_version'] == 'M04-1.0' and nonempty(data['expedient']) and valid_date(data['data_avaluacio']), 'M04: capçalera invàlida.')
    unit_keys = {'id', 'solucio', 'versio', 'funcio', 'finalitat', 'context_us'}
    require(isinstance(data['unitat'], dict) and set(data['unitat']) == unit_keys and all(nonempty(value) for value in data['unitat'].values()), 'M04: unitat invàlida.')
    require(isinstance(data['evidencies'], list), 'M04: evidències invàlides.')
    evidence_ids = set()
    for item in data['evidencies']:
        require(isinstance(item, dict) and set(item) == {'id', 'referencia', 'localitzador'} and all(nonempty(value) for value in item.values()) and item['id'] not in evidence_ids, 'M04: evidència invàlida o duplicada.')
        evidence_ids.add(item['id'])
    require(isinstance(data['actors'], list) and isinstance(data['rols'], list), 'M04: actors o rols invàlids.')
    actor_ids = set()
    for actor in data['actors']:
        require(isinstance(actor, dict) and set(actor) == {'id', 'nom', 'entitat_juridica', 'pais', 'activitats', 'revisio'} and actor['id'] not in actor_ids and all(nonempty(actor[key]) for key in ['id', 'nom', 'entitat_juridica', 'pais']), 'M04: actor invàlid o duplicat.')
        actor_ids.add(actor['id']); require(isinstance(actor['activitats'], list) and actor['activitats'] and all(nonempty(item) for item in actor['activitats']), 'M04: activitats d’actor invàlides.')
        _review(actor['revisio'], 'actor.' + actor['id'], evidence_ids, data['data_avaluacio'])
    role_ids = set()
    for index, role in enumerate(data['rols']):
        require(isinstance(role, dict) and set(role) == {'actor_id', 'regim', 'rol', 'activitat_sustentadora', 'evidencies', 'revisio'} and role['actor_id'] in actor_ids and role['regim'] in REGIMES and role['rol'] in criteria[role['regim']] and nonempty(role['activitat_sustentadora']), 'M04: rol invàlid per al règim.')
        key = (role['actor_id'], role['regim'], role['rol'])
        require(key not in role_ids, 'M04: rol duplicat.'); role_ids.add(key)
        require(isinstance(role['evidencies'], list) and all(isinstance(item, str) and item in evidence_ids for item in role['evidencies']), 'M04: evidència de rol invàlida.')
        _review(role['revisio'], 'rol.' + str(index), evidence_ids, data['data_avaluacio'])
        require(role['revisio']['estat'] != 'verificat' or bool(role['evidencies']), 'M04: rol verificat sense evidència sustentadora.')


def evaluate(data):
    lock = load_package(); validate(data); actor_states = {actor['id']: actor['revisio']['estat'] for actor in data['actors']}
    pending = []; conflicts = []; reviewed = []
    for index, role in enumerate(data['rols']):
        state = role['revisio']['estat']
        if state == 'contradictori' or actor_states[role['actor_id']] == 'contradictori': conflicts.append(index)
        elif state in {'declarat', 'desconegut'} or actor_states[role['actor_id']] in {'declarat', 'desconegut'}: pending.append(index)
        elif state == 'verificat' and actor_states[role['actor_id']] == 'verificat': reviewed.append(index)
    actors_without_role = [a['id'] for a in data['actors'] if not any(r['actor_id'] == a['id'] for r in data['rols'])]
    actor_conflicts = [a['id'] for a in data['actors'] if a['revisio']['estat'] == 'contradictori']
    status = 'revisio_experta' if conflicts or actor_conflicts else 'pendent_informacio' if pending or actors_without_role or not data['actors'] or not data['rols'] else 'resolt'
    reviewed_roles = [data['rols'][i] for i in reviewed]
    criteria = json.loads((ROOT / DESIGN / 'criteris-rols.json').read_text(encoding='utf-8'))['regims']
    transfer = {
        'M07': {'rols_producte': [r for r in reviewed_roles if r['regim'] == 'MDR'], 'pendent': ['Revisar cobertura de fabricant, responsabilitats i via amb M06; no convertir automàticament en rol_revisat.']},
        'M09': {'rols_ia': [r for r in reviewed_roles if r['regim'] == 'AI_ACT'], 'pendent': ['Completar mercat, establiment, lloc d’ús de sortides i exclusions; els rols no resolen actors_i_territori_revisats.']},
        'M13': {'rols_ia': [r for r in reviewed_roles if r['regim'] == 'AI_ACT'], 'pendent': ['Delimitar separadament sistema i models; no inferir proveïdor GPAI només per integració.']},
        'M14': {'rols_revisats': reviewed_roles, 'pendent': ['Completar fase, dates, M07/M10–M13 i paquet d’obligacions aprovat.']}
    }
    return {'modul': 'M04', 'versio_motor': VERSION, 'mode': 'prototip_no_aprovat', 'habilitat_per_dictamens': False, 'expedient': data['expedient'], 'data_avaluacio': data['data_avaluacio'], 'unitat': data['unitat'], 'estat': status, 'actors': data['actors'], 'actors_sense_rol': actors_without_role, 'actors_contradictoris': actor_conflicts, 'rols_revisats': reviewed_roles, 'rols_pendents': pending, 'rols_contradictoris': conflicts, 'fonts_rols': [{'actor_id': r['actor_id'], 'regim': r['regim'], 'rol': r['rol'], **criteria[r['regim']][r['rol']]} for r in reviewed_roles], 'traspassos': transfer, 'seguent_modul': ['M07', 'M09', 'M13', 'M14'], 'reproduccio': {'entrada_sha256': digest(data), 'paquet_sha256': digest(lock), 'motor_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}, 'limits': ['M04 no atribueix un rol jurídic només per una declaració.', 'M04 no determina obligacions.', 'Resolt valida les files aportades; no acredita exhaustivitat de tots els rols possibles.', 'Prototip no aprovat: no emet dictàmens CEDIAL.']}


def report(result):
    return '# Inventari d’actors i rols — M04\n\n**PROTOTIP NO APROVAT.**\n\n- Expedient: ' + result['expedient'] + '\n- Estat: **' + result['estat'] + '**\n- Rols revisats: **' + str(len(result['rols_revisats'])) + '**\n'
