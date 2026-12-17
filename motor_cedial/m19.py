"""M19: revisió de software comercial amb IA a partir de fets revisats."""

import hashlib
import json
from pathlib import Path
from urllib.parse import urlparse

from .m05 import InputError, PackageError, digest, nonempty, require, valid_date


ROOT = Path(__file__).resolve().parents[1]
VERSION = '1.0.13'
PACKAGE = 'motor_cedial/paquet-m19.lock.json'
DESIGN = 'disseny/M19-revisio-comercial-ia/taules-decisio.json'
REQUIRED_FILES = {
    DESIGN,
    'motor_cedial/contracte-m19.md',
    'disseny/decisions/P-M19-001-revisio-comercial-ia.md',
}

COMMERCIAL_TYPES = {
    'software_comercialitzat_codi_obert',
    'software_ja_comercialitzat',
    'solucio_comercialitzada',
}
OPEN_SOURCE_REQUEST = 'avaluacio_solucio_codi_obert_open_source'
INITIAL_REQUEST = 'consulta_inicial'
COMMERCIAL_REQUESTS = {
    INITIAL_REQUEST,
    'avaluacio_solucio_comercial_previa_compra_contractacio',
    'avaluacio_solucio_comercial_previa_prova_pilot',
    'avaluacio_solucio_comercial_previa_desplegament',
    'avaluacio_solucio_comercial_per_recerca',
}
INVENTORY_REQUESTS = {
    'avaluacio_solucio_comercial_previa_prova_pilot',
    'avaluacio_solucio_comercial_previa_desplegament',
    'avaluacio_solucio_comercial_per_recerca',
}
DECISIONS = {'si', 'no', 'no_es_pot_determinar', '', None}
DICTAMEN_STATES = {'dictamen_favorable', 'dictamen_favorable_condicionado'}
SIGNATURE_MARKER = '<!-- M19_SIGNATURE_BLOCK -->'
APPLICABILITY_MARKER = '<!-- M19_APPLICABILITY_NOTE -->'
CLASSIFICATION_LABELS = {
    'alt_risc_annex_i': 'Alt risc (Annex I)',
    'alt_risc_annex_iii': 'Alt risc (Annex III)',
    'baix_risc_annex_iii_exclos_proveidor':
        'Baix risc (Annex III, exclòs pel proveïdor)',
    'baix_risc_mdr_ivdr_classe_i_a':
        'Baix risc (MDR/IVDR classe I/classe A)',
    'baix_risc': 'Baix risc',
}
AI_ACTOR_SCHEMA_VERSION = '2.2'
AI_ACTOR_ROLES = {
    'proveidor', 'desplegador', 'representant_autoritzat', 'importador',
    'distribuidor', 'fabricant',
}
REQUIRED_HIGH_RISK_AI_ACTOR_ROLES = {'proveidor', 'desplegador'}
HOSPITAL_AI_ACTOR_NAME = 'Consorci Hospital Clínic de Barcelona'
HOSPITAL_AI_ACTOR_IDENTIFIER = 'Q0802070C'


def _sha256(value):
    return hashlib.sha256(value).hexdigest()


def _read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def load_package(root=ROOT):
    """Load the versioned M19 package without a runtime web dependency."""
    try:
        lock = _read_json(root / PACKAGE)
        require(lock['modul'] == 'M19' and lock['versio'] == VERSION,
                'Paquet M19 incompatible.')
        paths = [row['ruta'] for row in lock['fitxers']]
        require(len(paths) == len(REQUIRED_FILES) and set(paths) == REQUIRED_FILES,
                'Inventari M19 incomplet o duplicat.')
        for row in lock['fitxers']:
            path = (root / row['ruta']).resolve()
            require(root.resolve() in path.parents and path.is_file(),
                    'Fitxer M19 absent o fora del paquet.')
            content = path.read_bytes()
            current_hash = _sha256(content)
            if current_hash != row['sha256'] and path.suffix in {'.json', '.md'}:
                current_hash = _sha256(content.replace(b'\r\n', b'\n'))
            require(current_hash == row['sha256'],
                    'Paquet M19 modificat: ' + row['ruta'])
        table = _read_json(root / DESIGN)
        require(table['modul'] == 'M19' and table['versio'] == VERSION,
                'Taula M19 incompatible.')
        ids = {row['id'] for row in table['regles']}
        require(ids == {'M19-R' + str(i).zfill(2) for i in range(1, 12)},
                'Regles M19 incompletes.')
        return lock, table
    except (OSError, KeyError, TypeError, InputError, json.JSONDecodeError) as exc:
        raise PackageError('No es pot llegir M19: ' + str(exc)) from exc


