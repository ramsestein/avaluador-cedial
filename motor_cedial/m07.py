"""M07: reviewed product pathways. No online or generative decisions."""
import hashlib
import json
from pathlib import Path
from copy import deepcopy
from . import m06
from .m05 import InputError, PackageError, require, nonempty, valid_date, digest

ROOT = Path(__file__).resolve().parents[1]
VERSION = '0.1.0'
DESIGN = 'disseny/M07-via-reguladora/'
SOURCES = 'referencies/04_notes/verificacio-m07-2026-09-17/fonts-verificades.json'


def load_package(root=ROOT):
    try:
        lock = json.loads((root / 'motor_cedial/paquet-m07.lock.json').read_text())
        require(lock['modul'] == 'M07' and lock['versio'] == VERSION, 'Paquet M07 incompatible.')
        sources = json.loads((root / SOURCES).read_text())
        required = {DESIGN + 'taules-decisio.json', DESIGN + 'formulari.json', SOURCES,
                    'motor_cedial/contracte-m07.md', 'disseny/decisions/P-M07-001-via.md',
                    'motor_cedial/paquet-m06.lock.json'}
        required |= {'referencies/' + s['fitxer'] for s in sources.values()}
        paths = [x['ruta'] for x in lock['fitxers']]
        if set(paths) != required or len(paths) != len(required):
            raise PackageError('Inventari M07 incomplet o duplicat.')
        for entry in lock['fitxers']:
            path = (root / entry['ruta']).resolve()
            if root.resolve() not in path.parents or not path.is_file():
                raise PackageError('Fitxer M07 absent o fora del paquet.')
            if hashlib.sha256(path.read_bytes()).hexdigest() != entry['sha256']:
                raise PackageError('Paquet M07 modificat: revisar i versionar ' + entry['ruta'])
        return (lock, json.loads((root / (DESIGN + 'taules-decisio.json')).read_text()),
                json.loads((root / (DESIGN + 'formulari.json')).read_text())['preguntes'], sources)
    except (OSError, KeyError, TypeError, InputError, json.JSONDecodeError) as exc:
        raise PackageError('No es pot llegir el paquet M07: ' + str(exc)) from exc


def validate(data, questions):
    keys = {'schema_version', 'expedient', 'data_avaluacio', 'unitat', 'entrada_m06',
            'resultat_m06_sha256', 'evidencies', 'fets'}
    require(isinstance(data, dict) and set(data) == keys, 'Camps M07 absents o desconeguts.')
    require(data['schema_version'] == 'M07-1.0' and nonempty(data['expedient']), 'Esquema/expedient M07 invàlid.')
    require(valid_date(data['data_avaluacio']), 'Data M07 invàlida.')
    m06.validate(data['entrada_m06'])
    require(data['data_avaluacio'] >= data['entrada_m06']['data_avaluacio'], 'M07 no pot precedir M06.')
    keys_unit = {'id', 'solucio', 'versio', 'funcio', 'finalitat', 'context_us'}
    require(isinstance(data['unitat'], dict) and set(data['unitat']) == keys_unit and
            all(nonempty(v) for v in data['unitat'].values()), 'Unitat M07 invàlida.')
    sha = data['resultat_m06_sha256']
    require(isinstance(sha, str) and len(sha) == 64 and all(c in '0123456789abcdef' for c in sha), 'Empremta M06 invàlida.')
    require(isinstance(data['evidencies'], list), 'Evidències M07 invàlides.')
    ids = set()
    for e in data['evidencies']:
        require(isinstance(e, dict) and set(e) == {'id', 'referencia', 'localitzador'} and
                all(nonempty(v) for v in e.values()), 'Evidència M07 invàlida.')
        require(e['id'] not in ids, 'Evidència duplicada.')
        ids.add(e['id'])
    fields = {q['camp']: q['tipus'] for q in questions}
    require(isinstance(data['fets'], dict) and set(data['fets']) <= set(fields), 'Fets M07 desconeguts.')
    for name, obs in data['fets'].items():
        require(isinstance(obs, dict) and set(obs) <= m06.OBS_KEYS, name + ': observació invàlida.')
        require(obs.get('estat') in ['verificat', 'declarat', 'desconegut', 'contradictori'], name + ': estat invàlid.')
        value = obs.get('valor')
        valid = type(value) is bool if fields[name] == 'boolea' else isinstance(value, str) and value in fields[name]
        require(value is None or valid, name + ': valor invàlid.')
        require(obs['estat'] != 'desconegut' or value is None, name + ': desconegut requereix null.')
        links = obs.get('evidencies', [])
        require(isinstance(links, list) and all(isinstance(x, str) and x in ids for x in links), name + ': evidència inexistent.')
        for key in ['revisor', 'justificacio']:
            if key in obs:
                require(nonempty(obs[key]), name + ': metadada buida.')
        if 'data_revisio' in obs:
            require(valid_date(obs['data_revisio']) and obs['data_revisio'] <= data['data_avaluacio'], name + ': data invàlida.')
        if obs['estat'] == 'verificat':
            require(value is not None and bool(links) and all(k in obs for k in ['revisor', 'justificacio', 'data_revisio']), name + ': revisió incompleta.')


