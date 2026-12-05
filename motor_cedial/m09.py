"""M09 0.1.0: deterministic AI Act scope assessment under P-M09-001."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path

from . import m08
from .m05 import InputError, PackageError, require, nonempty, valid_date, digest

ROOT = Path(__file__).resolve().parents[1]
VERSION = '0.1.0'
DESIGN = 'disseny/M09-ambit-ai-act/'
SOURCES = 'referencies/04_notes/verificacio-m09-2026-09-19/fonts-verificades.json'
FACTS = {
    'mateixa_unitat', 'actors_i_territori_revisats', 'proveidor_o_posada_mercat_ue',
    'desplegador_ue', 'sortida_uses_ue', 'importador_o_distribuidor_ue',
    'fabricant_producte_ue', 'persones_afectades_ue',
    'finalitat_exclusiva_militar_defensa_seguretat', 'finalitat_mixta_o_no_exclosa',
    'cooperacio_tercer_pais', 'garanties_drets_fonamentals',
    'recerca_desenvolupament_premercat', 'prova_condicions_reals',
    'recerca_cientifica_exclusiva', 'desplegador_persona_activitat_personal_no_professional'
}


def load_package(root=ROOT):
    try:
        lock = json.loads((root / 'motor_cedial/paquet-m09.lock.json').read_text(encoding='utf-8'))
        require(lock['modul'] == 'M09' and lock['versio'] == VERSION, 'Paquet M09 incompatible.')
        sources = json.loads((root / SOURCES).read_text(encoding='utf-8'))
        required = {DESIGN + 'taules-decisio.json', DESIGN + 'formulari.json', SOURCES,
                    'motor_cedial/contracte-m09.md', 'disseny/decisions/P-M09-001-ambit.md',
                    'motor_cedial/paquet-m08.lock.json'}
        required |= {'referencies/' + source['fitxer'] for source in sources.values() if 'fitxer' in source}
        paths = [entry['ruta'] for entry in lock['fitxers']]
        require(set(paths) == required and len(paths) == len(required), 'Inventari M09 incomplet o duplicat.')
        for entry in lock['fitxers']:
            path = (root / entry['ruta']).resolve()
            require(root.resolve() in path.parents and path.is_file(), 'Fitxer M09 absent o fora del paquet.')
            require(hashlib.sha256(path.read_bytes()).hexdigest() == entry['sha256'], 'Paquet M09 modificat: revisar i versionar ' + entry['ruta'])
        table = json.loads((root / (DESIGN + 'taules-decisio.json')).read_text(encoding='utf-8'))
        questions = json.loads((root / (DESIGN + 'formulari.json')).read_text(encoding='utf-8'))['preguntes']
        return lock, {row['id']: row for row in table['regles']}, questions, sources
    except (OSError, KeyError, TypeError, InputError, json.JSONDecodeError) as exc:
        raise PackageError('No es pot llegir el paquet M09: ' + str(exc)) from exc


def validate(data, questions=None):
    if questions is None:
        _, _, questions, _ = load_package()
    required = {'schema_version', 'expedient', 'data_avaluacio', 'unitat', 'entrada_m08',
                'resultat_m08_sha256', 'evidencies', 'fets'}
    require(isinstance(data, dict) and set(data) == required, 'M09: camps arrel absents o desconeguts.')
    require(data['schema_version'] == 'M09-1.0' and nonempty(data['expedient']), 'M09: esquema o expedient invàlid.')
    require(valid_date(data['data_avaluacio']), 'M09: data invàlida.')
    m08.validate(data['entrada_m08'])
    require(data['data_avaluacio'] >= data['entrada_m08']['data_avaluacio'], 'M09 no pot precedir M08.')
    unit_keys = {'id', 'solucio', 'versio', 'funcio', 'finalitat', 'context_us'}
    require(isinstance(data['unitat'], dict) and set(data['unitat']) == unit_keys and all(nonempty(value) for value in data['unitat'].values()), 'M09: unitat invàlida.')
    sha = data['resultat_m08_sha256']
    require(isinstance(sha, str) and len(sha) == 64 and all(c in '0123456789abcdef' for c in sha), 'M09: empremta M08 invàlida.')
    require(isinstance(data['evidencies'], list), 'M09: evidències ha de ser una llista.')
    ids = set()
    for evidence in data['evidencies']:
        require(isinstance(evidence, dict) and set(evidence) == {'id', 'referencia', 'localitzador'} and all(nonempty(value) for value in evidence.values()), 'M09: evidència invàlida.')
        require(evidence['id'] not in ids, 'M09: evidència duplicada.')
        ids.add(evidence['id'])
    require(isinstance(data['fets'], dict) and set(data['fets']) <= FACTS, 'M09: fet desconegut.')
    for name, observation in data['fets'].items():
        require(isinstance(observation, dict) and set(observation) <= m08.OBS_KEYS, name + ': observació invàlida.')
        require(observation.get('estat') in ['verificat', 'declarat', 'desconegut', 'contradictori'], name + ': estat invàlid.')
        value = observation.get('valor')
        require(value is None or type(value) is bool, name + ': valor invàlid.')
        require(observation['estat'] != 'desconegut' or value is None, name + ': desconegut requereix null.')
        links = observation.get('evidencies', [])
        require(isinstance(links, list) and all(isinstance(item, str) and item in ids for item in links), name + ': evidència inexistent.')
        for field in ['revisor', 'justificacio']:
            if field in observation:
                require(nonempty(observation[field]), name + ': metadada invàlida.')
        if 'data_revisio' in observation:
            require(valid_date(observation['data_revisio']) and observation['data_revisio'] <= data['data_avaluacio'], name + ': data de revisió invàlida.')
        if observation['estat'] == 'verificat':
            require(value is not None and bool(links) and all(field in observation for field in ['revisor', 'data_revisio', 'justificacio']), name + ': revisió incompleta.')


def evaluate(data):
    lock, rules, questions, sources = load_package()
    validate(data, questions)
    upstream = m08.evaluate(data['entrada_m08'])
    require(digest(upstream) == data['resultat_m08_sha256'], 'M09: empremta M08 diferent del resultat recalculat.')
    data = deepcopy(data)
    used, missing, conflicts, trace, exclusions = {}, set(), set(), [], []
    scope = None

    def fire(code, reason):
        rule = rules['M09-' + code]
        trace.append({'regla': rule['id'], 'motiu': reason, 'font': rule['font'], 'localitzador': rule['localitzador'], 'naturalesa': rule['naturalesa']})

    def read(name, material=True):
        observation = data['fets'].get(name, {'estat': 'desconegut', 'valor': None})
        used[name] = observation
        if observation['estat'] == 'contradictori':
            conflicts.add(name)
        elif observation['estat'] != 'verificat' and material:
            missing.add(name)
        return observation['valor'] if observation['estat'] == 'verificat' else None

    if data['unitat'] != upstream['unitat'] or data['expedient'] != upstream['expedient']:
        conflicts.add('unitat_o_expedient')
    same = read('mateixa_unitat')
    if same is False:
        conflicts.add('mateixa_unitat')
    if upstream['estat'] == 'revisio_experta':
        conflicts.add('M08')
    elif upstream['estat'] == 'pendent_informacio':
        missing.add('M08')
    elif upstream['es_sistema_ia'] is False:
        fire('G01', 'M08 no acredita un sistema d’IA per a aquesta unitat.')
        scope = 'no_aplicable_no_sistema_ia'
    if scope is None and not conflicts and not missing:
        actors = read('actors_i_territori_revisats')
        if actors is False:
            conflicts.add('actors_i_territori_revisats')
        military = read('finalitat_exclusiva_militar_defensa_seguretat')
        mixed = read('finalitat_mixta_o_no_exclosa')
        third_country = read('cooperacio_tercer_pais')
        safeguards = read('garanties_drets_fonamentals', third_country is True)
        premarket = read('recerca_desenvolupament_premercat')
        science = read('recerca_cientifica_exclusiva')
        real_world = read('prova_condicions_reals', premarket is True or science is True)
        personal = read('desplegador_persona_activitat_personal_no_professional', False)
        if military is True and mixed is True:
            conflicts.add('finalitat_militar_mixta')
        if third_country is True and safeguards is False:
            conflicts.add('garanties_drets_fonamentals')
        if (premarket is True or science is True) and real_world is True:
            conflicts.add('prova_condicions_reals')
        if personal is True:
            exclusions.append({'id': 'art_2_10', 'abast': 'obligacions_del_desplegador_persona_fisica', 'estat': 'acreditada'})
            fire('E06', 'Activitat personal i no professional: exclusió limitada a les obligacions d’aquest desplegador.')
        if not conflicts and not missing:
            if military is True and mixed is False:
                scope = 'exclusio_militar_defensa_seguretat'
                exclusions.append({'id': 'art_2_3', 'abast': 'finalitat_exclusiva_verificada', 'estat': 'acreditada'})
                fire('E01', 'Finalitat exclusivament militar, de defensa o de seguretat nacional acreditada.')
            elif military is True and mixed is True:
                fire('E02', 'Finalitat mixta: no és possible aplicar l’exclusió de finalitat exclusiva.')
            elif third_country is True and safeguards is True:
                scope = 'exclusio_cooperacio_tercer_pais'
                exclusions.append({'id': 'art_2_4', 'abast': 'marc_cooperacio_verificat', 'estat': 'acreditada'})
                fire('E03', 'Cooperació de tercer país amb garanties adequades acreditada.')
            elif premarket is True and real_world is False:
                scope = 'exclusio_recerca_premercat'
                exclusions.append({'id': 'art_2_8', 'abast': 'activitat_premercat_verificada', 'estat': 'acreditada'})
                fire('E04', 'Activitat de recerca, prova o desenvolupament abans de mercat i sense condicions reals.')
            elif science is True and real_world is False:
                scope = 'exclusio_recerca_cientifica'
                exclusions.append({'id': 'art_2_6', 'abast': 'finalitat_cientifica_exclusiva_verificada', 'estat': 'acreditada'})
                fire('E05', 'Sistema i sortides destinats exclusivament a recerca i desenvolupament científic.')
            else:
                connections = [read(name) for name in ['proveidor_o_posada_mercat_ue', 'desplegador_ue', 'sortida_uses_ue', 'importador_o_distribuidor_ue', 'fabricant_producte_ue', 'persones_afectades_ue']]
                if any(value is None for value in connections):
                    fire('G02', 'Cal completar la connexió territorial o personal amb la Unió.')
                elif any(connections):
                    scope = 'dins_ambit'
                    fire('A01', 'S’ha acreditat almenys una connexió amb la Unió.')
                else:
                    scope = 'fora_ambit_territorial'
                    fire('A02', 'No s’ha acreditat cap connexió amb la Unió dins de la cobertura del prototip.')
    if conflicts:
        state, scope = 'revisio_experta', None
        fire('X01', 'Hi ha contradiccions, prova en condicions reals o una exclusió incompatible.')
    elif missing:
        state, scope = 'pendent_informacio', None
        fire('G02', 'Falta informació revisada per determinar l’àmbit o una exclusió.')
    elif scope == 'no_aplicable_no_sistema_ia':
        state = 'no_aplicable'
    else:
        state = 'resolt'
    questions_by_fact = {row['camp']: row['id'] for row in questions}
    return {'modul': 'M09', 'versio_motor': VERSION, 'mode': 'prototip_no_aprovat', 'habilitat_per_dictamens': False,
            'expedient': data['expedient'], 'data_avaluacio': data['data_avaluacio'], 'unitat': data['unitat'],
            'estat': state, 'ambit_ia': scope, 'exclusions_justificades': exclusions, 'traca': trace,
            'fets_utilitzats': used, 'evidencies': data['evidencies'],
            'preguntes_pendents': [{'fet': item, 'tipus': 'revisio' if item in conflicts else 'informacio',
                'pregunta': questions_by_fact.get(item), 'accio': 'Resoldre M08.' if item == 'M08' else 'Aportar o revisar la justificació documentada.'} for item in sorted(missing | conflicts)],
            'resultat_m08': upstream, 'resultat_m08_sha256': digest(upstream), 'fonts': sources,
            'reproduccio': {'entrada_sha256': digest(data), 'paquet_sha256': digest(lock),
                'motor_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), 'politica': 'P-M09-001'},
            'limits': ['Prototip no aprovat: no determina prohibicions, risc, GPAI, rols, obligacions ni dictamen CEDIAL.',
                'No implementa l’article 2(12) sobre programari lliure o de codi obert; depèn de M10, M11 i M13.',
                'Les exclusions només cobreixen l’activitat, finalitat o actor acreditat i no exclouen altres normes aplicables.',
                'El text legal consolidat local continua pendent; vegeu verificació M09.']}


def report(result):
    safe = lambda value: str(value).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('\n', ' ')
    lines = ['# Resultat de prova — M09', '', '**PROTOTIP NO APROVAT · No és un dictamen CEDIAL.**', '',
             '- Expedient: ' + safe(result['expedient']), '- Estat: **' + result['estat'] + '**',
             '- Àmbit AI Act: **' + (result['ambit_ia'] or 'pendent / revisió') + '**', '', '## Decisions', '']
    lines += [f"- **{row['regla']}**: {safe(row['motiu'])} ({row['font']}, {safe(row['localitzador'])}; {row['naturalesa']})." for row in result['traca']]
    lines += ['', '## Exclusions acreditades', '']
    lines += [f"- {safe(row['id'])}: {safe(row['abast'])}." for row in result['exclusions_justificades']] or ['Cap dins la cobertura del prototip.']
    lines += ['', '## Informació i revisió pendents', '']
    lines += [f"- {safe(row['fet'])}: {row['tipus']} · {row['pregunta'] or 'revisió tècnica'}" for row in result['preguntes_pendents']] or ['Cap dins la cobertura del prototip.']
    lines += ['', '## Límits', ''] + ['- ' + item for item in result['limits']]
    lines += ['', '## Reproducció', ''] + [f'- {key}: `{value}`' for key, value in result['reproduccio'].items()]
    return '\n'.join(lines) + '\n'