def validate(data):
    require(isinstance(data, dict) and data.get('format') ==
            'cedial-formulari-preparacio-1.0', 'M19: format de revisor invàlid.')
    require('entrada_m08' not in data,
            'M19: entrada_m08 no pertany a la via comercial amb IA.')
    identity = data.get('identitat') or data.get('unitat')
    require(isinstance(identity, dict) and nonempty(identity.get('expedient')) and
            valid_date(identity.get('data_avaluacio')),
            'M19: expedient o data d’avaluació absents.')
    review = data.get('revisio_comercial')
    require(review is None or (isinstance(review, dict) and
            isinstance(review.get('entrades', {}), dict)),
            'M19: revisió comercial invàlida.')
    require(isinstance(data.get('documents', {}), dict),
            'M19: documents invàlids.')
    evidence = data.get('evidencies', [])
    require(isinstance(evidence, list), 'M19: evidències invàlides.')
    evidence_ids = set()
    for item in evidence:
        require(isinstance(item, dict) and nonempty(item.get('id')) and
                item['id'] not in evidence_ids,
                'M19: evidència absent o duplicada.')
        evidence_ids.add(item['id'])


def _reviewed(entry):
    return (isinstance(entry, dict) and entry.get('estat') == 'complet' and
            nonempty(entry.get('revisor')) and valid_date(entry.get('data_revisio')))


def _document(data, field):
    direct = data.get('documents', {}).get(field)
    annex = data.get('annex_iii', {})
    annex_document = annex.get('documents', {}).get(field) if isinstance(annex, dict) else None
    return direct if isinstance(direct, dict) else annex_document


def _display_legislation(value):
    return 'MDR — Reglament (UE) 2017/745' if value == 'mdr' else (
        'IVDR — Reglament (UE) 2017/746' if value == 'ivdr' else 'No informat')


def _display_risk(value):
    return 'Classe ' + str(value) if nonempty(value) else 'No informada'


def _annex_i_declared(identity):
    """Read the current Annex I declaration from the reviewed input."""
    value = identity.get('annex_i_ai_act')
    return value if value is True or value is False else None


def _declared_route(identity):
    annex_i = _annex_i_declared(identity)
    if annex_i is True:
        return 'annex_i'
    if identity.get('annex_iii_ai_act') is True:
        return 'annex_iii'
    if annex_i is False and identity.get('annex_iii_ai_act') is False:
        return 'baix_risc'
    return None


def _third_party_conformity_required(entries):
    """Read the reviewed Annex I fact on third-party conformity assessment."""
    entry = (entries or {}).get(
        'validacio_avaluacio_conformitat_tercer_annex_i'
    )
    if not _reviewed(entry):
        return None
    value = entry.get('avaluacio_conformitat_tercer_exigida')
    require(value in DECISIONS,
            'M19: resposta invàlida sobre avaluació de conformitat per tercer.')
    if value == 'si':
        return True
    if value == 'no':
        return False
    return None


def _provider_commercializes_high_risk(entry):
    """Read the provider declaration as asked in the reviewer UI."""
    if not isinstance(entry, dict):
        return None
    return entry.get('proveidor_comercialitza_alt_risc')


def _risk_from_annex_i(legislation, risk_class, third_party_required=None):
    if legislation == 'mdr':
        if risk_class == 'I':
            if third_party_required is True:
                return 'alt_risc'
            if third_party_required is False:
                return 'baix_risc'
            return None
        return 'alt_risc'
    if legislation == 'ivdr':
        if risk_class == 'A':
            if third_party_required is True:
                return 'alt_risc'
            if third_party_required is False:
                return 'baix_risc'
            return None
        return 'alt_risc'
    return None


def _classification_code(entry):
    """Read the explicit final classification from the reviewed input."""
    if not isinstance(entry, dict):
        return None
    return entry.get('classificacio')


def _expected_classifications(route, registry, third_party_required, exclusion):
    """Return the final classifications compatible with the reviewed facts."""
    if route == 'annex_i':
        risk = _risk_from_annex_i(
            registry.get('legislacio_aplicable'), registry.get('classe_risc'),
            third_party_required,
        ) if _reviewed(registry) else None
        if risk == 'baix_risc':
            return {'baix_risc_mdr_ivdr_classe_i_a'}
        return {'alt_risc_annex_i'}
    if route == 'annex_iii':
        return {'alt_risc_annex_iii'}
    if route == 'baix_risc':
        if (isinstance(exclusion, dict) and
                exclusion.get('encaixa_formalment_annex_iii') == 'si' and
                _provider_commercializes_high_risk(exclusion) == 'no'):
            return {'baix_risc_annex_iii_exclos_proveidor'}
        return {'baix_risc'}
    return set()


