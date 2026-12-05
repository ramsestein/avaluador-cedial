"""M16: preparació guardada d'una proposta; mai decisió institucional."""
from copy import deepcopy
import hashlib, json
from pathlib import Path
from . import m15
from .m05 import InputError, PackageError, digest, nonempty, require, valid_date

ROOT = Path(__file__).resolve().parents[1]; VERSION = '0.2.0'; DESIGN = 'disseny/M16-proposta-dictamen/'

def load_package(root=ROOT):
    try:
        lock = json.loads((root / 'motor_cedial/paquet-m16.lock.json').read_text(encoding='utf-8')); require(lock['modul'] == 'M16' and lock['versio'] == VERSION, 'Paquet M16 incompatible.')
        required = {DESIGN + 'formulari.json', DESIGN + 'taules-decisio.json', 'motor_cedial/contracte-m16.md', 'motor_cedial/paquet-m15.lock.json'}; paths = [row['ruta'] for row in lock['fitxers']]
        require(set(paths) == required and len(paths) == len(required), 'Inventari M16 incomplet.')
        for row in lock['fitxers']:
            path = (root / row['ruta']).resolve(); require(root.resolve() in path.parents and path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == row['sha256'], 'Paquet M16 modificat: ' + row['ruta'])
        table = json.loads((root / (DESIGN + 'taules-decisio.json')).read_text(encoding='utf-8'))
        # Approved policies and templates are registered in this locked table, never self-certified by the input.
        for key in ['politiques_aprovades', 'plantilles_aprovades']:
            require(isinstance(table[key], list) and all(isinstance(row, dict) and nonempty(row['id']) and nonempty(row['versio']) for row in table[key]), 'Taula M16 invàlida: ' + key)
        return lock, table
    except (OSError, KeyError, TypeError, InputError, json.JSONDecodeError) as exc: raise PackageError('No es pot llegir M16: ' + str(exc)) from exc

def validate(data):
    required = {'schema_version', 'expedient', 'data_avaluacio', 'unitat', 'entrada_m15', 'resultat_m15_sha256', 'resultats', 'bloquejos', 'politica_conclusio', 'plantilla_versionada', 'seguiment'}
    require(isinstance(data, dict) and set(data) == required, 'M16: camps arrel invàlids.')
    keys = {'id', 'solucio', 'versio', 'funcio', 'finalitat', 'context_us'}
    require(data['schema_version'] == 'M16-2.0' and nonempty(data['expedient']) and valid_date(data['data_avaluacio']) and isinstance(data['unitat'], dict) and set(data['unitat']) == keys and all(nonempty(x) for x in data['unitat'].values()), 'M16: capçalera o unitat invàlida.')
    m15.validate(data['entrada_m15'])
    require(data['data_avaluacio'] >= data['entrada_m15']['data_avaluacio'], 'M16 no pot precedir M15.')
    sha = data['resultat_m15_sha256']
    require(isinstance(sha, str) and len(sha) == 64 and all(c in '0123456789abcdef' for c in sha), 'M16: empremta M15 invàlida.')
    require(isinstance(data['resultats'], dict) and 'm15' not in data['resultats'], 'M16: resultats invàlids; M15 s’aporta a entrada_m15.')
    require(isinstance(data['bloquejos'], list) and all(nonempty(x) for x in data['bloquejos']) and isinstance(data['seguiment'], list), 'M16: resultats, bloquejos o seguiment invàlids.')
    for key in ['politica_conclusio', 'plantilla_versionada']:
        value = data[key]; require(isinstance(value, dict) and set(value) == {'id', 'versio', 'estat'} and nonempty(value['id']) and nonempty(value['versio']) and value['estat'] in {'aprovat', 'pendent', 'retirat'}, 'M16: paquet ' + key + ' invàlid.')

def evaluate(data):
    lock, table = load_package(); validate(data)
    upstream = m15.evaluate(data['entrada_m15'])
    require(digest(upstream) == data['resultat_m15_sha256'], 'M16: empremta M15 diferent del resultat recalculat.')
    data = deepcopy(data)

    def registered(declared, key):
        return declared['estat'] == 'aprovat' and any(declared['id'] == row['id'] and declared['versio'] == row['versio'] for row in table[key])

    policy_ok = registered(data['politica_conclusio'], 'politiques_aprovades')
    template_ok = registered(data['plantilla_versionada'], 'plantilles_aprovades')
    m15_ok = upstream['estat'] == 'resolt' and upstream['estat_compliment'] == 'conforme'
    pending = []
    if data['expedient'] != upstream['expedient'] or data['unitat'] != upstream['unitat']: pending.append('unitat_o_expedient_M15')
    if not policy_ok: pending.append('politica_conclusio_aprovada')
    if not template_ok: pending.append('plantilla_versionada_aprovada')
    if not m15_ok: pending.append('M15_conforme')
    pending.extend(data['bloquejos'])
    state = 'proposta_preparada' if not pending else 'pendent_informacio'
    return {'modul': 'M16', 'versio_motor': VERSION, 'mode': 'prototip_no_aprovat', 'habilitat_per_dictamens': False, 'expedient': data['expedient'], 'data_avaluacio': data['data_avaluacio'], 'unitat': data['unitat'], 'estat': state, 'proposta': {'conclusio': 'valoracio_pendent', 'abast': data['resultats'], 'condicions': [], 'pendents': sorted(set(pending))}, 'bloquejos': sorted(set(pending)), 'seguiment': data['seguiment'], 'resultat_m15': upstream, 'resultat_m15_sha256': digest(upstream), 'reproduccio': {'entrada_sha256': digest(data), 'paquet_sha256': digest(lock), 'motor_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}, 'limits': ['M16 no emet una decisió CEDIAL.', 'Una proposta preparada encara requereix deliberació i validació institucional.', 'La política i la plantilla només compten com a aprovades si figuren al paquet M16 bloquejat.', 'Prototip no aprovat.']}

def report(result):
    return '# Proposta de dictamen — M16\n\n**PROTOTIP NO APROVAT.**\n\n- Expedient: ' + result['expedient'] + '\n- Estat: **' + result['estat'] + '**\n- Conclusió: **' + result['proposta']['conclusio'] + '**\n'
