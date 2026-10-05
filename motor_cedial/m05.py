"""Executable interpretation of M05 v0.1.0; experimental policy P-M05-001."""
from datetime import date
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
SPEC = 'disseny/M05-qualificacio-mdr-ivdr/taules-decisio.json'
SOURCES = 'referencies/04_notes/verificacio-m05-2026-09-17/fonts-verificades.json'
VERSION = '0.1.0'
# No implicit negative/default values. Every material fact is an observation.
FACTS = {
    'unitat_delimitada': (bool, ['Q01', 'Q03', 'Q07']),
    'finalitat_coherent': (bool, ['Q03', 'Q06', 'Q24']),
    'es_software': (bool, ['Q04']),
    'cas_especial': (bool, ['Q11', 'Q14', 'Q23']),
    'ruo_conflictiu': (bool, ['Q03', 'Q06', 'Q19', 'Q23']),
    'finalitat_medica_propia': (bool, ['Q03', 'Q11']),
    'accessori': (bool, ['Q12', 'Q13']),
    'control_dispositiu': (bool, ['Q12']),
    'regim_dispositiu': (['MDR', 'IVDR'], ['Q12', 'Q13']),
    'relacio_dispositiu': (['component', 'accessori'], ['Q12', 'Q13', 'Q14']),
    'regim_combinacio_clar': (bool, ['Q12', 'Q14']),
    'accio_mes_enlla': (bool, ['Q04', 'Q08', 'Q09']),
    'benefici_individual': (bool, ['Q05', 'Q10']),
    'finalitat_ivd': (bool, ['Q15', 'Q16']),
    'finalitat_mdr': (bool, ['Q03', 'Q11']),
    'fonts_en_us': (['nomes_ivd', 'mixtes', 'no_ivd', 'altres'], ['Q15', 'Q17']),
    'predomini_qualitatiu': (['ivd', 'no_ivd', 'indeterminat'], ['Q18']),
    'previ_comparable': (bool, ['Q21', 'Q22', 'Q24']),
}

class InputError(ValueError):
    pass

class PackageError(ValueError):
    pass

def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)

def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()

def require(condition, message):
    if not condition:
        raise InputError(message)

def nonempty(value):
    return isinstance(value, str) and bool(value.strip())

def valid_date(value):
    try:
        return isinstance(value, str) and date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False