def _classification_matches(route, classification, registry, third_party_required,
                            exclusion):
    """Check the explicit classification against its declared branch."""
    if not isinstance(classification, dict):
        return False
    code = _classification_code(classification)
    return (nonempty(code) and code in _expected_classifications(
        route, registry, third_party_required, exclusion
    ))


def _final_classification(data, route, risk):
    """Return the canonical final classification for results and dictamens."""
    entries = ((data.get('revisio_comercial') or {}).get('entrades') or {})
    classification = entries.get('classificacio_via_reguladora_ia')
    code = _classification_code(classification)
    if code in CLASSIFICATION_LABELS and nonempty(
            classification.get('classificacio') if isinstance(classification, dict) else None):
        return code
    if route == 'annex_i':
        return ('baix_risc_mdr_ivdr_classe_i_a' if risk == 'baix_risc'
                else 'alt_risc_annex_i')
    if route == 'annex_iii':
        return 'alt_risc_annex_iii'
    exclusion = entries.get('validacio_exclusio_annex_iii')
    if (route == 'baix_risc' and isinstance(exclusion, dict) and
            exclusion.get('encaixa_formalment_annex_iii') == 'si' and
            _provider_commercializes_high_risk(exclusion) == 'no'):
        return 'baix_risc_annex_iii_exclos_proveidor'
    return 'baix_risc' if route == 'baix_risc' else None


def _header(identity, annex, route, registry):
    base = {
        'expedient': identity.get('expedient', ''),
        'software': identity.get('solucio', ''),
        'versio': identity.get('versio', ''),
        'fabricant': identity.get('nom_fabricant', ''),
    }
    if route == 'annex_i':
        base.update({
            'udi_di': identity.get('udi_di_producte', ''),
            'basic_udi_di': registry.get('basic_udi_di', '') if isinstance(registry, dict) else '',
            'legislacio_aplicable': _display_legislation(
                registry.get('legislacio_aplicable') if isinstance(registry, dict) else ''),
            'classe_risc': _display_risk(
                registry.get('classe_risc') if isinstance(registry, dict) else ''),
        })
    if route == 'annex_iii':
        base['identificador_producte'] = annex.get('identificador_producte', '')
    return base


def _valid_url(value):
    """Accept an absolute web URL without making a network request."""
    if not isinstance(value, str) or not value.strip():
        return False
    parsed = urlparse(value.strip())
    return parsed.scheme in {'http', 'https'} and bool(parsed.netloc)


def _review_high_risk_ai_actors(review, pending, manual):
    """Validate high-risk AI actors and the mandatory provider/deployer pair."""
    payload = review.get('actors_ia') if isinstance(review, dict) else None
    if payload is None:
        pending.add('actors_llei_ia')
        return []
    if not isinstance(payload, dict) or payload.get('versio') != AI_ACTOR_SCHEMA_VERSION:
        manual.add('actors_llei_ia')
        return []

    raw_actors = payload.get('actors')
    if not isinstance(raw_actors, list):
        manual.add('actors_llei_ia')
        return []
    if len(raw_actors) < 2:
        pending.add('actors_llei_ia')
        return []
    actors = []
    for raw_actor in raw_actors:
        if not isinstance(raw_actor, dict):
            manual.add('actors_llei_ia')
            return []
        actor = {}
        for field in ('nom', 'identificador_agent_economic', 'enllac', 'rol_declarat'):
            value = raw_actor.get(field)
            if not isinstance(value, str) or not value.strip():
                pending.add('actors_llei_ia')
                return []
            actor[field] = value.strip()
        if not _valid_url(actor['enllac']):
            pending.add('actors_llei_ia')
            return []
        if actor['rol_declarat'] not in AI_ACTOR_ROLES:
            manual.add('actors_llei_ia')
            return []
        actors.append(actor)

    roles = [actor['rol_declarat'] for actor in actors]
    if not REQUIRED_HIGH_RISK_AI_ACTOR_ROLES.issubset(set(roles)):
        pending.add('actors_llei_ia')
        return []
    if any(roles.count(role) != 1 for role in REQUIRED_HIGH_RISK_AI_ACTOR_ROLES):
        manual.add('actors_llei_ia')
        return []

    provider = next(actor for actor in actors if actor['rol_declarat'] == 'proveidor')
    deployer = next(actor for actor in actors if actor['rol_declarat'] == 'desplegador')
    if (deployer['nom'] != HOSPITAL_AI_ACTOR_NAME or
            deployer['identificador_agent_economic'] != HOSPITAL_AI_ACTOR_IDENTIFIER):
        manual.add('actors_llei_ia')
        return []

    for actor in actors:
        actor['es_organisme_public'] = actor is deployer
    return actors