def evaluate(data):
    lock, tables, questions, sources = load_package()
    validate(data, questions)
    upstream = m06.evaluate(data['entrada_m06'])
    require(digest(upstream) == data['resultat_m06_sha256'], 'Empremta M06 diferent del resultat recalculat.')
    data = deepcopy(data)
    regime, cl = upstream['regim'], upstream['classe_proposada']
    missing, conflicts, used, trace, conditions = set(), set(), {}, [], []
    rules = {r['id']: r for r in tables['regles']}
    via, third, scope, inhouse = None, None, None, 'no_avaluada'
    no_app = False

    def fire(id, reason):
        r = rules['M07-' + id]
        trace.append({'regla': r['id'], 'motiu': reason, 'localitzador': r['localitzador'], 'naturalesa': r['naturalesa']})

    def read(name):
        obs = data['fets'].get(name, {'estat': 'desconegut', 'valor': None})
        used[name] = obs
        if obs['estat'] == 'contradictori':
            conflicts.add(name)
        elif obs['estat'] != 'verificat':
            missing.add(name)
        else:
            return obs['valor']
        return None

    def run():
        nonlocal via, third, scope, inhouse, no_app
        # Identity always gates even a non-applicable upstream result.
        if data['unitat'] != upstream['unitat'] or data['expedient'] != upstream['expedient']:
            conflicts.add('unitat_o_expedient')
        if read('mateixa_unitat') is False:
            conflicts.add('mateixa_unitat')
        if conflicts or missing:
            fire('G03', 'La identitat de la unitat no està acreditada.')
            return
        if upstream['estat'] in ['pendent_informacio', 'revisio_experta']:
            (conflicts if upstream['estat'] == 'revisio_experta' else missing).add('M06')
            fire('G01', 'Cal resoldre M06 abans de determinar la via.')
            return
        if upstream['estat'] == 'no_aplicable':
            no_app = True
            fire('G02', 'La classificació MDR/IVDR no és aplicable a aquesta unitat.')
            return
        require(upstream['estat'] == 'resolt' and regime in m06.CLASSES and cl in m06.CLASSES[regime], 'Resultat M06 no admès.')
        if data['data_avaluacio'] < '2024-05-26':
            conflicts.add('data_fora_cobertura')
            fire('G04', 'Aquest paquet no implementa calendaris anteriors a 26/05/2024.')
            return
        role = read('rol_revisat')
        if role is False:
            conflicts.add('rol_revisat')
        requested, special = read('via_solicitada'), read('via_especial')
        if requested in ['recerca', 'altra'] or special is True:
            conflicts.add('via_fora_cobertura')
            fire('G05', 'Cal una revisió de la via específica; no s’infereix cap exempció.')
            return
        if role is not True or special is not False or requested is None:
            fire('G03', 'Cal completar o revisar rols i selecció de via.')
            return
        if requested == 'ordinaria':
            via = 'ordinaria'
            if regime == 'MDR' and cl != 'I':
                third, scope = True, 'segons_classe_i_procediment'
                fire('O01', 'Classe MDR ' + cl + ': requereix organisme notificat.')
            elif regime == 'IVDR' and cl != 'A':
                third, scope = True, 'segons_classe_i_procediment'
                fire('O03', 'Classe IVDR ' + cl + ': requereix organisme notificat.')
            else:
                names = ['esteril'] + (['funcio_mesura', 'quirurgic_reutilitzable'] if regime == 'MDR' else [])
                values = {n: read(n) for n in names}
                third = any(v is True for v in values.values()) if all(v is not None for v in values.values()) else None
                scope = ', '.join(n for n, v in values.items() if v is True) if third else 'sense_organisme_notificat' if third is False else None
                fire('O02' if regime == 'MDR' else 'O04', 'Revisió dels supòsits especials de classe ' + cl + '.')
            return
        fire('H00', 'Revisió de les condicions de l’article 5(5).')
        extension = read('extensio_documentacio_nacional') if regime == 'IVDR' and cl != 'D' else None
        for row in tables['condicions_in_house']:
            applies, due = True, None
            kind = row['aplicabilitat']
            if kind == 'ivdr' and regime != 'IVDR':
                applies = False
            elif kind == 'equivalent' and regime == 'IVDR' and data['data_avaluacio'] < '2030-12-31':
                applies, due = False, '2030-12-31'
            elif kind == 'documentacio' and regime == 'IVDR' and cl != 'D':
                applies = extension
            value = read(row['camp']) if applies is True else None
            status = ('pendent_aplicabilitat' if applies is None else 'futura' if due else 'no_aplicable') if applies is not True else 'verificada' if value is True else 'no_acreditada' if value is False else 'pendent'
            if applies is True and value is False:
                conflicts.add(row['camp'])
            conditions.append({'regla': row['id'], 'fet': row['camp'], 'estat': status,
                'exigible_des_de': due, 'font': 'REF-DOC-001' if regime == 'MDR' else 'REF-DOC-002',
                'localitzador': row['articles'][regime], 'naturalesa': row['naturalesa'],
                'evidencia_esperada': row['evidencia'], 'observacio': used.get(row['camp']) if applies is True else None})
        if conflicts:
            inhouse = 'no_acreditada'
        elif missing:
            inhouse = 'pendent'
        else:
            inhouse, via, third, scope = 'sustentada_pels_fets_revisats', 'in_house_art_5_5', False, 'excepcio_art_5_5'
            fire('H15', 'Totes les condicions aplicables disposen de revisió favorable registrada.')

    run()
    state = 'revisio_experta' if conflicts else 'pendent_informacio' if missing else 'no_aplicable' if no_app else 'resolt'
    question_map = {q['camp']: q['id'] for q in questions}
    return {'modul': 'M07', 'versio_motor': VERSION, 'mode': 'prototip_no_aprovat', 'habilitat_per_dictamens': False,
        'expedient': data['expedient'], 'data_avaluacio': data['data_avaluacio'], 'unitat': data['unitat'],
        'estat': state, 'regim': regime, 'classe_proposada': cl,
        'via_producte': via if state == 'resolt' else None,
        'avaluacio_tercers_requerida': third if state == 'resolt' else None,
        'abast_tercers': scope if state == 'resolt' else None, 'estat_in_house': inhouse,
        'condicions_via': conditions, 'traca': trace, 'fets_utilitzats': used, 'evidencies': data['evidencies'],
        'preguntes_pendents': [{'fet': n, 'tipus': 'revisio' if n in conflicts else 'informacio',
            'pregunta': question_map.get(n), 'accio': 'Resoldre el resultat M06.' if n == 'M06' else 'Aportar o revisar la justificació documentada.'} for n in sorted(missing | conflicts)],
        'resultat_m06': upstream, 'resultat_m06_sha256': digest(upstream), 'fonts': sources,
        'reproduccio': {'entrada_sha256': digest(data), 'paquet_sha256': digest(lock),
            'motor_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), 'politica': 'P-M07-001'},
        'limits': ['No és un dictamen ni una autorització d’ús; no acredita CE ni conformitat global.',
            'Tercers es refereix només a l’avaluació de conformitat MDR/IVDR de la via resolta; M11 ha de valorar separadament AI Act.',
            'M04 encara no és executable: els actors i rols requereixen revisió documental externa registrada.',
            'Normativa nacional no codificada: requereix informe expert per resoldre in house.',
            'Paquet normatiu congelat a 17/09/2026; dates posteriors són càlculs amb aquest paquet, sense comprovació automàtica de vigència.',
            'No autentica documents ni revisors; cobertura limitada de vies especials i recerca.']}


def report(result):
    def safe(value):
        return str(value).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('\n', ' ').replace('|', '\\|')
    third = result['avaluacio_tercers_requerida']
    lines = ['# Resultat de prova — M07', '', '**PROTOTIP NO APROVAT · No és un dictamen CEDIAL.**', '',
        '- Expedient: ' + safe(result['expedient']), '- Estat: ' + result['estat'],
        '- Via: ' + (result['via_producte'] or 'Pendent / no aplicable'),
        '- Organisme notificat: ' + ('pendent / no aplicable' if third is None else 'sí' if third else 'no, dins la via indicada'),
        '- Abast: ' + (result['abast_tercers'] or 'pendent / no aplicable'), '', '## Decisions', '']
    lines += [f"- {r['regla']}: {safe(r['motiu'])} ({safe(r['localitzador'])})." for r in result['traca']]
    lines += ['', '## Condicions de la via', '', '| Condició | Estat | Font |', '|---|---|---|']
    lines += [f"| {r['fet']} | {r['estat']} | {r['font']}, {r['localitzador'] or '—'} |" for r in result['condicions_via']]
    lines += ['', '## Qüestions pendents', '']
    lines += [f"- {safe(r['fet'])}: {r['tipus']}. {r['accio']}" for r in result['preguntes_pendents']] or ['Cap dins la cobertura del prototip.']
    lines += ['', '## Límits', ''] + ['- ' + s for s in result['limits']]
    lines += ['', '## Reproducció', ''] + [f'- {k}: `{v}`' for k, v in result['reproduccio'].items()]
    return '\n'.join(lines) + '\n'
