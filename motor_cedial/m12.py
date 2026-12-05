"""M12: bounded Annex III screening; Article 6(3) remains human-reviewed."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path

from . import m09, m10
from .m05 import InputError, PackageError, digest, nonempty, require, valid_date

ROOT = Path(__file__).resolve().parents[1]
VERSION = '0.1.1'
DESIGN = 'disseny/M12-alt-risc-cas-us/'
FACTS = {'mateixa_unitat', 'cas_annex_iii', 'filtre_art_6_3_documentat', 'perfilat_persones_fisiques'}
CASES = {'cap', 'biometria', 'infraestructura_critica', 'educacio', 'ocupacio',
         'serveis_essencials', 'policia', 'migracio', 'justicia_democracia'}


def load_package(root=ROOT):
    try:
        lock = json.loads((root / 'motor_cedial/paquet-m12.lock.json').read_text(encoding='utf-8'))
        require(lock['modul'] == 'M12' and lock['versio'] == VERSION, 'Paquet M12 incompatible.')
        required = {DESIGN + 'taules-decisio.json', DESIGN + 'formulari.json',
                    'motor_cedial/contracte-m12.md', 'motor_cedial/paquet-m09.lock.json',
                    'motor_cedial/paquet-m10.lock.json'}
        paths = [item['ruta'] for item in lock['fitxers']]
        require(set(paths) == required and len(paths) == len(required), 'Inventari M12 incomplet.')
        for item in lock['fitxers']:
            path = (root / item['ruta']).resolve()
            require(root.resolve() in path.parents and path.is_file(), 'Fitxer M12 absent o fora del paquet.')
            require(hashlib.sha256(path.read_bytes()).hexdigest() == item['sha256'],
                    'Paquet M12 modificat: ' + item['ruta'])
        table = json.loads((root / (DESIGN + 'taules-decisio.json')).read_text(encoding='utf-8'))
        questions = json.loads((root / (DESIGN + 'formulari.json')).read_text(encoding='utf-8'))['preguntes']
        return lock, {row['id']: row for row in table['regles']}, questions
    except (OSError, KeyError, TypeError, InputError, json.JSONDecodeError) as exc:
        raise PackageError('No es pot llegir M12: ' + str(exc)) from exc


def validate(data, questions=None):
    if questions is None:
        _, _, questions = load_package()
    required = {'schema_version', 'expedient', 'data_avaluacio', 'unitat', 'entrada_m09',
                'sha_m09', 'entrada_m10', 'sha_m10', 'evidencies', 'fets'}
    require(isinstance(data, dict) and set(data) == required, 'M12: camps arrel absents o desconeguts.')
    require(data['schema_version'] == 'M12-1.0' and nonempty(data['expedient']) and
            valid_date(data['data_avaluacio']), 'M12: capçalera invàlida.')
    m09.validate(data['entrada_m09'])
    m10.validate(data['entrada_m10'])
    require(data['data_avaluacio'] >= data['entrada_m09']['data_avaluacio'] and
            data['data_avaluacio'] >= data['entrada_m10']['data_avaluacio'],
            'M12 no pot precedir un mòdul antecedent.')
    unit_keys = {'id', 'solucio', 'versio', 'funcio', 'finalitat', 'context_us'}
    require(isinstance(data['unitat'], dict) and set(data['unitat']) == unit_keys and
            all(nonempty(value) for value in data['unitat'].values()), 'M12: unitat invàlida.')
    for key in ['sha_m09', 'sha_m10']:
        require(isinstance(data[key], str) and len(data[key]) == 64 and
                all(char in '0123456789abcdef' for char in data[key]), 'M12: empremta invàlida.')
    require(isinstance(data['evidencies'], list), 'M12: evidències invàlides.')
    ids = set()
    for evidence in data['evidencies']:
        require(isinstance(evidence, dict) and set(evidence) == {'id', 'referencia', 'localitzador'} and
                all(nonempty(value) for value in evidence.values()) and evidence['id'] not in ids,
                'M12: evidència invàlida o duplicada.')
        ids.add(evidence['id'])
    types = {row['camp']: row['tipus'] for row in questions}
    require(isinstance(data['fets'], dict) and set(data['fets']) <= FACTS == set(types),
            'M12: fet desconegut.')
    for name, observation in data['fets'].items():
        require(isinstance(observation, dict) and set(observation) <= m09.m08.OBS_KEYS and
                observation.get('estat') in ['verificat', 'declarat', 'desconegut', 'contradictori'],
                name + ': observació invàlida.')
        value = observation.get('valor')
        valid = type(value) is bool if types[name] == 'boolea' else isinstance(value, str) and value in CASES
        require(value is None or valid, name + ': valor invàlid.')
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
    m09_result = m09.evaluate(data['entrada_m09'])
    m10_result = m10.evaluate(data['entrada_m10'])
    require(digest(m09_result) == data['sha_m09'] and digest(m10_result) == data['sha_m10'],
            'M12: cadena d’antecedents alterada.')
    data = deepcopy(data)
    used, missing, conflicts, trace = {}, set(), set(), []

    def fire(code, reason):
        rule = rules['M12-' + code]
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
    if (data['expedient'] != m09_result['expedient'] or data['expedient'] != m10_result['expedient'] or
            data['unitat'] != m09_result['unitat'] or data['unitat'] != m10_result['unitat'] or same is False):
        conflicts.add('unitat_o_expedient')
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
    elif m09_result['ambit_ia'] != 'dins_ambit':
        state, high = 'no_aplicable', None
        fire('G01', 'Aquesta via no és aplicable a la unitat resolta per M09.')
    else:
        case = read('cas_annex_iii')
        filtered = read('filtre_art_6_3_documentat')
        profiling = read('perfilat_persones_fisiques')
        if conflicts:
            state, high = 'revisio_experta', None
            fire('X01', 'Hi ha fets M12 contradictoris o identitat no delimitada.')
        elif missing:
            state, high = 'pendent_informacio', None
            fire('G01', 'Falten fets verificats per aplicar annex III.')
        elif case == 'cap':
            state, high = 'resolt', False
            fire('N01', 'No hi ha cas annex III acreditat dins la cobertura del prototip.')
        elif profiling is True:
            state, high = 'resolt', True
            fire('A01', 'Cas annex III acreditat amb perfilat: el filtre de l’article 6(3) no és disponible.')
        elif filtered is True:
            state, high = 'revisio_experta', None
            fire('F01', 'El filtre de l’article 6(3) exigeix valoració experta i documentació específica.')
        else:
            state, high = 'resolt', True
            fire('A01', 'Cas annex III acreditat sense filtre al·legat.')
    question_map = {row['camp']: row['id'] for row in questions}
    pending = [{'fet': name, 'tipus': 'revisio' if name in conflicts else 'informacio',
                'pregunta': question_map.get(name),
                'accio': 'Revisar la cadena d’antecedents.' if name.startswith('M') else
                         'Aportar o revisar la justificació documentada.'}
               for name in sorted(missing | conflicts)]
    return {'modul': 'M12', 'versio_motor': VERSION, 'mode': 'prototip_no_aprovat',
            'habilitat_per_dictamens': False, 'expedient': data['expedient'],
            'data_avaluacio': data['data_avaluacio'], 'unitat': data['unitat'], 'estat': state,
            'alt_risc_via_us': high, 'traca': trace, 'fets_utilitzats': used,
            'preguntes_pendents': pending, 'resultats_antecedents':
            {'m09': m09_result, 'm10': m10_result},
            'reproduccio': {'entrada_sha256': digest(data), 'paquet_sha256': digest(lock),
                             'motor_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                             'politica': 'P-M12-001'},
            'limits': ['Prototip no aprovat: no substitueix la classificació jurídica del cas d’ús.',
                       'El filtre de l’article 6(3) no es resol automàticament en aquesta versió.',
                       'No determina les obligacions aplicables ni emet un dictamen CEDIAL.']}


def report(result):
    value = ('sí' if result['alt_risc_via_us'] is True else
             'no' if result['alt_risc_via_us'] is False else 'pendent / revisió')
    lines = ['# Resultat de prova — M12', '', '**PROTOTIP NO APROVAT · No és un dictamen CEDIAL.**', '',
             '- Expedient: ' + result['expedient'], '- Estat: **' + result['estat'] + '**',
             '- Alt risc via cas d’ús: **' + value + '**', '', '## Decisions', '']
    lines += [f"- **{row['regla']}**: {row['motiu']} ({row['font']}, {row['localitzador']}; {row['naturalesa']})."
              for row in result['traca']]
    lines += ['', '## Informació i revisió pendents', '']
    lines += [f"- {row['fet']}: {row['tipus']}. {row['accio']}" for row in result['preguntes_pendents']] or ['Cap dins la cobertura del prototip.']
    lines += ['', '## Límits', ''] + ['- ' + item for item in result['limits']]
    lines += ['', '## Reproducció', ''] + [f'- {key}: `{value}`' for key, value in result['reproduccio'].items()]
    return '\n'.join(lines) + '\n'