def evaluate(data):
    """Evaluate the M19 facts and prepare a draft result; never browse at runtime."""
    lock, table = load_package()
    validate(data)
    identity = data.get('identitat') or data['unitat']
    review = data.get('revisio_comercial') or {'entrades': {}}
    entries = review.get('entrades', {})
    annex = data.get('annex_iii') if isinstance(data.get('annex_iii'), dict) else {}
    evidence_ids = {item['id'] for item in data.get('evidencies', [])}
    registry = entries.get('informacio_eudamed_producte')
    rules = {row['id']: row for row in table['regles']}
    pending, manual, trace = set(), set(), []
    conditions = []
    ai_actors = []

    request = identity.get('tipus_peticio_comercial')
    route = _declared_route(identity)
    risk = None

    def fire(number, reason):
        rule = rules['M19-R' + str(number).zfill(2)]
        trace.append({
            'regla': rule['id'], 'motiu': reason, 'font': rule['font'],
            'localitzador': rule['localitzador'], 'naturalesa': rule['naturalesa'],
        })

    def manual_fact(key, reason):
        manual.add(key)
        return None

    def fact_decision(key, field):
        entry = entries.get(key)
        if not _reviewed(entry):
            return manual_fact(key, 'fet absent, pendent o sense revisió vàlida')
        value = entry.get(field)
        require(value in DECISIONS,
                'M19: resposta invàlida a ' + key + '.')
        if value == 'si':
            return True
        if value == 'no':
            pending.add(key)
            return False
        return manual_fact(key, 'resposta indeterminada o pendent')

    def reviewed_document(field, validation_key, required):
        document = _document(data, field)
        entry = entries.get(validation_key)
        has_document = isinstance(document, dict) and nonempty(document.get('nom'))
        if not has_document:
            if entry is not None:
                manual.add(validation_key + '_sense_document')
            elif required:
                pending.add('document_' + field)
            return False
        if not _reviewed(entry):
            manual.add(validation_key)
            return False
        evidence_id = entry.get('evidencia_id')
        links = entry.get('evidencies')
        if (not nonempty(evidence_id) or evidence_id not in evidence_ids or
                not isinstance(links, list) or evidence_id not in links):
            manual.add(validation_key + '_traca_evidencia')
            return False
        value = entry.get('document_correspon_producte')
        require(value in DECISIONS,
                'M19: resposta documental invàlida a ' + validation_key + '.')
        if value == 'si':
            return True
        if value == 'no':
            pending.add(validation_key)
            return False
        manual.add(validation_key)
        return False

    def reviewed_hospital_use():
        entry = entries.get('validacio_adequacio_us_hospitalari')
        if not _reviewed(entry):
            manual.add('validacio_adequacio_us_hospitalari')
            return False
        evidence_id = entry.get('evidencia_id')
        links = entry.get('evidencies')
        if (not nonempty(evidence_id) or evidence_id not in evidence_ids or
                not isinstance(links, list) or evidence_id not in links):
            manual.add('validacio_adequacio_us_hospitalari_traca_evidencia')
            return False
        value = entry.get('context_i_finalitat_alineats')
        require(value in DECISIONS,
                'M19: resposta d’adequació d’ús invàlida.')
        if value == 'si':
            return True
        if value == 'no':
            manual.add('validacio_adequacio_us_hospitalari')
            return False
        manual.add('validacio_adequacio_us_hospitalari')
        return False

    # Codi obert queda fora abans de qualsevol altra comprovació.
    if request == OPEN_SOURCE_REQUEST:
        fire(1, 'La petició correspon a una solució de codi obert, exclosa de M19.')
        return _finish(lock, identity, route, risk, 'fuera_de_ambito', pending, manual,
                       trace, conditions, table, data, registry, annex, request)

    if identity.get('tipus_software') not in COMMERCIAL_TYPES or request not in COMMERCIAL_REQUESTS:
        manual.add('tipus_peticio_comercial')
        fire(1, 'El tipus de software o de petició no confirma una via comercial M19 coneguda.')
        return _finish(lock, identity, route, risk, 'revision_manual', pending, manual,
                       trace, conditions, table, data, registry, annex, request)
    fire(1, 'Via comercial amb IA dins l’abast de M19.')

    for field in ('expedient', 'solucio', 'versio', 'nom_fabricant'):
        if not nonempty(identity.get(field)):
            pending.add('capcalera_' + field)
    if pending:
        fire(2, 'Falten dades obligatòries de capçalera.')
    else:
        fire(2, 'Capçalera completa.')

    classification = entries.get('classificacio_via_reguladora_ia')
    exclusion = entries.get('validacio_exclusio_annex_iii')
    third_party_required = _third_party_conformity_required(entries)
    classification_code = _classification_code(classification)
    classification_is_explicit = (isinstance(classification, dict) and
                                  nonempty(classification.get('classificacio')))
    if route is None or not _reviewed(classification):
        manual.add('classificacio_via_reguladora_ia')
    elif (classification.get('via_declarada') != route or
          classification_code == 'no_es_pot_determinar' or
          (classification_is_explicit and classification.get('via') != route) or
          not _classification_matches(route, classification, registry,
                                      third_party_required, exclusion)):
        manual.add('classificacio_via_reguladora_ia')
    if 'classificacio_via_reguladora_ia' in manual:
        fire(3, 'La classificació reguladora no és coherent amb els fets revisats.')
    else:
        fire(3, 'La classificació reguladora queda confirmada pel revisor: ' +
             CLASSIFICATION_LABELS.get(_final_classification(data, route, risk),
                                       str(classification_code)) + '.')

    if route == 'annex_i':
        _evaluate_annex_i(data, identity, entries, registry, pending, manual,
                          reviewed_document, reviewed_hospital_use, fact_decision)
        if _reviewed(registry):
            risk = _risk_from_annex_i(registry.get('legislacio_aplicable'),
                                      registry.get('classe_risc'),
                                      third_party_required)
        fire(4, 'Contrast de documentació i dades EUDAMED de l’Annex I.')
        fire(5, 'Comprovació de certificat notificat i classificació de risc Annex I.')
    elif route == 'annex_iii':
        risk = 'alt_risc'
        _evaluate_annex_iii(data, identity, entries, pending, manual,
                            reviewed_document, reviewed_hospital_use, fact_decision)
        fire(6, 'Contrast de documentació, registre i exclusió del MDR i de l’IVDR a l’Annex III.')
    elif route == 'baix_risc':
        risk = 'baix_risc'
        _evaluate_low_risk(entries, pending, manual, fact_decision)
        fire(7, 'Contrast de les exclusions MDR/IVDR i Annex III per al baix risc.')

    if risk == 'alt_risc':
        ai_actors = _review_high_risk_ai_actors(review, pending, manual)
        if 'actors_llei_ia' in manual:
            fire(11, 'La composició obligatòria dels actors de la Llei d’IA requereix revisió manual.')
        elif 'actors_llei_ia' in pending:
            fire(11, 'Falten dades obligatòries dels actors de la Llei d’IA per al software d’alt risc.')
        else:
            fire(11, 'Es confirma un proveïdor i el Consorci Hospital Clínic de Barcelona com a desplegador organisme públic.')

    if route is None:
        manual.add('via_declarada')

    if manual:
        state = 'revision_manual'
    elif pending:
        # The mandatory high-risk AI-actor pair is a correctable omission even
        # for an initial consultation; its absence must remain explicit.
        state = ('pendiente_subsanacion' if 'actors_llei_ia' in pending else
                 'revision_manual' if request == INITIAL_REQUEST else
                 'pendiente_subsanacion')
    elif request == INITIAL_REQUEST:
        state = 'orientacion_favorable'
    else:
        conditions = _conditions(table, risk, route, request,
                                 include_transversal=True)
        state = ('dictamen_favorable_condicionado' if conditions else
                 'dictamen_favorable')
    if state == 'orientacion_favorable':
        conditions = _conditions(table, risk, route, request,
                                 include_transversal=False)

    fire(8, 'Es resol la precedència: revisió manual, subsanació o resultat favorable.')
    if state in DICTAMEN_STATES or state == 'orientacion_favorable':
        fire(9, 'S’incorporen les condicions prospectives aplicables.')
        fire(10, 'Es prepara l’artefacte de sortida corresponent.')
    return _finish(lock, identity, route, risk, state, pending, manual, trace,
                   conditions, table, data, registry, annex, request, ai_actors)