def validate(data):
    require(isinstance(data, dict), 'L’entrada ha de ser un objecte JSON.')
    require(set(data) <= {'schema_version', 'data_avaluacio', 'unitat', 'evidencies', 'fets', 'context', 'qualificacio_previa'}, 'Camp arrel desconegut.')
    require(data.get('schema_version') == '1.0', 'schema_version ha de ser 1.0.')
    require(valid_date(data.get('data_avaluacio')), 'Data d’avaluació ISO requerida.')
    unit = data.get('unitat')
    require(isinstance(unit, dict), 'Falta unitat.')
    keys = {'id', 'solucio', 'versio', 'funcio', 'finalitat', 'context_us'}
    require(set(unit) == keys and all(nonempty(unit[k]) for k in keys), 'Unitat: id, solucio, versio, funcio, finalitat i context_us obligatoris.')
    evidences = data.get('evidencies', [])
    require(isinstance(evidences, list), 'evidencies ha de ser una llista.')
    ids = set()
    for e in evidences:
        require(isinstance(e, dict) and set(e) == {'id', 'referencia', 'localitzador'}, 'Evidència: id, referencia i localitzador obligatoris.')
        require(all(nonempty(v) for v in e.values()) and e['id'] not in ids, 'Evidència buida o ID duplicat.')
        ids.add(e['id'])
    facts = data.get('fets')
    require(isinstance(facts, dict) and set(facts) <= set(FACTS), 'Fets absents o amb noms desconeguts.')
    for name, obs in facts.items():
        require(isinstance(obs, dict), f'{name}: observació requerida.')
        require(set(obs) <= {'valor', 'estat', 'evidencies', 'revisor', 'data_revisio', 'justificacio'}, f'{name}: camp desconegut.')
        status = obs.get('estat')
        require(status in ['verificat', 'declarat', 'desconegut', 'contradictori'], f'{name}: estat invàlid.')
        value = obs.get('valor')
        allowed = FACTS[name][0]
        require(value is None or (type(value) is bool if allowed is bool else value in allowed and isinstance(value, str)), f'{name}: valor invàlid.')
        require(status != 'desconegut' or value is None, f'{name}: desconegut requereix valor nul.')
        links = obs.get('evidencies', [])
        require(isinstance(links, list) and all(isinstance(x, str) and x in ids for x in links), f'{name}: evidència inexistent.')
        if status == 'verificat':
            require(value is not None and bool(links), f'{name}: un fet verificat necessita valor i evidència.')
            require(nonempty(obs.get('revisor')) and nonempty(obs.get('justificacio')), f'{name}: revisor i justificació obligatoris.')
            require(valid_date(obs.get('data_revisio')) and obs['data_revisio'] <= data['data_avaluacio'], f'{name}: data de revisió invàlida o posterior a l’avaluació.')
    context = data.get('context', {})
    require(isinstance(context, dict) and set(context) <= {'fase', 'us_intern', 'modular', 'interfaces', 'ce_declarat', 'rendiment_acreditat', 'notes'}, 'Context invàlid.')
    if 'fase' in context:
        require(context['fase'] in ['consulta', 'desenvolupament', 'recerca', 'pilot', 'assistencial'], 'Fase invàlida.')
    for key in ['us_intern', 'modular', 'ce_declarat', 'rendiment_acreditat']:
        if key in context:
            require(type(context[key]) is bool, f'context.{key}: booleà requerit.')
    if 'interfaces' in context:
        require(isinstance(context['interfaces'], list) and all(nonempty(x) for x in context['interfaces']), 'Interfícies invàlides.')
    if 'notes' in context:
        require(isinstance(context['notes'], str), 'Notes invàlides.')
    previous = data.get('qualificacio_previa')
    if previous is not None:
        require(isinstance(previous, dict) and set(previous) == {'qualificacio', 'regim', 'evidencia'}, 'Qualificació prèvia invàlida.')
        require(previous['qualificacio'] in ['mdsw_propi', 'accessori', 'software_control', 'no_mdsw_via_ordinaria'], 'Qualificació prèvia no admesa.')
        require(previous['regim'] in ['MDR', 'IVDR', 'no_aplicable_via_avaluada'], 'Règim previ invàlid.')
        require(isinstance(previous['evidencia'], str) and previous['evidencia'] in ids, 'Evidència prèvia absent.')

def load_package(root=ROOT):
    lock_path = root / 'motor_cedial/paquet-m05.lock.json'
    lock = json.loads(lock_path.read_text())
    for item in lock['fitxers']:
        path = (root / item['ruta']).resolve()
        if root.resolve() not in path.parents or not path.is_file():
            raise PackageError('Font/fitxer absent o fora del paquet: ' + item['ruta'])
        if hashlib.sha256(path.read_bytes()).hexdigest() != item['sha256']:
            raise PackageError('El paquet ha canviat; cal revisió i nou versionat: ' + item['ruta'])
    rules = json.loads((root / SPEC).read_text())['regles']
    return lock, {r['id']: r for r in rules}, json.loads((root / SOURCES).read_text())

