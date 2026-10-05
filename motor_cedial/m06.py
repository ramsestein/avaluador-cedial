"""M06 0.1.0: deterministic prototype implementing P-M06-001/P-M06-002."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path

from . import m05
from .m05 import InputError, PackageError, require, nonempty, valid_date, digest

ROOT = Path(__file__).resolve().parents[1]
VERSION = '0.1.0'
SPEC = 'disseny/M06-classificacio-mdr-ivdr/taules-decisio.json'
FORM = 'disseny/M06-classificacio-mdr-ivdr/formulari.json'
SOURCES = 'referencies/04_notes/verificacio-m06-2026-09-17/fonts-verificades.json'
CLASSES = {'MDR': ['I', 'IIa', 'IIb', 'III'], 'IVDR': ['A', 'B', 'C', 'D']}
MDR = [
    ('decisio_diagnostic_terapia', 'D01', 'IIa'),
    ('impacte_mort_irreversible', 'D02', 'III'),
    ('impacte_greu_cirurgia', 'D03', 'IIb'),
    ('monitoratge_fisiologic', 'D04', 'IIa'),
    ('monitoratge_vital_perill_immediat', 'D05', 'IIb'),
    ('contracepcio', 'D06', 'IIb'),
]
IVDR = [
    ('ivd_r1_donacions', 'V01', 'D'), ('ivd_r1_propagacio', 'V02', 'D'),
    ('ivd_r1_carrega', 'V03', 'D'), ('ivd_r2_compatibilitat', 'V04', 'C'),
    ('ivd_r2_marcador_d', 'V05', 'D'),
] + [('ivd_r3_' + letter, f'V{i:02}', 'C') for i, letter in enumerate('abcdefghijklm', 6)]
EXCEPTIONS = ['cap', 'embaras', 'fertilitat', 'colesterol', 'glucosa_orina',
              'eritrocits_orina', 'leucocits_orina', 'bacteris_orina']
FACTS = {name: bool for name, _, _ in MDR + IVDR}
FACTS.update(mateixa_unitat=bool, bucle_tancat=bool, autodiagnostic=bool, prop_pacient=bool,
             relacio=['independent', 'nomes_control', 'control_i_finalitat_propia', 'accessori'],
             excepcio_autodiagnostic=EXCEPTIONS, ivd_r5=['descartada', 'allegada'],
             ivd_controls=['descartats', 'allegat'])
SCREEN = {
    'MDR': [str(i) for i in range(1, 23) if i != 11] + ['11a', '11b', '11c'],
    'IVDR': ['1.1', '1.2', '1.3', '2', '2D'] + ['3' + c for c in 'abcdefghijklm'] +
            ['4a', '4b', '5', '6', '7'] + ['IR1.' + str(i) for i in range(1, 11)],
}
OBS_KEYS = {'valor', 'estat', 'evidencies', 'revisor', 'data_revisio', 'justificacio'}


def load_package(root=ROOT):
    try:
        lock = json.loads((root / 'motor_cedial/paquet-m06.lock.json').read_text())
        if lock['versio'] != VERSION or lock['modul'] != 'M06':
            raise PackageError('Versió de paquet M06 incompatible.')
        required = {SPEC, FORM, SOURCES, 'motor_cedial/contracte-m06.md',
                    'disseny/decisions/P-M06-002-implementacio.md', 'motor_cedial/paquet-m05.lock.json'}
        sources = json.loads((root / SOURCES).read_text())
        required |= {'referencies/' + x['fitxer'] for x in sources.values()}
        paths = [x['ruta'] for x in lock['fitxers']]
        if set(paths) != required or len(paths) != len(required):
            raise PackageError('Inventari de paquet M06 incomplet o duplicat.')
        for entry in lock['fitxers']:
            path = (root / entry['ruta']).resolve()
            if root.resolve() not in path.parents or not path.is_file():
                raise PackageError('Fitxer absent o fora del paquet: ' + entry['ruta'])
            if hashlib.sha256(path.read_bytes()).hexdigest() != entry['sha256']:
                raise PackageError('Paquet M06 modificat; cal revisar i versionar: ' + entry['ruta'])
        rules = json.loads((root / SPEC).read_text())['regles']
        questions = json.loads((root / FORM).read_text())['preguntes']
        return lock, {r['id']: r for r in rules}, sources, questions
    except (OSError, KeyError, TypeError, json.JSONDecodeError) as exc:
        raise PackageError('No es pot llegir el paquet M06: ' + str(exc)) from exc


def validate(data):
    required = {'schema_version', 'expedient', 'data_avaluacio', 'unitat', 'entrada_m05',
                'resultat_m05_sha256', 'evidencies', 'fets', 'cribratge'}
    require(isinstance(data, dict) and required <= set(data) <= required | {'dispositiu_controlat', 'classe_previa'},
            'M06: camps arrel absents o desconeguts.')
    require(data['schema_version'] == 'M06-1.0' and nonempty(data['expedient']), 'Esquema o expedient invàlid.')
    require(valid_date(data['data_avaluacio']), 'Data M06 invàlida.')
    m05.validate(data['entrada_m05'])
    require(data['data_avaluacio'] >= data['entrada_m05']['data_avaluacio'], 'M06 no pot precedir M05.')
    unit_keys = {'id', 'solucio', 'versio', 'funcio', 'finalitat', 'context_us'}
    require(isinstance(data['unitat'], dict) and set(data['unitat']) == unit_keys and
            all(nonempty(x) for x in data['unitat'].values()), 'Unitat M06 invàlida.')
    sha = data['resultat_m05_sha256']
    require(isinstance(sha, str) and len(sha) == 64 and all(c in '0123456789abcdef' for c in sha), 'Empremta M05 invàlida.')
    evidence = data['evidencies']
    require(isinstance(evidence, list), 'evidencies ha de ser una llista.')
    ids = set()
    for e in evidence:
        require(isinstance(e, dict) and set(e) == {'id', 'referencia', 'localitzador'} and
                all(nonempty(x) for x in e.values()), 'Evidència M06 invàlida.')
        require(e['id'] not in ids, 'Evidència M06 duplicada.')
        ids.add(e['id'])

    def observation(obs, allowed, name):
        require(isinstance(obs, dict) and set(obs) <= OBS_KEYS, name + ': observació invàlida.')
        require(obs.get('estat') in ['verificat', 'declarat', 'desconegut', 'contradictori'], name + ': estat invàlid.')
        value = obs.get('valor')
        ok = type(value) is bool if allowed is bool else isinstance(value, str) and value in allowed
        require(value is None or ok, name + ': valor invàlid.')
        require(obs['estat'] != 'desconegut' or value is None, name + ': desconegut requereix null.')
        links = obs.get('evidencies', [])
        require(isinstance(links, list) and all(isinstance(x, str) and x in ids for x in links), name + ': evidència inexistent.')
        for field in ['revisor', 'justificacio']:
            if field in obs:
                require(nonempty(obs[field]), name + ': ' + field + ' invàlid.')
        if 'data_revisio' in obs:
            require(valid_date(obs['data_revisio']) and obs['data_revisio'] <= data['data_avaluacio'], name + ': data de revisió invàlida.')
        if obs['estat'] == 'verificat':
            require(value is not None and bool(links) and all(k in obs for k in ['revisor', 'justificacio', 'data_revisio']),
                    name + ': verificació sense evidència, revisor, data o justificació.')

    require(isinstance(data['fets'], dict) and set(data['fets']) <= set(FACTS), 'Fets M06 desconeguts.')
    for name, obs in data['fets'].items():
        observation(obs, FACTS[name], name)
    screen = data['cribratge']
    require(isinstance(screen, dict) and set(screen) <= set(CLASSES), 'Cribratge: règim invàlid.')
    for regime, rows in screen.items():
        require(isinstance(rows, dict) and set(rows) <= set(SCREEN[regime]), 'Cribratge: regla desconeguda.')
        for name, obs in rows.items():
            observation(obs, ['aplicable', 'no_aplicable'], 'cribratge.' + regime + '.' + name)
    for key in ['dispositiu_controlat', 'classe_previa']:
        obj = data.get(key)
        if obj is None:
            continue
        keys = {'unitat', 'regim', 'classe', 'revisio'}
        if key == 'classe_previa':
            keys |= {'autor', 'data', 'regles'}
        require(isinstance(obj, dict) and set(obj) == keys, key + ': camps invàlids.')
        require(isinstance(obj['unitat'], dict) and set(obj['unitat']) == unit_keys and
                all(nonempty(x) for x in obj['unitat'].values()), key + ': unitat invàlida.')
        require(isinstance(obj['regim'], str) and obj['regim'] in CLASSES and
                isinstance(obj['classe'], str) and obj['classe'] in CLASSES[obj['regim']], key + ': classe/règim invàlid.')
        observation(obj['revisio'], bool, key + '.revisio')
        if key == 'classe_previa':
            require(nonempty(obj['autor']) and valid_date(obj['data']) and obj['data'] <= data['data_avaluacio'], 'Classe prèvia: auteur/data invàlid.')
            require(isinstance(obj['regles'], list) and bool(obj['regles']) and all(nonempty(x) for x in obj['regles']), 'Classe prèvia: regles absents.')


def evaluate(data):
    """Re-run M05, verify its fingerprint, then classify reviewed facts. No I/O mutations."""
    validate(data)
    lock, rules, sources, questions = load_package()
    upstream = m05.evaluate(data['entrada_m05'])
    require(digest(upstream) == data['resultat_m05_sha256'], 'L’empremta no correspon al resultat M05 recalculat.')
    data = deepcopy(data)
    regime = upstream['regim']
    used, missing, conflicts, trace, candidates = {}, set(), set(), [], []
    screen_trace = []
    previous_state = 'no_aportada'
    not_applicable = False

    def fire(id, reason):
        rule = rules['M06-' + id]
        trace.append({'regla': rule['id'], 'motiu': reason, 'font': rule['font'],
                      'localitzador': rule['localitzador'], 'naturalesa': rule['naturalesa']})

    def issue(name, conflict=False):
        (conflicts if conflict else missing).add(name)

    def read_obs(name, obs):
        obs = obs or {'valor': None, 'estat': 'desconegut'}
        used[name] = obs
        if obs['estat'] == 'contradictori':
            issue(name, True)
            return None
        if obs['estat'] != 'verificat':
            issue(name)
            return None
        return obs['valor']

    def read(name):
        return read_obs(name, data['fets'].get(name))

    def candidate(cl, id, facts):
        fire(id, 'Classe candidata ' + cl + ': ' + ', '.join(facts))
        r = rules['M06-' + id]
        candidates.append({'classe': cl, 'regla': r['id'], 'fets': facts,
                           'font': r['font'], 'localitzador': r['localitzador']})

    def dependent(child, parent, values):
        # An explicit positive child with a false parent is never silently ignored.
        obs = data['fets'].get(child, {})
        if values[parent] is False and obs.get('estat') == 'verificat' and obs.get('valor') is True:
            read(child)
            issue(child + ':premissa', True)
        if values[parent] is True:
            values[child] = read(child)
        elif values[parent] is False:
            values[child] = False
        else:
            values[child] = None

    def screen(expected):
        rows = data['cribratge'].get(regime, {})
        for name in SCREEN[regime]:
            label = 'cribratge.' + regime + '.' + name
            value = read_obs(label, rows.get(name))
            screen_trace.append({'regla_normativa': name, 'valor': value,
                                 'observacio': used[label]})
            if value is None:
                continue
            applies = value == 'aplicable'
            if regime == 'IVDR' and name in ['IR1.5', 'IR1.6'] and applies:
                issue(label + ':calibrador_control', True)
                fire('V24', 'La matriu al·lega calibrador/material de control: ' + name)
            if name in expected:
                if expected[name] is not None and applies != expected[name]:
                    issue(label + ':discrepancia', True)
            elif not name.startswith('IR') and applies:
                issue(label + ':fora_cobertura', True)
                fire('D08' if regime == 'MDR' else 'V22', 'Regla fora de cobertura detallada: ' + name)

    def classify():
        nonlocal not_applicable, previous_state
        same = read('mateixa_unitat')
        if same is False or data['unitat'] != upstream['unitat']:
            issue('unitat', True)
        closed_obs = data['fets'].get('bucle_tancat', {})
        if same is None and closed_obs.get('estat') == 'verificat' and closed_obs.get('valor') is True:
            read('bucle_tancat')
            issue('bucle_tancat:limit_sistema', True)
            fire('D07', 'Sistema tancat amb unitat encara no delimitada.')
        if conflicts:
            fire('G03', 'La unitat/finalitat no coincideix amb M05 o és contradictòria.')
            return
        if upstream['estat'] in ['revisio_experta', 'fora_cobertura']:
            issue('M05', True)
            fire('G03', 'M05 requereix revisió o és fora de cobertura.')
            return
        if upstream['estat'] != 'resolt':
            issue('M05')
            fire('G01', 'Qualificació/règim pendent a M05.')
            return
        if same is not True:
            return
        if upstream['qualificacio'] == 'no_mdsw_via_ordinaria':
            not_applicable = True
            fire('G02', 'M05 resol la no-aplicabilitat per la via avaluada.')
            return
        if regime not in CLASSES:
            issue('regim')
            fire('G01', 'Règim no resolt.')
            return
        relation = read('relacio')
        if relation is None:
            return
        control = relation in ['nomes_control', 'control_i_finalitat_propia']
        own = upstream['qualificacio'] == 'mdsw_propi'
        source_control = upstream['relacions'].get('control_dispositiu')
        if source_control is not None and control != source_control:
            issue('relacio:M05', True)
        if (relation == 'nomes_control' and own or relation == 'control_i_finalitat_propia' and not own or
                relation == 'accessori' and upstream['qualificacio'] != 'accessori' or
                relation == 'independent' and upstream['qualificacio'] in ['accessori', 'software_control']):
            issue('relacio:qualificacio', True)
        if relation == 'accessori':
            fire('G05', 'L’accessori es classifica per si mateix; no hereta classe per connexió.')
        if control:
            device = data.get('dispositiu_controlat')
            if device is None:
                issue('dispositiu_controlat')
            else:
                reviewed = read_obs('dispositiu_controlat', device['revisio'])
                if device['regim'] != regime or reviewed is False:
                    issue('dispositiu_controlat', True)
                elif reviewed is True:
                    id = 'G06' if relation == 'nomes_control' else 'G07' if regime == 'MDR' else 'G08'
                    candidate(device['classe'], id, ['relacio', 'dispositiu_controlat'])
            if relation == 'control_i_finalitat_propia' and regime == 'IVDR':
                issue('combinacio_IVDR', True)
                fire('G08', 'Finalitat pròpia amb control IVD: revisió de la combinació.')

        values, expected = {}, {}
        if regime == 'MDR':
            for name in ['decisio_diagnostic_terapia', 'monitoratge_fisiologic', 'contracepcio', 'bucle_tancat']:
                values[name] = read(name)
            for child, parent in [('impacte_mort_irreversible', 'decisio_diagnostic_terapia'),
                                  ('impacte_greu_cirurgia', 'decisio_diagnostic_terapia'),
                                  ('monitoratge_vital_perill_immediat', 'monitoratge_fisiologic')]:
                dependent(child, parent, values)
            for name, id, cl in MDR:
                if values[name] is True:
                    candidate(cl, id, [name])
            closed = values['bucle_tancat']
            if closed is True:
                issue('bucle_tancat:limit_sistema', True)
                fire('D07', 'Regla 22: candidata III del sistema; límit del software a revisar.')
            decision, monitoring = values['decisio_diagnostic_terapia'], values['monitoratge_fisiologic']
            residual = None if decision is None or monitoring is None else not decision and not monitoring and relation != 'nomes_control'
            expected = {'11a': decision, '11b': monitoring, '11c': residual,
                        '15': values['contracepcio'], '22': closed}
            # Rule 13 overlaps the residual active-device route, but adds no lower-class shortcut.
            expected['13'] = None if any(v is None for v in [decision, monitoring, values['contracepcio'], closed]) else bool(residual and not values['contracepcio'] and not closed)
            screen(expected)
            if residual is True and not candidates and not missing and not conflicts:
                candidate('I', 'D09', ['cribratge.MDR'])
        else:
            for name, _, _ in IVDR:
                if name != 'ivd_r2_marcador_d':
                    values[name] = read(name)
            dependent('ivd_r2_marcador_d', 'ivd_r2_compatibilitat', values)
            for name, id, cl in IVDR:
                if values[name] is True:
                    candidate(cl, id, [name])
            selftest = read('autodiagnostic')
            if selftest is True:
                exception = read('excepcio_autodiagnostic')
                if exception is not None:
                    candidate('C' if exception == 'cap' else 'B', 'V19' if exception == 'cap' else 'V20',
                              ['autodiagnostic', 'excepcio_autodiagnostic'])
            elif selftest is False:
                obs = data['fets'].get('excepcio_autodiagnostic', {})
                if obs.get('estat') == 'verificat' and obs.get('valor') not in [None, 'cap']:
                    read('excepcio_autodiagnostic')
                    issue('excepcio_autodiagnostic:premissa', True)
            near = read('prop_pacient')
            if near is True:
                fire('V21', 'L’entorn de prova no assigna una classe per si sol.')
            r5, controls = read('ivd_r5'), read('ivd_controls')
            if r5 == 'allegada':
                issue('ivd_r5', True)
                fire('V22', 'Revisar encaix específic de la Regla 5.')
            if controls == 'allegat':
                issue('ivd_controls', True)
                fire('V24', 'Revisar calibrador/material de control i valors assignats.')
            expected = {key: values[name] for key, (name, _, _) in zip(['1.1', '1.2', '1.3', '2', '2D'] + ['3' + c for c in 'abcdefghijklm'], IVDR)}
            expected.update({'4a': selftest, '4b': near, '5': None if r5 is None else r5 == 'allegada',
                             '7': None if controls is None else controls == 'allegat'})
            # Near-patient testing does not remove Rule 6 as a residual possibility.
            residual_values = list(values.values()) + [selftest, None if r5 is None else r5 == 'allegada']
            residual = None if any(v is None for v in residual_values) else not any(residual_values) and relation != 'nomes_control'
            expected['6'] = residual
            screen(expected)
            if residual is True and not candidates and not missing and not conflicts:
                candidate('B', 'V23', ['cribratge.IVDR'])
        if not own and any(v is True for v in values.values()):
            issue('qualificacio:funcions_propies', True)
        if relation == 'nomes_control' and regime == 'IVDR' and selftest is True:
            issue('nomes_control:autodiagnostic', True)
        if candidates:
            fire('G09', 'S’aplica la classe màxima de les candidates del mateix règim.')
        previous = data.get('classe_previa')
        if previous:
            fire('G10', 'Recalcular i contrastar amb la classe aportada.')
            reviewed = read_obs('classe_previa', previous['revisio'])
            previous_state = 'pendent_contrast'
            if previous['unitat'] != data['unitat'] or previous['regim'] != regime or reviewed is False:
                issue('classe_previa:no_comparable', True)
                previous_state = 'no_comparable'
            elif reviewed is True and not missing and not conflicts and candidates:
                cl = max((x['classe'] for x in candidates), key=CLASSES[regime].index)
                previous_state = 'concordant' if cl == previous['classe'] else 'discrepant'
                if previous_state == 'discrepant':
                    issue('classe_previa:discrepancia', True)
        fire('G11', 'Tancament condicionat a cribratge complet i fets revisats.')

    classify()
    if conflicts:
        fire('G03', 'Conflictes o interpretacions materials pendents: ' + ', '.join(sorted(conflicts)))
    if missing:
        fire('G04', 'Informació/evidències pendents: ' + ', '.join(sorted(missing)))
    state = 'revisio_experta' if conflicts else 'pendent_informacio' if missing else 'no_aplicable' if not_applicable else 'resolt'
    if state == 'resolt' and not candidates:
        state = 'pendent_informacio'
        missing.add('classe_sense_base')
    cl = max((x['classe'] for x in candidates), key=CLASSES[regime].index) if state == 'resolt' else None
    questions_by_field = {q['camp']: q['id'] for q in questions}
    def question_ids(name):
        field = name.split(':')[0]
        if name.startswith('cribratge.'):
            field = 'cribratge_mdr' if '.MDR.' in name else 'cribratge_ivdr'
        if field in ['M05', 'mateixa_unitat', 'regim']:
            field = 'unitat'
        return [questions_by_field.get(field, questions_by_field['revisio'])]
    result = {
        'modul': 'M06', 'versio_motor': VERSION, 'mode': 'prototip_no_aprovat',
        'habilitat_per_dictamens': False, 'expedient': data['expedient'],
        'data_avaluacio': data['data_avaluacio'], 'unitat': data['unitat'], 'regim': regime,
        'estat': state, 'classe_proposada': cl, 'classes_candidates': candidates,
        'resultat_m05': upstream, 'resultat_m05_sha256': digest(upstream),
        'classe_previa': data.get('classe_previa'), 'comparacio_previa': previous_state,
        'traca': trace, 'cribratge': screen_trace, 'fets_utilitzats': used,
        'evidencies': data['evidencies'], 'fonts': sources,
        'preguntes_pendents': [{'fet': name, 'tipus': 'conflicte' if name in conflicts else 'pendent',
                               'preguntes': question_ids(name)} for name in sorted(missing | conflicts)],
        'regles_no_activades': sorted(set(rules) - {x['regla'] for x in trace}),
        'reproduccio': {'entrada_sha256': digest(data), 'paquet_sha256': digest(lock),
                       'motor_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                       'politica': 'P-M06-001/P-M06-002'},
        'seguent_modul': ['M07', 'M14'] if state == 'resolt' else [],
        'limits': ['Prototip no aprovat; no determina conformitat, obligacions, risc IA ni dictamen CEDIAL.',
                   'Fets i identitats declarats, no autenticats. Verificació jurídica final pendent.',
                   'Regles fora de cobertura detallada i combinacions complexes: revisió experta.'],
    }
    return result


def report(result):
    def safe(x):
        return str(x).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('\n', ' ').replace('|', '\\|')
    lines = ['# Resultat de prova — M06', '', '**PROTOTIP NO APROVAT · No és un dictamen CEDIAL.**', '',
             '- Expedient: ' + safe(result['expedient']), '- Solució: ' + safe(result['unitat']['solucio']),
             '- Estat: **' + result['estat'] + '**', '- Règim: ' + result['regim'],
             '- Classe proposada: **' + (result['classe_proposada'] or 'Pendent / no aplicable') + '**',
             '- Classe prèvia: ' + result['comparacio_previa'], '', '## Decisions', '']
    for row in result['traca']:
        lines.append(f"- **{row['regla']}**: {safe(row['motiu'])} ({row['font']}, {safe(row['localitzador'])}; {row['naturalesa']}).")
    lines += ['', '## Informació i revisió pendents', '']
    lines += [f"- {safe(x['fet'])}: {x['tipus']} · {', '.join(x['preguntes'])}" for x in result['preguntes_pendents']] or ['Cap mancança material detectada en aquest recorregut.']
    lines += ['', '## Reproducció', '']
    lines += [f'- {k}: `{v}`' for k, v in result['reproduccio'].items()]
    lines += ['- Resultat M05: `' + result['resultat_m05_sha256'] + '`', '', '## Límits', '']
    lines += ['- ' + x for x in result['limits']]
    return '\n'.join(lines) + '\n'