def _evaluate_annex_i(data, identity, entries, registry, pending, manual,
                      reviewed_document, reviewed_hospital_use, fact_decision):
    if _annex_i_declared(identity) is not True:
        manual.add('annex_i_ai_act')
    for field in ('udi_di_producte',):
        if not nonempty(identity.get(field)):
            pending.add('capcalera_' + field)
    if not _reviewed(registry):
        manual.add('informacio_eudamed_producte')
        return
    legislation = registry.get('legislacio_aplicable')
    risk_class = registry.get('classe_risc')
    allowed = {'mdr': {'I', 'IIa', 'IIb', 'III'}, 'ivdr': {'A', 'B', 'C', 'D'}}
    if legislation not in allowed or risk_class not in allowed.get(legislation, set()):
        manual.add('informacio_eudamed_producte')
    for field in ('basic_udi_di', 'codi_emdn'):
        if not nonempty(registry.get(field)):
            pending.add('eudamed_' + field)
    if nonempty(registry.get('codi_emdn')) and len(str(registry['codi_emdn']).split()) < 2:
        pending.add('eudamed_codi_emdn_descriptor')
    if nonempty(identity.get('udi_di_producte')) and nonempty(registry.get('udi_di')) and (
            identity['udi_di_producte'] != registry['udi_di']):
        manual.add('eudamed_udi_di_no_coincident')
    reviewed_document('declaracio_conformitat', 'validacio_declaracio_conformitat', True)
    reviewed_document('instruccions_us', 'validacio_instruccions_us', True)
    reviewed_hospital_use()
    if legislation not in allowed or risk_class not in allowed.get(legislation, set()):
        return
    certificate_required = (legislation == 'mdr' and risk_class in {'IIa', 'IIb', 'III'}) or (
        legislation == 'ivdr' and risk_class in {'B', 'C', 'D'}) or (
            ((legislation == 'mdr' and risk_class == 'I') or
             (legislation == 'ivdr' and risk_class == 'A')) and
            _third_party_conformity_required(entries) is True)
    certificate = _document(data, 'certificat_ce_organisme_notificat')
    if certificate_required:
        reviewed_document('certificat_ce_organisme_notificat',
                          'validacio_certificat_ce_organisme_notificat', True)
    elif isinstance(certificate, dict) and nonempty(certificate.get('nom')):
        reviewed_document('certificat_ce_organisme_notificat',
                          'validacio_certificat_ce_organisme_notificat', False)
    if (legislation == 'mdr' and risk_class == 'I') or (
            legislation == 'ivdr' and risk_class == 'A'):
        if _third_party_conformity_required(entries) is None:
            manual.add('validacio_avaluacio_conformitat_tercer_annex_i')
        fact_decision('validacio_classificacio_sense_organisme_notificat',
                      'classificacio_correcta')


