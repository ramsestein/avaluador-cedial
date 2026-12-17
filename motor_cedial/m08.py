"""M08 0.1.0: deterministic AI-system qualification under P-M08-001."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path

from .m05 import InputError, PackageError, require, nonempty, valid_date, digest

ROOT = Path(__file__).resolve().parents[1]
VERSION = '0.1.0'
DESIGN = 'disseny/M08-sistema-ia/'
SOURCES = 'referencies/04_notes/verificacio-m08-2026-09-17/fonts-verificades.json'
OBS_KEYS = {'valor', 'estat', 'evidencies', 'revisor', 'data_revisio', 'justificacio'}
TECHNIQUES = ['aprenentatge_automatic', 'logica_coneixement', 'hibrid', 'regles_manuals_només',
              'processament_basic', 'optimitzacio_matematica', 'prediccio_simple', 'mixt', 'altre', 'desconegut']
FACTS = {'unitat_delimitada': bool, 'arquitectura_descrita': bool, 'sistema_maquina': bool,
         'autonomia': bool, 'adaptabilitat': bool, 'objectius': bool, 'inferencia': bool,
         'tecnica': TECHNIQUES, 'sortida': bool, 'influencia_entorn': bool, 'models_integrats': bool}
MODEL_TYPES = ['aprenentatge_automatic', 'logica_coneixement', 'model_fundacional', 'altre', 'desconegut']
PROVENANCE = ['propi', 'proveidor_extern', 'codi_obert', 'API_externa', 'desconegut']


def load_package(root=ROOT):
    try:
        lock = json.loads((root / 'motor_cedial/paquet-m08.lock.json').read_text(encoding='utf-8'))
        if lock['modul'] != 'M08' or lock['versio'] != VERSION:
            raise PackageError('Versió de paquet M08 incompatible.')
        sources = json.loads((root / SOURCES).read_text(encoding='utf-8'))
        required = {DESIGN + 'taules-decisio.json', DESIGN + 'formulari.json', SOURCES,
                    'motor_cedial/contracte-m08.md', 'disseny/decisions/P-M08-001-sistema-ia.md',
                    'referencies/' + sources['REF-DOC-008']['fitxer']}
        paths = [entry['ruta'] for entry in lock['fitxers']]
        if set(paths) != required or len(paths) != len(required):
            raise PackageError('Inventari M08 incomplet o duplicat.')
        for entry in lock['fitxers']:
            path = (root / entry['ruta']).resolve()
            if root.resolve() not in path.parents or not path.is_file():
                raise PackageError('Fitxer M08 absent o fora del paquet: ' + entry['ruta'])
            content = path.read_bytes()
            current_hash = hashlib.sha256(content).hexdigest()
            # Git may check text files out with CRLF on Windows; the lock hashes LF.
            if current_hash != entry['sha256'] and path.suffix in {'.json', '.md'}:
                current_hash = hashlib.sha256(content.replace(b'\r\n', b'\n')).hexdigest()
            if current_hash != entry['sha256']:
                raise PackageError('Paquet M08 modificat: revisar i versionar ' + entry['ruta'])
        table = json.loads((root / (DESIGN + 'taules-decisio.json')).read_text(encoding='utf-8'))
        questions = json.loads((root / (DESIGN + 'formulari.json')).read_text(encoding='utf-8'))['preguntes']
        return lock, {r['id']: r for r in table['regles']}, questions, sources
    except (OSError, KeyError, TypeError, json.JSONDecodeError) as exc:
        raise PackageError('No es pot llegir el paquet M08: ' + str(exc)) from exc


def validate(data, questions=None):
    if questions is None:
        _, _, questions, _ = load_package()
    required = {'schema_version', 'expedient', 'data_avaluacio', 'unitat', 'evidencies', 'fets', 'models'}
    require(isinstance(data, dict) and set(data) == required, 'M08: camps arrel absents o desconeguts.')
    require(data['schema_version'] == 'M08-1.0' and nonempty(data['expedient']), 'M08: esquema o expedient invàlid.')
    require(valid_date(data['data_avaluacio']), 'M08: data invàlida.')
    unit_keys = {'id', 'solucio', 'versio', 'funcio', 'finalitat', 'context_us'}
    require(isinstance(data['unitat'], dict) and set(data['unitat']) == unit_keys and all(nonempty(v) for v in data['unitat'].values()), 'M08: unitat invàlida.')
    require(isinstance(data['evidencies'], list), 'M08: evidències ha de ser una llista.')
    evidence_ids = set()
    for entry in data['evidencies']:
        require(isinstance(entry, dict) and set(entry) == {'id', 'referencia', 'localitzador'} and all(nonempty(v) for v in entry.values()), 'M08: evidència invàlida.')
        require(entry['id'] not in evidence_ids, 'M08: evidència duplicada.')
        evidence_ids.add(entry['id'])
    def observation(obs, allowed, name):
        require(isinstance(obs, dict) and set(obs) <= OBS_KEYS, name + ': observació invàlida.')
        require(obs.get('estat') in ['verificat', 'declarat', 'desconegut', 'contradictori'], name + ': estat invàlid.')
        value = obs.get('valor')
        valid = type(value) is bool if allowed is bool else isinstance(value, str) and value in allowed
        require(value is None or valid, name + ': valor invàlid.')
        require(obs['estat'] != 'desconegut' or value is None, name + ': desconegut requereix null.')
        links = obs.get('evidencies', [])
        require(isinstance(links, list) and all(isinstance(x, str) and x in evidence_ids for x in links), name + ': evidència inexistent.')
        for field in ['revisor', 'justificacio']:
            if field in obs: require(nonempty(obs[field]), name + ': ' + field + ' invàlid.')
        if 'data_revisio' in obs: require(valid_date(obs['data_revisio']) and obs['data_revisio'] <= data['data_avaluacio'], name + ': data de revisió invàlida.')
        if obs['estat'] == 'verificat': require(value is not None and bool(links) and all(k in obs for k in ['revisor', 'data_revisio', 'justificacio']), name + ': revisió incompleta.')
    require(isinstance(data['fets'], dict) and set(data['fets']) <= set(FACTS), 'M08: fets desconeguts.')
    for name, obs in data['fets'].items(): observation(obs, FACTS[name], name)
    require(isinstance(data['models'], list), 'M08: models ha de ser una llista.')
    ids = set()
    for model in data['models']:
        keys = {'id', 'nom', 'versio', 'procedencia', 'tipus', 'funcio', 'revisio'}
        require(isinstance(model, dict) and set(model) == keys and all(nonempty(model[k]) for k in keys - {'revisio'}), 'M08: perfil de model invàlid.')
        require(model['id'] not in ids, 'M08: ID de model duplicat.'); ids.add(model['id'])
        require(model['procedencia'] in PROVENANCE and model['tipus'] in MODEL_TYPES, 'M08: procedència o tipus de model invàlid.')
        observation(model['revisio'], bool, 'model.' + model['id'] + '.revisio')


def evaluate(data):
    """Qualify an AI system from reviewed facts; no network and no input mutation."""
    lock, rules, questions, sources = load_package(); validate(data, questions); data = deepcopy(data)
    used, missing, conflicts, trace, models_identified = {}, set(), set(), [], []
    def fire(code, reason):
        rule = rules['M08-' + code]
        trace.append({'regla': rule['id'], 'motiu': reason, 'font': rule['font'], 'localitzador': rule['localitzador'], 'naturalesa': rule['naturalesa']})
    def read(name, material=True):
        obs = data['fets'].get(name, {'estat': 'desconegut', 'valor': None}); used[name] = obs
        if obs['estat'] == 'contradictori': conflicts.add(name)
        elif obs['estat'] != 'verificat' and material: missing.add(name)
        return obs['valor'] if obs['estat'] == 'verificat' else None
    fire('G01', 'Estructura, identitat de la unitat i evidències validades.')
    unit, architecture = read('unitat_delimitada'), read('arquitectura_descrita')
    if unit is False: conflicts.add('unitat_delimitada')
    if architecture is False: conflicts.add('arquitectura_descrita')
    if unit is not True or architecture is not True: fire('G02', 'Cal delimitar la unitat i descriure’n l’arquitectura abans de qualificar-la.')
    machine, autonomy, objectives = read('sistema_maquina'), read('autonomia'), read('objectius')
    inference, technique, output = read('inferencia'), read('tecnica'), read('sortida')
    influence, adaptiveness, integrated = read('influencia_entorn'), read('adaptabilitat', False), read('models_integrats')
    if inference is False and technique in ['aprenentatge_automatic', 'logica_coneixement', 'hibrid']: conflicts.add('inferencia_tecnica')
    if inference is True and technique in ['regles_manuals_només', 'processament_basic']: conflicts.add('inferencia_tecnica')
    if integrated is False and data['models']: conflicts.add('models_integrats')
    if integrated is True and not data['models']: conflicts.add('models_integrats')
    if adaptiveness is not None: fire('A02', 'Adaptabilitat després del desplegament: ' + ('sí' if adaptiveness else 'no') + '.')
    if integrated is True:
        for model in data['models']:
            review = model['revisio']
            if review['estat'] == 'contradictori' or (review['estat'] == 'verificat' and review['valor'] is False): conflicts.add('model.' + model['id'])
            elif review['estat'] != 'verificat': missing.add('model.' + model['id'])
            else: models_identified.append({k: model[k] for k in ['id', 'nom', 'versio', 'procedencia', 'tipus', 'funcio']})
        fire('M02' if not missing and not conflicts else 'M03', 'Models integrats: ' + ', '.join(m['id'] for m in data['models']) + '.')
    elif integrated is False: fire('M01', 'No s’han identificat models integrats en aquesta unitat.')
    if conflicts:
        fire('G04', 'Contradiccions materials: ' + ', '.join(sorted(conflicts)) + '.'); state, ai = 'revisio_experta', None
    elif missing:
        fire('G03', 'Informació o revisió pendent: ' + ', '.join(sorted(missing)) + '.'); state, ai = 'pendent_informacio', None
    elif technique in ['optimitzacio_matematica', 'prediccio_simple', 'mixt', 'altre', 'desconegut']:
        fire('X01', 'Tècnica de frontera o no resolta: ' + technique + '.'); state, ai = 'revisio_experta', None
    elif machine is False:
        fire('N01', 'No és un sistema basat en màquina.'); state, ai = 'no_sistema_ia', False
    elif autonomy is False:
        fire('N02', 'No opera amb cap grau d’independència d’acció.'); state, ai = 'no_sistema_ia', False
    elif inference is False and technique in ['regles_manuals_només', 'processament_basic']:
        fire('N03', 'No hi ha inferència acreditada; funcionament limitat a ' + technique + '.'); state, ai = 'no_sistema_ia', False
    elif output is False or influence is False:
        fire('N04', 'No genera sortida rellevant o aquesta no pot influir cap entorn.'); state, ai = 'no_sistema_ia', False
    elif all(v is True for v in [machine, autonomy, objectives, inference, output, influence]) and technique in ['aprenentatge_automatic', 'logica_coneixement', 'hibrid']:
        fire('A01', 'Elements de la definició acreditats amb tècnica ' + technique + '.'); state, ai = 'sistema_ia', True
    else:
        fire('X01', 'Combinació arquitectònica fora de les branques concloents del prototip.'); state, ai = 'revisio_experta', None
    question_map = {q['camp']: q['id'] for q in questions}
    def qid(name): return 'M08-Q12' if name.startswith('model.') else question_map.get(name)
    return {'modul': 'M08', 'versio_motor': VERSION, 'mode': 'prototip_no_aprovat', 'habilitat_per_dictamens': False, 'expedient': data['expedient'], 'data_avaluacio': data['data_avaluacio'], 'unitat': data['unitat'], 'estat': state, 'es_sistema_ia': ai, 'adaptabilitat_post_desplegament': adaptiveness, 'models_identificats': models_identified, 'models_declarats': data['models'], 'traca': trace, 'fets_utilitzats': used, 'evidencies': data['evidencies'], 'fonts': sources, 'preguntes_pendents': [{'fet': name, 'tipus': 'conflicte' if name in conflicts else 'pendent', 'pregunta': qid(name)} for name in sorted(missing | conflicts)], 'reproduccio': {'entrada_sha256': digest(data), 'paquet_sha256': digest(lock), 'motor_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), 'politica': 'P-M08-001'}, 'seguent_modul': ['M09', 'M13'] if state == 'sistema_ia' else [], 'limits': ['Prototip no aprovat: no determina àmbit, risc, GPAI, rols, obligacions ni dictamen CEDIAL.', 'El text legal local consolidat de l’AI Act està pendent de conservar; vegeu verificació M08.', 'No autentica evidències ni revisors. Tècniques de frontera i arquitectures mixtes requereixen revisió experta.']}


def report(result):
    def safe(value): return str(value).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('\n', ' ').replace('|', '\\|')
    value = 'sí' if result['es_sistema_ia'] is True else 'no' if result['es_sistema_ia'] is False else 'pendent / revisió'
    lines = ['# Resultat de prova — M08', '', '**PROTOTIP NO APROVAT · No és un dictamen CEDIAL.**', '', '- Expedient: ' + safe(result['expedient']), '- Estat: **' + result['estat'] + '**', '- Sistema d’IA: **' + value + '**', '- Adaptabilitat postdesplegament: ' + ('sí' if result['adaptabilitat_post_desplegament'] is True else 'no' if result['adaptabilitat_post_desplegament'] is False else 'no verificada'), '', '## Decisions', '']
    lines += [f"- **{row['regla']}**: {safe(row['motiu'])} ({row['font']}, {safe(row['localitzador'])}; {row['naturalesa']})." for row in result['traca']]
    lines += ['', '## Models identificats', '']
    lines += [f"- {safe(model['nom'])} · versió {safe(model['versio'])} · {safe(model['procedencia'])} · {safe(model['funcio'])}" for model in result['models_identificats']] or ['Cap model revisat identificat.']
    lines += ['', '## Informació i revisió pendents', '']
    lines += [f"- {safe(row['fet'])}: {row['tipus']} · {row['pregunta'] or 'revisió tècnica'}" for row in result['preguntes_pendents']] or ['Cap dins la cobertura del prototip.']
    lines += ['', '## Límits', ''] + ['- ' + item for item in result['limits']]
    lines += ['', '## Reproducció', ''] + [f'- {key}: `{value}`' for key, value in result['reproduccio'].items()]
    return '\n'.join(lines) + '\n'