def evaluate(data):
    """No network, implicit clock, generated text, side effects or global mutable state."""
    validate(data)
    lock, rules, sources = load_package()
    used, missing, conflicts, trace, messages = {}, set(), set(), [], []
    qualification, regime, status = 'pendent', 'pendent', 'resolt'
    previous_status = 'no_aportada'
    relations = {}

    def fire(number, detail):
        trace.append({'regla': f'M05-R{number:02}', 'motiu': detail})

    def read(name):
        obs = data['fets'].get(name, {'valor': None, 'estat': 'desconegut'})
        used[name] = obs
        if obs['estat'] == 'contradictori':
            conflicts.add(name)
            return None
        if obs['estat'] != 'verificat':
            missing.add(name)
            return None
        return obs['valor']

    def need(*names):
        return [read(n) for n in names]

    def reasoning():
        nonlocal qualification, regime, status, previous_status
        defined, coherent = need('unitat_delimitada', 'finalitat_coherent')
        if defined is False:
            missing.add('unitat_delimitada')
        if coherent is False:
            conflicts.add('finalitat_coherent')
        if defined is not True or coherent is not True:
            fire(1, 'Identitat/finalitat no delimitada o coherent; revisar abans de qualificar.')
            # R05 remains visible where research-use conflict is already evidenced.
            if data['fets'].get('ruo_conflictiu', {}).get('estat') == 'verificat' and data['fets']['ruo_conflictiu'].get('valor') is True:
                read('ruo_conflictiu')
                fire(5, 'Declaració RUO en conflicte amb la finalitat documentada.')
            return
        if data.get('qualificacio_previa') is not None:
            comparable = read('previ_comparable')
            previous_status = 'comparable_pendent_contrast' if comparable is True else 'no_reutilitzada'
            fire(2, 'P-M05-001: recalcular i contrastar; cap bypass de salvaguardes.')
            # Unknown previous comparability does not prevent a fresh full evaluation.
            missing.discard('previ_comparable')
            conflicts.discard('previ_comparable')
        software = read('es_software')
        if software is None:
            return
        if not software:
            status = 'fora_cobertura'
            fire(3, 'Producte no software: derivar; no implica absència de producte sanitari.')
            return
        special, ruo = need('cas_especial', 'ruo_conflictiu')
        if special is True:
            status = 'revisio_experta'
            fire(4, 'Annex XVI, exclusió o combinació especial: fora de resolució automàtica.')
        if ruo is True:
            status = 'revisio_experta'
            fire(5, 'Possible contradicció RUO; no aplicar exclusió per l’etiqueta.')
        if special is not False or ruo is not False:
            return
        own = read('finalitat_medica_propia')
        if own is None:
            return
        if not own:
            for name in ['finalitat_mdr', 'finalitat_ivd']:
                obs = data['fets'].get(name, {})
                if obs.get('estat') == 'verificat' and obs.get('valor') is True:
                    read(name)
                    conflicts.add('finalitat_medica_propia')
                    fire(1, 'Absència de finalitat pròpia incompatible amb finalitat MDR/IVD verificada.')
                    return
        control = read('control_dispositiu')
        if control is not None:
            relations['control_dispositiu'] = control
        if not own:
            accessory = read('accessori')
            # Positive accessory/control are preserved even if the other dimension is unknown.
            if accessory is True or control is True:
                qualification = 'accessori' if accessory is True else 'software_control'
                fire(6 if accessory is True else 7, 'Via específica confirmada sense finalitat mèdica pròpia.')
                dr = read('regim_dispositiu')
                if dr is not None:
                    regime = dr
                relation = read('relacio_dispositiu')
                if relation is not None:
                    relations['relacio_dispositiu'] = relation
                if accessory is True and relation == 'component':
                    conflicts.add('relacio_dispositiu')
                if control is True and accessory is False and relation == 'accessori':
                    conflicts.add('accessori')
                return
            if accessory is None or control is None:
                return
        # For own medical purpose, uncertainty over control does not erase MDSW evidence.
        if own and control is True:
            fire(8, 'Finalitat pròpia i control: mantenir via MDSW i relació amb dispositiu.')
        action = read('accio_mes_enlla')
        if action is None:
            return
        if not action:
            if own:
                status = 'revisio_experta'
                fire(1, 'Finalitat mèdica pròpia i gestió elemental aparent: revisar coherència funcional.')
                return
            qualification, regime = 'no_mdsw_via_ordinaria', 'no_aplicable_via_avaluada'
            fire(9, 'Només gestió elemental; vies especials descartades.')
            return
        fire(10, 'Acció més enllà de gestió elemental acreditada.')
        individual = read('benefici_individual')
        if individual is None:
            return
        if not individual:
            if control is not False:
                status = 'revisio_experta' if control is True else status
                fire(1, 'No es pot tancar via negativa sense resoldre la relació de control.')
                return
            # When own purpose exists, accessory cannot qualify by definition; otherwise checked above.
            qualification, regime = 'no_mdsw_via_ordinaria', 'no_aplicable_via_avaluada'
            fire(11, 'Benefici exclusivament agregat/general en aquesta funció.')
            return
        if not own:
            qualification, regime = 'no_mdsw_via_ordinaria', 'no_aplicable_via_avaluada'
            fire(12, 'Benefici individual sense finalitat mèdica pròpia ni via especial.')
            return
        qualification = 'mdsw_propi'
        fire(13, 'Qualificació MDSW per finalitat, funció i benefici individual verificats.')
        if control is True:
            clear = read('regim_combinacio_clar')
            if clear is not True:
                status = 'revisio_experta' if clear is False else status
                fire(8, 'Conservar MDSW; règim de la combinació no resolt.')
                return
        ivd = read('finalitat_ivd')
        if ivd is None:
            return
        if not ivd:
            mdr = read('finalitat_mdr')
            if mdr is True:
                regime = 'MDR'
                fire(14, 'Finalitat MDR validada i branca IVD descartada.')
            elif mdr is False:
                conflicts.add('finalitat_medica_propia')
                fire(1, 'Finalitat mèdica pròpia declarada verificada però sense encaix MDR/IVDR.')
            return
        origin = read('fonts_en_us')
        if origin == 'nomes_ivd':
            regime = 'IVDR'
            fire(15, 'Finalitat IVD i dades en ús exclusivament de dispositius IVD.')
        elif origin == 'mixtes':
            predominance = read('predomini_qualitatiu')
            if predominance == 'ivd':
                regime = 'IVDR'
                fire(16, 'Predomini qualitatiu IVD documentat pel revisor.')
            elif predominance == 'no_ivd':
                mdr = read('finalitat_mdr')
                if mdr is True:
                    regime = 'MDR'
                    fire(17, 'Predomini qualitatiu no IVD i finalitat MDR verificats.')
                elif mdr is False:
                    status = 'revisio_experta'
                    fire(18, 'Predomini no IVD sense finalitat MDR confirmada.')
            else:
                status = 'revisio_experta' if predominance == 'indeterminat' else status
                fire(18, 'Predomini mixt no justificat; cap règim per defecte.')
        else:
            status = 'revisio_experta' if origin is not None else status
            fire(18, 'Origen de dades pendent o fora del supòsit automatitzat.')

    reasoning()
    previous = data.get('qualificacio_previa')
    if previous and previous_status == 'comparable_pendent_contrast' and regime != 'pendent':
        if (previous['qualificacio'], previous['regim']) == (qualification, regime):
            previous_status = 'concordant_amb_recalcul'
        else:
            previous_status = 'discrepant_amb_recalcul'
            conflicts.add('qualificacio_previa')
            fire(2, 'Resultat calculat divergent de la qualificació prèvia comparable: revisar.')
    context = data.get('context', {})
    if qualification != 'pendent':
        if context.get('us_intern') or context.get('fase') in ['recerca', 'pilot']:
            fire(19, 'Traslladar context a M07; no es concedeix cap exempció.')
        if context.get('modular'):
            fire(20, 'Resultat limitat a aquesta funció; conservar interfícies.')
    if conflicts:
        status = 'revisio_experta'
    elif missing and status not in ['revisio_experta', 'fora_cobertura']:
        status = 'pendent_informacio'
    if status == 'resolt' and regime == 'pendent':
        status = 'pendent_informacio'
    ids = {item['regla'] for item in trace}
    for item in trace:
        item['fonts'] = rules[item['regla']]['fonts']
        item['naturalesa'] = rules[item['regla']]['tipus']
    for name in sorted(missing | conflicts):
        messages.append({'fet': name, 'tipus': 'conflicte' if name in conflicts else 'pendent',
                         'preguntes': FACTS[name][1] if name in FACTS else ['Q21', 'Q22', 'Q24']})
    return {
        'modul': 'M05', 'versio_motor': VERSION, 'mode': 'prototip_no_aprovat',
        'habilitat_per_dictamens': False, 'schema_version': '1.0',
        'data_avaluacio': data['data_avaluacio'], 'unitat': data['unitat'],
        'estat': status, 'qualificacio': qualification, 'regim': regime,
        'qualificacio_previa': previous_status, 'relacions': relations,
        'context': context, 'mancances': messages, 'traca': trace,
        'fets_consultats': used, 'evidencies': data.get('evidencies', []),
        'regles_no_activades': sorted(set(rules) - ids),
        'derivacions': ['qualificacio_no_software'] if status == 'fora_cobertura' else
                       (['M06', 'M07', 'M08'] if qualification in ['mdsw_propi', 'accessori', 'software_control'] else ['M08']),
        'fonts': sources,
        'reproduccio': {'entrada_sha256': digest(data), 'paquet_sha256': digest(lock),
                       'motor_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                       'politica': lock['politica'], 'paquet': lock['versio']},
        'limits': ['No determina classe, conformitat, exempció, qualificació IA ni aprovació CEDIAL.',
                   'Validació jurídica i vigència final pendents; revisors/evidències declarats a l’entrada, no autenticats pel programa.'],
    }

def report(result):
    def safe(value):
        return str(value).replace('\n', ' ').replace('|', '\\|').replace('<', '&lt;').replace('>', '&gt;')
    lines = ['# Resultat de prova — M05', '', '**PROTOTIP NO APROVAT · No és un dictamen CEDIAL.**', '',
             f"- Solució: {safe(result['unitat']['solucio'])} · versió {safe(result['unitat']['versio'])}.",
             f"- Funció: {safe(result['unitat']['funcio'])}.", f"- Estat: **{result['estat']}**.",
             f"- Qualificació: **{result['qualificacio']}**.", f"- Règim: **{result['regim']}**.", '',
             '## Per què?', '']
    for item in result['traca']:
        lines += [f"- **{item['regla']}**: {safe(item['motiu'])} Font: {safe('; '.join(item['fonts']))}."]
    lines += ['', '## Informació o revisió pendent', '']
    for item in result['mancances']:
        lines.append(f"- {item['fet']}: {item['tipus']}. Preguntes: {', '.join(item['preguntes'])}.")
    if not result['mancances']:
        lines.append('Cap mancança de dades requerida en el recorregut executat. Això no acredita conformitat ni aprovació jurídica.')
    if result['estat'] == 'revisio_experta':
        lines.append('Revisió experta requerida: consultar els motius de la traça, inclosos casos especials o indeterminats.')
    lines += ['', '## Reproducció', '', f"- Data fixada: {result['data_avaluacio']}.",
              f"- Entrada: `{result['reproduccio']['entrada_sha256']}`.",
              f"- Paquet: `{result['reproduccio']['paquet_sha256']}`.",
              f"- Motor: `{result['reproduccio']['motor_sha256']}`.", '', '## Límits', '']
    lines += ['- ' + text for text in result['limits']]
    lines += ['', '## Fonts fixades del paquet', '']
    for source_id, source in sorted(result['fonts'].items()):
        local_path = ROOT / 'referencies' / source['fitxer']
        lines.append(f"- {source_id}: [{source['titol']}](<{local_path}>) · {source['versio']}. Apartats: {source['apartats']}.")
    return '\n'.join(lines) + '\n'