def _evaluate_annex_iii(data, identity, entries, pending, manual,
                        reviewed_document, reviewed_hospital_use, fact_decision):
    annex = data.get('annex_iii') if isinstance(data.get('annex_iii'), dict) else {}
    if not nonempty(annex.get('identificador_producte')):
        pending.add('capcalera_identificador_producte')
    reviewed_document('declaracio_conformitat', 'validacio_declaracio_conformitat', True)
    reviewed_document('instruccions_us', 'validacio_instruccions_us', True)
    certificate = _document(data, 'certificat_ce_organisme_notificat')
    if isinstance(certificate, dict) and nonempty(certificate.get('nom')):
        reviewed_document('certificat_ce_organisme_notificat',
                          'validacio_certificat_ce_organisme_notificat', False)
    reviewed_hospital_use()
    fact_decision('validacio_registre_ia_alt_risc', 'registre_correspon_producte')
    if _annex_i_declared(identity) is False:
        fact_decision('validacio_exclusio_mdr_ivdr', 'exclusio_justificada')


def _evaluate_low_risk(entries, pending, manual, fact_decision):
    fact_decision('validacio_exclusio_mdr_ivdr', 'exclusio_justificada')
    entry = entries.get('validacio_exclusio_annex_iii')
    if not _reviewed(entry):
        manual.add('validacio_exclusio_annex_iii')
        return

    formal_scope = entry.get('encaixa_formalment_annex_iii')
    require(formal_scope in DECISIONS,
            'M19: resposta invàlida sobre l’encaix formal a l’Annex III.')
    if formal_scope == 'no':
        return
    if formal_scope != 'si':
        manual.add('validacio_exclusio_annex_iii')
        return

    provider_declaration = _provider_commercializes_high_risk(entry)
    require(provider_declaration in DECISIONS,
            'M19: resposta invàlida sobre la declaració comercial del proveïdor.')
    if provider_declaration == 'no':
        return
    if provider_declaration == 'si':
        pending.add('validacio_exclusio_annex_iii')
        return
    manual.add('validacio_exclusio_annex_iii')


