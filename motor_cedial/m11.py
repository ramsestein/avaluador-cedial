"""M11: deterministic, narrow Article 6(1) high-risk route."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path

from . import m07, m09, m10
from .m05 import InputError, PackageError, digest, nonempty, require, valid_date

ROOT = Path(__file__).resolve().parents[1]
VERSION = '0.1.0'
DESIGN = 'disseny/M11-alt-risc-producte/'
FACTS = {'mateixa_unitat', 'cobert_annex_i', 'sistema_o_component_seguretat',
         'avaluacio_tercer_requerida'}


def load_package(root=ROOT):
    try:
        lock = json.loads((root / 'motor_cedial/paquet-m11.lock.json').read_text(encoding='utf-8'))
        require(lock['modul'] == 'M11' and lock['versio'] == VERSION, 'Paquet M11 incompatible.')
        required = {DESIGN + 'taules-decisio.json', DESIGN + 'formulari.json',
                    'motor_cedial/contracte-m11.md', 'motor_cedial/paquet-m07.lock.json',
                    'motor_cedial/paquet-m09.lock.json', 'motor_cedial/paquet-m10.lock.json'}
        paths = [item['ruta'] for item in lock['fitxers']]
        require(set(paths) == required and len(paths) == len(required), 'Inventari M11 incomplet.')
        for item in lock['fitxers']:
            path = (root / item['ruta']).resolve()
            require(root.resolve() in path.parents and path.is_file(), 'Fitxer M11 absent o fora del paquet.')
            require(hashlib.sha256(path.read_bytes()).hexdigest() == item['sha256'],
                    'Paquet M11 modificat: ' + item['ruta'])
        table = json.loads((root / (DESIGN + 'taules-decisio.json')).read_text(encoding='utf-8'))
        questions = json.loads((root / (DESIGN + 'formulari.json')).read_text(encoding='utf-8'))['preguntes']
        return lock, {row['id']: row for row in table['regles']}, questions
    except (OSError, KeyError, TypeError, InputError, json.JSONDecodeError) as exc:
        raise PackageError('No es pot llegir M11: ' + str(exc)) from exc


def validate(data, questions=None):
    if questions is None:
        _, _, questions = load_package()
    required = {'schema_version', 'expedient', 'data_avaluacio', 'unitat', 'entrada_m07',
                'sha_m07', 'entrada_m09', 'sha_m09', 'entrada_m10', 'sha_m10',
                'evidencies', 'fets'}
    require(isinstance(data, dict) and set(data) == required, 'M11: camps arrel absents o desconeguts.')
    require(data['schema_version'] == 'M11-1.0' and nonempty(data['expedient']) and
            valid_date(data['data_avaluacio']), 'M11: capçalera invàlida.')
    _, _, m07_questions, _ = m07.load_package()
    m07.validate(data['entrada_m07'], m07_questions)
    m09.validate(data['entrada_m09'])
    m10.validate(data['entrada_m10'])
    require(all(data['data_avaluacio'] >= data[key]['data_avaluacio']
                for key in ['entrada_m07', 'entrada_m09', 'entrada_m10']),
            'M11 no pot precedir un mòdul antecedent.')
    unit_keys = {'id', 'solucio', 'versio', 'funcio', 'finalitat', 'context_us'}
    require(isinstance(data['unitat'], dict) and set(data['unitat']) == unit_keys and
            all(nonempty(value) for value in data['unitat'].values()), 'M11: unitat invàlida.')
    for key in ['sha_m07', 'sha_m09', 'sha_m10']:
        require(isinstance(data[key], str) and len(data[key]) == 64 and
                all(char in '0123456789abcdef' for char in data[key]), 'M11: empremta invàlida.')
    require(isinstance(data['evidencies'], list), 'M11: evidències invàlides.')
    ids = set()
    for evidence in data['evidencies']:
        require(isinstance(evidence, dict) and set(evidence) == {'id', 'referencia', 'localitzador'} and
                all(nonempty(value) for value in evidence.values()) and evidence['id'] not in ids,
                'M11: evidència invàlida o duplicada.')
        ids.add(evidence['id'])
    question_types = {row['camp']: row['tipus'] for row in questions}
    require(isinstance(data['fets'], dict) and set(data['fets']) <= FACTS == set(question_types),
            'M11: fet desconegut.')
    for name, observation in data['fets'].items():
        require(isinstance(observation, dict) and set(observation) <= m09.m08.OBS_KEYS and
                observation.get('estat') in ['verificat', 'declarat', 'desconegut', 'contradictori'],
                name + ': observació invàlida.')
        value = observation.get('valor')
        require(value is None or type(value) is bool, name + ': valor invàlid.')
        require(observation['estat'] != 'desconegut' or value is None,
                name + ': desconegut requereix null.')
        links = observation.get('evidencies', [])
        require(isinstance(links, list) and all(isinstance(item, str) and item in ids for item in links),
                name + ': evidència inexistent.')
        for key in ['revisor', 'justificacio']:
            if key in observation:
                require(nonempty(observation[key]), name + ': metadada invàlida.')
        if 'data_revisio' in observation:
            require(valid_date(observation['data_revisio']) and
                    observation['data_revisio'] <= data['data_avaluacio'], name + ': data invàlida.')
        if observation['estat'] == 'verificat':
            require(value is not None and bool(links) and
                    all(key in observation for key in ['revisor', 'data_revisio', 'justificacio']),
                    name + ': revisió incompleta.')


def evaluate(data):
    lock, rules, questions = load_package()
    validate(data, questions)
    m07_result = m07.evaluate(data['entrada_m07'])
    m09_result = m09.evaluate(data['entrada_m09'])
    m10_result = m10.evaluate(data['entrada_m10'])
    require(digest(m07_result) == data['sha_m07'] and digest(m09_result) == data['sha_m09'] and
            digest(m10_result) == data['sha_m10'], 'M11: cadena d’antecedents alterada.')
    data = deepcopy(data)
    used, missing, conflicts, trace = {}, set(), set(), []

    def fire(code, reason):
        rule = rules['M11-' + code]
        trace.append({'regla': rule['id'], 'motiu': reason, 'font': rule['font'],
                      'localitzador': rule['localitzador'], 'naturalesa': rule['naturalesa']})

    def read(name):
        observation = data['fets'].get(name, {'estat': 'desconegut', 'valor': None})
        used[name] = observation
        if observation['estat'] == 'contradictori':
            conflicts.add(name)
        elif observation['estat'] != 'verificat':
            missing.add(name)
        return observation['valor'] if observation['estat'] == 'verificat' else None

    same = read('mateixa_unitat')
    upstream = [m07_result, m09_result, m10_result]
    if (any(result['expedient'] != data['expedient'] or result['unitat'] != data['unitat']
            for result in upstream) or same is False):
        conflicts.add('unitat_o_expedient')
    if m07_result['estat'] == 'revisio_experta':
        conflicts.add('M07')
    elif m07_result['estat'] == 'pendent_informacio':
        missing.add('M07')
    if m09_result['estat'] == 'revisio_experta':
        conflicts.add('M09')
    elif m09_result['estat'] == 'pendent_informacio':
        missing.add('M09')
    if m10_result['bloqueig_resolutiu']:
        conflicts.add('M10')
    if conflicts:
        state, high = 'revisio_experta', None
        fire('G01', 'Cal resoldre una contradicció o un bloqueig en els antecedents.')
    elif missing:
        state, high = 'pendent_informacio', None
        fire('G01', 'Cal completar informació verificada en els antecedents.')
    elif m07_result['estat'] == 'no_aplicable' or m09_result['ambit_ia'] != 'dins_ambit':
        state, high = 'no_aplicable', None
        fire('G01', 'Aquesta via no és aplicable a la unitat resolta pels antecedents.')
    else:
        annex_i = read('cobert_annex_i')
        safety = read('sistema_o_component_seguretat')
        third = read('avaluacio_tercer_requerida')
        if conflicts:
            state, high = 'revisio_experta', None
            fire('X01', 'Hi ha fets M11 contradictoris o identitat no delimitada.')
        elif missing:
            state, high = 'pendent_informacio', None
            fire('G01', 'Falten fets verificats de l’article 6(1).')
        elif m07_result['avaluacio_tercers_requerida'] != third:
            state, high = 'revisio_experta', None
            conflicts.add('avaluacio_tercer_requerida')
            fire('X01', 'La necessitat de tercer no coincideix amb M07.')
        elif all([annex_i, safety, third]):
            state, high = 'resolt', True
            fire('A01', 'S’han acreditat les dues condicions acumulatives de l’article 6(1).')
        else:
            state, high = 'resolt', False
            fire('N01', 'Manca una condició acumulativa acreditada per aquesta via.')
    question_map = {row['camp']: row['id'] for row in questions}
    pending = [{'fet': name, 'tipus': 'revisio' if name in conflicts else 'informacio',
                'pregunta': question_map.get(name),
                'accio': 'Revisar la cadena d’antecedents.' if name.startswith('M') else
                         'Aportar o revisar la justificació documentada.'}
               for name in sorted(missing | conflicts)]
    return {'modul': 'M11', 'versio_motor': VERSION, 'mode': 'prototip_no_aprovat',
            'habilitat_per_dictamens': False, 'expedient': data['expedient'],
            'data_avaluacio': data['data_avaluacio'], 'unitat': data['unitat'], 'estat': state,
            'alt_risc_via_producte': high, 'traca': trace, 'fets_utilitzats': used,
            'preguntes_pendents': pending, 'resultats_antecedents':
            {'m07': m07_result, 'm09': m09_result, 'm10': m10_result},
            'reproduccio': {'entrada_sha256': digest(data), 'paquet_sha256': digest(lock),
                             'motor_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                             'politica': 'P-M11-001'},
            'limits': ['Prototip no aprovat: no substitueix la classificació del producte ni la valoració jurídica.',
                       'La via de l’article 6(2) i annex III es resol separadament a M12.',
                       'No determina les obligacions aplicables ni emet un dictamen CEDIAL.']}


def report(result):
    value = ('sí' if result['alt_risc_via_producte'] is True else
             'no' if result['alt_risc_via_producte'] is False else 'pendent / revisió')
    lines = ['# Resultat de prova — M11', '', '**PROTOTIP NO APROVAT · No és un dictamen CEDIAL.**', '',
             '- Expedient: ' + result['expedient'], '- Estat: **' + result['estat'] + '**',
             '- Alt risc via producte: **' + value + '**', '', '## Decisions', '']
    lines += [f"- **{row['regla']}**: {row['motiu']} ({row['font']}, {row['localitzador']}; {row['naturalesa']})."
              for row in result['traca']]
    lines += ['', '## Informació i revisió pendents', '']
    lines += [f"- {row['fet']}: {row['tipus']}. {row['accio']}" for row in result['preguntes_pendents']] or ['Cap dins la cobertura del prototip.']
    lines += ['', '## Límits', ''] + ['- ' + item for item in result['limits']]
    lines += ['', '## Reproducció', ''] + [f'- {key}: `{value}`' for key, value in result['reproduccio'].items()]
    return '\n'.join(lines) + '\n'
