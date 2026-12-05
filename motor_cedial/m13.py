"""M13: deterministic transparency/GPAI review triggers, never obligations."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path

from . import m08, m09, m10
from .m05 import InputError, PackageError, digest, nonempty, require, valid_date

ROOT = Path(__file__).resolve().parents[1]
VERSION = '0.1.0'
DESIGN = 'disseny/M13-transparencia-gpai/'
SOURCES = 'referencies/04_notes/verificacio-m13-2026-09-20/fonts-verificades.json'
FACTS = {'mateixa_unitat', 'interaccio_directa_persona', 'origen_artificial_obvi', 'sortida_sintetica',
         'edicio_estandard_sense_canvi_semantic', 'deteccio_emocio_o_categoritzacio_biometrica',
         'contingut_deepfake', 'text_interes_public_generat', 'revisio_editorial_humana',
         'model_gpai_integrat', 'model_gpai_risc_sistemic_declarat'}


def load_package(root=ROOT):
    try:
        lock = json.loads((root / 'motor_cedial/paquet-m13.lock.json').read_text(encoding='utf-8'))
        require(lock['modul'] == 'M13' and lock['versio'] == VERSION, 'Paquet M13 incompatible.')
        sources = json.loads((root / SOURCES).read_text(encoding='utf-8'))
        required = {DESIGN + 'taules-decisio.json', DESIGN + 'formulari.json', SOURCES,
                    'motor_cedial/contracte-m13.md', 'disseny/decisions/P-M13-001-disparadors.md', 'motor_cedial/paquet-m08.lock.json',
                    'motor_cedial/paquet-m09.lock.json', 'motor_cedial/paquet-m10.lock.json'}
        required |= {'referencies/' + row['fitxer'] for row in sources.values() if 'fitxer' in row}
        paths = [row['ruta'] for row in lock['fitxers']]
        require(set(paths) == required and len(paths) == len(required), 'Inventari M13 incomplet.')
        for row in lock['fitxers']:
            path = (root / row['ruta']).resolve()
            require(root.resolve() in path.parents and path.is_file(), 'Fitxer M13 absent o fora del paquet.')
            require(hashlib.sha256(path.read_bytes()).hexdigest() == row['sha256'],
                    'Paquet M13 modificat: ' + row['ruta'])
        table = json.loads((root / (DESIGN + 'taules-decisio.json')).read_text(encoding='utf-8'))
        questions = json.loads((root / (DESIGN + 'formulari.json')).read_text(encoding='utf-8'))['preguntes']
        return lock, {row['id']: row for row in table['regles']}, questions, sources
    except (OSError, KeyError, TypeError, InputError, json.JSONDecodeError) as exc:
        raise PackageError('No es pot llegir M13: ' + str(exc)) from exc


def validate(data, questions=None):
    if questions is None:
        _, _, questions, _ = load_package()
    required = {'schema_version', 'expedient', 'data_avaluacio', 'unitat', 'entrada_m08', 'sha_m08',
                'entrada_m09', 'sha_m09', 'entrada_m10', 'sha_m10', 'evidencies', 'fets'}
    require(isinstance(data, dict) and set(data) == required, 'M13: camps arrel absents o desconeguts.')
    require(data['schema_version'] == 'M13-1.0' and nonempty(data['expedient']) and
            valid_date(data['data_avaluacio']), 'M13: capçalera invàlida.')
    m08.validate(data['entrada_m08']); m09.validate(data['entrada_m09']); m10.validate(data['entrada_m10'])
    require(all(data['data_avaluacio'] >= data[key]['data_avaluacio']
                for key in ['entrada_m08', 'entrada_m09', 'entrada_m10']),
            'M13 no pot precedir un antecedent.')
    keys = {'id', 'solucio', 'versio', 'funcio', 'finalitat', 'context_us'}
    require(isinstance(data['unitat'], dict) and set(data['unitat']) == keys and
            all(nonempty(value) for value in data['unitat'].values()), 'M13: unitat invàlida.')
    for key in ['sha_m08', 'sha_m09', 'sha_m10']:
        require(isinstance(data[key], str) and len(data[key]) == 64 and
                all(char in '0123456789abcdef' for char in data[key]), 'M13: empremta invàlida.')
    require(isinstance(data['evidencies'], list), 'M13: evidències invàlides.')
    ids = set()
    for evidence in data['evidencies']:
        require(isinstance(evidence, dict) and set(evidence) == {'id', 'referencia', 'localitzador'} and
                all(nonempty(value) for value in evidence.values()) and evidence['id'] not in ids,
                'M13: evidència invàlida o duplicada.')
        ids.add(evidence['id'])
    require(isinstance(data['fets'], dict) and set(data['fets']) <= FACTS ==
            {row['camp'] for row in questions}, 'M13: fet desconegut.')
    for name, observation in data['fets'].items():
        require(isinstance(observation, dict) and set(observation) <= m08.OBS_KEYS and
                observation.get('estat') in ['verificat', 'declarat', 'desconegut', 'contradictori'],
                name + ': observació invàlida.')
        value = observation.get('valor')
        require(value is None or type(value) is bool, name + ': valor invàlid.')
        require(observation['estat'] != 'desconegut' or value is None,
                name + ': desconegut requereix null.')
        links = observation.get('evidencies', [])
        require(isinstance(links, list) and all(isinstance(item, str) and item in ids for item in links),
                name + ': evidència inexistent.')
        if observation['estat'] == 'verificat':
            require(value is not None and bool(links) and
                    all(key in observation for key in ['revisor', 'data_revisio', 'justificacio']) and
                    nonempty(observation['revisor']) and nonempty(observation['justificacio']) and
                    valid_date(observation['data_revisio']) and observation['data_revisio'] <= data['data_avaluacio'],
                    name + ': revisió incompleta.')


def evaluate(data):
    lock, rules, questions, sources = load_package()
    validate(data, questions)
    m08_result = m08.evaluate(data['entrada_m08']); m09_result = m09.evaluate(data['entrada_m09'])
    m10_result = m10.evaluate(data['entrada_m10'])
    require(digest(m08_result) == data['sha_m08'] and digest(m09_result) == data['sha_m09'] and
            digest(m10_result) == data['sha_m10'], 'M13: cadena d’antecedents alterada.')
    data = deepcopy(data); used, missing, conflicts, trace, triggers = {}, set(), set(), [], []

    def fire(code, reason):
        rule = rules['M13-' + code]
        trace.append({'regla': rule['id'], 'motiu': reason, 'font': rule['font'],
                      'localitzador': rule['localitzador'], 'naturalesa': rule['naturalesa']})

    def read(name, material=True):
        observation = data['fets'].get(name, {'estat': 'desconegut', 'valor': None})
        used[name] = observation
        if observation['estat'] == 'contradictori': conflicts.add(name)
        elif observation['estat'] != 'verificat' and material: missing.add(name)
        return observation['valor'] if observation['estat'] == 'verificat' else None

    same = read('mateixa_unitat')
    upstream = [m08_result, m09_result, m10_result]
    if any(row['expedient'] != data['expedient'] or row['unitat'] != data['unitat'] for row in upstream) or same is False:
        conflicts.add('unitat_o_expedient')
    if m08_result['estat'] == 'revisio_experta' or m09_result['estat'] == 'revisio_experta' or m10_result['bloqueig_resolutiu']:
        conflicts.add('antecedent')
    elif m08_result['estat'] == 'pendent_informacio' or m09_result['estat'] == 'pendent_informacio':
        missing.add('antecedent')
    if conflicts:
        state = 'revisio_experta'; fire('G01', 'Cal resoldre identitat, antecedents o indicis de pràctiques prohibides.')
    elif missing:
        state = 'pendent_informacio'; fire('G01', 'Cal completar informació verificada dels antecedents.')
    elif m08_result['es_sistema_ia'] is False or m09_result['ambit_ia'] != 'dins_ambit':
        state = 'no_aplicable'; fire('G01', 'M08/M09 no deixen aquesta via aplicable a la unitat.')
    else:
        direct = read('interaccio_directa_persona'); obvious = read('origen_artificial_obvi', direct is True)
        synthetic = read('sortida_sintetica'); standard = read('edicio_estandard_sense_canvi_semantic', synthetic is True)
        emotion = read('deteccio_emocio_o_categoritzacio_biometrica')
        deepfake = read('contingut_deepfake'); public_text = read('text_interes_public_generat')
        editorial = read('revisio_editorial_humana', public_text is True)
        gpai = read('model_gpai_integrat'); systemic = read('model_gpai_risc_sistemic_declarat', gpai is True)
        if conflicts:
            state = 'revisio_experta'; fire('G01', 'Hi ha fets contradictoris.')
        elif missing:
            state = 'pendent_informacio'; fire('G01', 'Falten fets verificats per identificar disparadors.')
        else:
            state = 'resolt'
            if direct and obvious is False:
                triggers.append('informar_interaccio_art_50_1'); fire('T01', 'Interacció directa amb origen artificial no obvi.')
            if synthetic and standard is False:
                triggers.append('marcat_sortida_sintetica_art_50_2'); fire('T02', 'Sortida sintètica fora d’edició estàndard.')
            if emotion:
                triggers.append('informar_persones_exposades_art_50_3'); fire('T03', 'Detecció d’emocions o categorització biomètrica.')
            if deepfake:
                triggers.append('divulgacio_deepfake_art_50_4'); fire('T04', 'Contingut deepfake declarat.')
            if public_text:
                triggers.append('revisar_divulgacio_text_interes_public_art_50_4')
                fire('T04', 'Text d’interès públic; la revisió editorial no resol el rol ni totes les excepcions.')
            if gpai:
                triggers.append('revisar_model_gpai_i_rol_proveidor'); fire('P01', 'Model GPAI declarat; cal identificar model i rol.')
                if systemic:
                    triggers.append('revisar_risc_sistemic_gpai'); fire('P02', 'Risc sistèmic GPAI declarat.')
    question_map = {row['camp']: row['id'] for row in questions}
    pending = [{'fet': name, 'tipus': 'revisio' if name in conflicts else 'informacio',
                'pregunta': question_map.get(name)} for name in sorted(missing | conflicts)]
    return {'modul': 'M13', 'versio_motor': VERSION, 'mode': 'prototip_no_aprovat',
            'habilitat_per_dictamens': False, 'expedient': data['expedient'], 'data_avaluacio': data['data_avaluacio'],
            'unitat': data['unitat'], 'estat': state, 'disparadors_transparencia': triggers,
            'perfil_models': {'model_gpai_declarat': used.get('model_gpai_integrat', {}).get('valor'),
                              'risc_sistemic_declarat': used.get('model_gpai_risc_sistemic_declarat', {}).get('valor')},
            'traca': trace, 'fets_utilitzats': used, 'preguntes_pendents': pending,
            'resultats_antecedents': {'m08': m08_result, 'm09': m09_result, 'm10': m10_result},
            'fonts': sources, 'reproduccio': {'entrada_sha256': digest(data), 'paquet_sha256': digest(lock),
            'motor_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), 'politica': 'P-M13-001'},
            'limits': ['Els disparadors no són obligacions ni una determinació de rol.',
                       'M13 no qualifica automàticament un model com a GPAI ni conclou risc sistèmic.',
                       'Prototip no aprovat: no emet dictàmens CEDIAL.']}


def report(result):
    lines = ['# Resultat de prova — M13', '', '**PROTOTIP NO APROVAT · No és un dictamen CEDIAL.**', '',
             '- Expedient: ' + result['expedient'], '- Estat: **' + result['estat'] + '**',
             '', '## Disparadors de revisió', '']
    lines += ['- ' + item for item in result['disparadors_transparencia']] or ['Cap dins la cobertura del prototip.']
    lines += ['', '## Decisions', ''] + [f"- **{row['regla']}**: {row['motiu']} ({row['font']}, {row['localitzador']})." for row in result['traca']]
    lines += ['', '## Pendents', ''] + [f"- {row['fet']}: {row['tipus']}" for row in result['preguntes_pendents']] or ['Cap.']
    lines += ['', '## Límits', ''] + ['- ' + item for item in result['limits']]
    lines += ['', '## Reproducció', ''] + [f'- {key}: `{value}`' for key, value in result['reproduccio'].items()]
    return '\n'.join(lines) + '\n'