def _conditions(table, risk, route, request, include_transversal=False):
    conditions = []
    if include_transversal:
        conditions.extend(table['condicions_transversals'])
    if request in INVENTORY_REQUESTS:
        conditions.extend(table['condicions_internes'])
    if risk == 'alt_risc':
        conditions.extend(table['condicions_alt_risc'])
    if route == 'annex_iii':
        conditions.extend(table['condicions_annex_iii'])
    return [dict(item) for item in conditions]


def _finish(lock, identity, route, risk, state, pending, manual, trace,
            conditions, table, data, registry, annex, request, ai_actors=None):
    header = _header(identity, annex, route, registry)
    ai_actors = list(ai_actors or [])
    return {
        'modul': 'M19',
        'versio_motor': VERSION,
        'mode': 'esborrany_pendent_aprovacio_institucional',
        'estat': state,
        'expedient': identity['expedient'],
        'data_avaluacio': identity['data_avaluacio'],
        'tipus_peticio_comercial': request,
        'via_revisada': route,
        'classificacio_reguladora_ia': _final_classification(data, route, risk),
        'etiqueta_classificacio_reguladora_ia': CLASSIFICATION_LABELS.get(
            _final_classification(data, route, risk), 'No determinada'),
        'qualificacio_risc_ia': risk,
        'rol_hospital': 'desplegador',
        'hospital_es_organisme_public': any(
            actor.get('rol_declarat') == 'desplegador' and
            actor.get('es_organisme_public') is True
            for actor in ai_actors
        ),
        'actors_llei_ia': ai_actors,
        'capcalera': header,
        'dictamen_emissible': state in DICTAMEN_STATES,
        'signatura_habilitada': state in DICTAMEN_STATES,
        'artefacte_sortida': ('dictamen.md' if state in DICTAMEN_STATES else
                              'orientacio.md' if state == 'orientacion_favorable' else None),
        'pendents': sorted(pending),
        'revisio_manual': sorted(manual),
        'condicions_implementacio': conditions,
        'traca': trace,
        'reproduccio': {
            'entrada_sha256': digest(data),
            'paquet_sha256': digest(lock),
            'motor_sha256': _sha256(Path(__file__).read_bytes()),
        },
        'limits': [
            'No autentica documents, registres ni signatures durant l’execució.',
            'No consulta fonts web durant l’execució.',
            'La classificació final es contrasta amb la via declarada i els fets revisats; no reclassifica el producte.',
            'La signatura interna no equival a una signatura electrònica qualificada.',
        ],
    }


def _classification_text(result):
    return result.get('etiqueta_classificacio_reguladora_ia', 'No determinada')


def _header_lines(result):
    header = result['capcalera']
    rows = [
        '- **Expedient:** ' + header.get('expedient', ''),
        '- **Software:** ' + header.get('software', ''),
        '- **Versió:** ' + header.get('versio', ''),
        '- **Fabricant:** ' + header.get('fabricant', ''),
    ]
    if result['via_revisada'] == 'annex_i':
        rows.extend([
            '- **UDI-DI:** ' + header.get('udi_di', ''),
            '- **Basic UDI-DI:** ' + header.get('basic_udi_di', ''),
            '- **Legislació aplicable:** ' + header.get('legislacio_aplicable', ''),
            '- **Classe de risc:** ' + header.get('classe_risc', ''),
        ])
    if result['via_revisada'] == 'annex_iii':
        rows.append('- **Identificador del producte:** ' +
                    header.get('identificador_producte', ''))
    return rows


def _conditions_lines(result):
    if not result['condicions_implementacio']:
        return []
    rows = ['## Condicions per a la implementació', '']
    for item in result['condicions_implementacio']:
        citation = ' (article ' + item['article'] + ')' if item.get('article') else ''
        rows.append('- ' + item['text'].rstrip('.') + citation + '.')
    return rows


def _actor_lines(result):
    actors = result.get('actors_llei_ia') or []
    if not actors:
        return []
    rows = ['## Actors de la Llei d’IA', '', '| Nom | Identificador | Rol |',
            '| --- | --- | --- |']
    for actor in actors:
        cell = lambda value: str(value).replace('|', '\\|').replace('\n', ' ').strip()
        rows.append('| ' + cell(actor.get('nom', '')) + ' | ' +
                    cell(actor.get('identificador_agent_economic', '')) + ' | ' +
                    cell(actor.get('rol_declarat', '')) + ' |')
    return rows


def draft_document(result):
    require(result['estat'] in DICTAMEN_STATES,
            'M19: l’estat no permet preparar un dictamen.')
    lines = ['# Dictamen CEDIAL — software comercial', '']
    lines.extend(_header_lines(result))
    lines.extend(['', '## Classificació revisada', '',
                  _classification_text(result) + '.', ''])
    if result['via_revisada'] == 'annex_i' and result['qualificacio_risc_ia'] == 'baix_risc':
        lines.extend(['La conclusió de baix risc es fonamenta en l’article 6(1): '
                      'la condició d’alt risc de l’Annex I requereix també una avaluació '
                      'de conformitat per un tercer.', ''])
    lines.extend(_actor_lines(result))
    lines.extend(_conditions_lines(result))
    if result['qualificacio_risc_ia'] == 'alt_risc':
        lines.extend(['', APPLICABILITY_MARKER])
    lines.extend(['', '## Signatura', '', SIGNATURE_MARKER, ''])
    return '\n'.join(lines)


def orientation_document(result):
    require(result['estat'] == 'orientacion_favorable',
            'M19: l’estat no permet preparar una orientació.')
    lines = ['# Orientació CEDIAL — software comercial', '',
             '> Aquest document és una orientació de consulta inicial i no és un dictamen CEDIAL.', '']
    lines.extend(_header_lines(result))
    lines.extend(['', '## Classificació revisada', '',
                  _classification_text(result) + '.', ''])
    lines.extend(_conditions_lines(result))
    return '\n'.join(lines)


def report(result):
    if result['estat'] in DICTAMEN_STATES:
        return draft_document(result)
    if result['estat'] == 'orientacion_favorable':
        return orientation_document(result)
    lines = ['# Resultat M19', '', '- **Expedient:** ' + result['expedient'],
             '- **Estat:** ' + result['estat']]
    if result['pendents']:
        lines.extend(['', '## Pendents tècnics', ''] +
                     ['- ' + item for item in result['pendents']])
    if result['revisio_manual']:
        lines.extend(['', '## Revisió manual', ''] +
                     ['- ' + item for item in result['revisio_manual']])
    return '\n'.join(lines) + '\n'


def applicability_note(result, signature_date):
    require(valid_date(signature_date), 'M19: data de signatura invàlida.')
    if result['qualificacio_risc_ia'] != 'alt_risc':
        return ''
    if result['via_revisada'] == 'annex_iii':
        date, label = '2027-12-02', 'Annex III i article 6(2)'
    else:
        date, label = '2028-08-02', 'Annex I i article 6(1)'
    verb = 'és aplicable des del' if signature_date >= date else 'serà aplicable a partir del'
    return ('## Nota d’aplicabilitat temporal\n\nLa regulació d’IA d’alt risc per a ' +
            label + ' ' + verb + ' **' + date + '**.')


def sign_document(result, draft, signer, source_hashes):
    """Return the signed draft and a detached internal-signature record."""
    require(result.get('modul') == 'M19' and result.get('estat') in DICTAMEN_STATES,
            'M19: només es poden firmar dictàmens favorables.')
    require(isinstance(signer, dict) and all(nonempty(signer.get(key)) for key in
            ('nom', 'carrec', 'firma')) and valid_date(signer.get('data_firma')),
            'M19: cal informar nom, càrrec, data de firma i confirmació interna.')
    require(SIGNATURE_MARKER in draft,
            'M19: el borrador no conté un bloc de signatura pendent.')
    note = applicability_note(result, signer['data_firma'])
    signed = draft.replace(APPLICABILITY_MARKER, note).replace(
        SIGNATURE_MARKER,
        ('- **Persona signant:** ' + signer['nom'] + '\n'
         '- **Càrrec:** ' + signer['carrec'] + '\n'
         '- **Data de firma:** ' + signer['data_firma'] + '\n'
         '- **Confirmació interna:** ' + signer['firma']))
    final_hash = _sha256(signed.encode('utf-8'))
    record = {
        'format': 'cedial-m19-signatura-1.0',
        'modul': 'M19',
        'versio_motor': VERSION,
        'expedient': result['expedient'],
        'tipus_firma': 'confirmacio_interna_no_qualificada',
        'signant': dict(signer),
        'resultat_sha256': source_hashes['resultat_sha256'],
        'dictamen_esborrany_sha256': source_hashes['dictamen_esborrany_sha256'],
        'dictamen_signat_sha256': final_hash,
    }
    return signed, record
