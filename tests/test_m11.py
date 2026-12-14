from copy import deepcopy
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from motor_cedial import m05, m06, m07, m08, m09, m10, m11
from tests.m06_fixtures import fixture, obs as obs07
from tests.test_m09 import entry as m09_entry, obs

ROOT = Path(__file__).resolve().parents[1]
LOCK = 'motor_cedial/paquet-m11.lock.json'
# Les dues accions que M11 pot demanar a qui revisa: tornar a la cadena d’antecedents o documentar un fet propi.
REVIEW_CHAIN = 'Revisar la cadena d’antecedents.'
DOCUMENT_FACT = 'Aportar o revisar la justificació documentada.'


def m07_entry(regime='MDR', hypotheses=None):
    upstream = fixture(
        {'id': 'M11-SINTETIC', 'nom': 'Producte fictici M11', 'regim': regime, 'hipotesis': hypotheses or {}}
    )
    values = [
        ('mateixa_unitat', True),
        ('rol_revisat', True),
        ('via_solicitada', 'ordinaria'),
        ('via_especial', False),
        ('esteril', False),
        ('funcio_mesura', False),
        ('quirurgic_reutilitzable', False),
    ]
    return {
        'schema_version': 'M07-2.0',
        'expedient': upstream['expedient'],
        'data_avaluacio': upstream['data_avaluacio'],
        'unitat': deepcopy(upstream['unitat']),
        'entrada_m06': upstream,
        'resultat_m06_sha256': m05.digest(m06.evaluate(upstream)),
        'evidencies': deepcopy(upstream['evidencies']),
        'fets': {key: obs07(value) for key, value in values},
    }


def compatible_m09(m07_data, m08_facts=None):
    data = m09_entry(m08_facts=m08_facts)
    data['expedient'] = m07_data['expedient']
    data['unitat'] = deepcopy(m07_data['unitat'])
    data['entrada_m08']['expedient'] = m07_data['expedient']
    data['entrada_m08']['unitat'] = deepcopy(m07_data['unitat'])
    data['resultat_m08_sha256'] = m08.digest(m08.evaluate(data['entrada_m08']))
    return data


def compatible_m10(m09_data):
    values = {name: False for name in m10.FACTS}
    values['mateixa_unitat'] = True
    return {
        'schema_version': 'M10-1.0',
        'expedient': m09_data['expedient'],
        'data_avaluacio': '2026-09-20',
        'unitat': deepcopy(m09_data['unitat']),
        'entrada_m09': m09_data,
        'resultat_m09_sha256': m09.digest(m09.evaluate(m09_data)),
        'evidencies': deepcopy(m09_data['evidencies']),
        'fets': {key: obs(value) for key, value in values.items()},
    }


def entry(facts=None, m09_facts=None):
    upstream07 = m07_entry('MDR', {'decisio_diagnostic_terapia': True})
    upstream09 = compatible_m09(upstream07, m09_facts)
    upstream10 = compatible_m10(upstream09)
    values = {
        'mateixa_unitat': True,
        'cobert_annex_i': True,
        'sistema_o_component_seguretat': True,
        'avaluacio_tercer_requerida': True,
    }
    values.update(facts or {})
    return {
        'schema_version': 'M11-1.0',
        'expedient': upstream07['expedient'],
        'data_avaluacio': '2026-09-20',
        'unitat': deepcopy(upstream07['unitat']),
        'entrada_m07': upstream07,
        'sha_m07': m07.digest(m07.evaluate(upstream07)),
        'entrada_m09': upstream09,
        'sha_m09': m09.digest(m09.evaluate(upstream09)),
        'entrada_m10': upstream10,
        'sha_m10': m10.digest(m10.evaluate(upstream10)),
        'evidencies': deepcopy(upstream10['evidencies']),
        'fets': {key: obs(value) for key, value in values.items()},
    }


def reseal(data):
    """Torna a calcular les empremtes de la cadena després de canviar un fet d’un antecedent.

    L’entrada continua sent coherent: M11 rep exactament el que M07, M09 i M10 calculen ara. Sense això, el canvi
    es rebutjaria com a cadena alterada i no es veuria com M11 tracta l’estat de l’antecedent.
    """
    upstream10 = data['entrada_m10']
    upstream10['resultat_m09_sha256'] = m09.digest(m09.evaluate(upstream10['entrada_m09']))
    data['sha_m07'] = m07.digest(m07.evaluate(data['entrada_m07']))
    data['sha_m09'] = m09.digest(m09.evaluate(data['entrada_m09']))
    data['sha_m10'] = m10.digest(m10.evaluate(upstream10))
    return data


def outcome(result):
    return result['estat'], result['alt_risc_via_producte']


def fired_rules(result):
    return [row['regla'] for row in result['traca']]


def pending_kinds(result):
    """Què queda pendent i de quina mena: «revisio» (contradicció o bloqueig) o «informacio» (falta acreditar-ho)."""
    return {row['fet']: row['tipus'] for row in result['preguntes_pendents']}


def package_copy(directory, lock_path=LOCK):
    """Copia un paquet del motor (els fitxers del lock i el lock) a una carpeta temporal, per poder-lo alterar.

    Sense dir res, el de M11. Les proves de M12 hi passen el seu lock.
    """
    root = Path(directory)
    lock = json.loads((ROOT / lock_path).read_text(encoding='utf-8'))
    for path in [row['ruta'] for row in lock['fitxers']] + [lock_path]:
        destination = root / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / path, destination)
    return root, lock


class M11Tests(unittest.TestCase):
    def test_accumulates_article_6_1_conditions(self):
        result = m11.evaluate(entry())
        self.assertEqual((result['estat'], result['alt_risc_via_producte']), ('resolt', True))
        for field in ['cobert_annex_i', 'sistema_o_component_seguretat', 'avaluacio_tercer_requerida']:
            with self.subTest(field=field):
                result = m11.evaluate(entry({field: False}))
                if field == 'avaluacio_tercer_requerida':
                    self.assertEqual(result['estat'], 'revisio_experta')
                else:
                    self.assertEqual((result['estat'], result['alt_risc_via_producte']), ('resolt', False))

    def test_safe_gates_for_unknown_conflict_and_non_applicable_scope(self):
        data = entry()
        data['fets']['cobert_annex_i'] = {'valor': None, 'estat': 'desconegut'}
        self.assertEqual(m11.evaluate(data)['estat'], 'pendent_informacio')
        self.assertEqual(m11.evaluate(entry({'mateixa_unitat': False}))['estat'], 'revisio_experta')
        no_scope = entry(m09_facts={'inferencia': False, 'tecnica': 'regles_manuals_només'})
        self.assertEqual(m11.evaluate(no_scope)['estat'], 'no_aplicable')

    def test_is_deterministic_and_verifies_chain(self):
        data = entry()
        original = deepcopy(data)
        with patch('socket.socket', side_effect=AssertionError('Sense xarxa')):
            self.assertEqual(m11.evaluate(data), m11.evaluate(data))
        self.assertEqual(data, original)
        data = entry()
        data['sha_m09'] = '0' * 64
        with self.assertRaises(m11.InputError):
            m11.evaluate(data)

    def test_m07_under_review_or_pending_is_propagated_without_deciding(self):
        # M11-G01 (RF-012, CA-012): si M07 no ha resolt la via del producte, M11 propaga la revisió o el pendent i
        # no determina l’alt risc, encara que els tres fets de l’article 6(1) estiguin verificats com a certs.
        review = entry()
        review['entrada_m07']['fets']['via_especial'] = obs07(True)  # via especial: M07 no n’infereix cap exempció
        result = m11.evaluate(reseal(review))
        self.assertEqual(result['resultats_antecedents']['m07']['estat'], 'revisio_experta')
        self.assertEqual(outcome(result), ('revisio_experta', None))
        self.assertEqual(fired_rules(result), ['M11-G01'])
        self.assertEqual(
            result['preguntes_pendents'], [{'fet': 'M07', 'tipus': 'revisio', 'pregunta': None, 'accio': REVIEW_CHAIN}]
        )
        waiting = entry()
        del waiting['entrada_m07']['fets']['rol_revisat']  # sense el rol revisat, M07 queda pendent d’informació
        result = m11.evaluate(reseal(waiting))
        self.assertEqual(result['resultats_antecedents']['m07']['estat'], 'pendent_informacio')
        self.assertEqual(outcome(result), ('pendent_informacio', None))
        self.assertEqual(fired_rules(result), ['M11-G01'])
        self.assertEqual(
            result['preguntes_pendents'],
            [{'fet': 'M07', 'tipus': 'informacio', 'pregunta': None, 'accio': REVIEW_CHAIN}],
        )

    def test_m09_under_review_or_pending_keeps_the_route_open(self):
        # M11-G01: un àmbit de l’AI Act sense resoldre a M09 tampoc deixa tancar la via de producte. M10 es calcula
        # sobre aquest mateix M09: no pot descartar indicis i hi afegeix el seu bloqueig.
        review = entry()
        facts = review['entrada_m09']['fets']
        facts['finalitat_exclusiva_militar_defensa_seguretat'] = obs(True)
        facts['finalitat_mixta_o_no_exclosa'] = obs(True)  # exclusiva i mixta alhora: M09 ho deriva a revisió
        result = m11.evaluate(reseal(review))
        self.assertEqual(result['resultats_antecedents']['m09']['estat'], 'revisio_experta')
        self.assertEqual(outcome(result), ('revisio_experta', None))
        self.assertEqual(pending_kinds(result), {'M09': 'revisio', 'M10': 'revisio'})
        waiting = entry()
        waiting['entrada_m09']['fets']['desplegador_ue'] = {'valor': None, 'estat': 'desconegut'}
        result = m11.evaluate(reseal(waiting))
        upstream = result['resultats_antecedents']
        self.assertEqual(upstream['m09']['estat'], 'pendent_informacio')
        self.assertTrue(upstream['m10']['bloqueig_resolutiu'])
        # El que falta a M09 és informació; el que porta el resultat a revisió és el bloqueig de M10.
        self.assertEqual(outcome(result), ('revisio_experta', None))
        self.assertEqual(pending_kinds(result), {'M09': 'informacio', 'M10': 'revisio'})

    def test_unresolved_m10_indicator_blocks_a_favourable_result(self):
        # «Un indici no resolt de M10 bloquejarà el resultat» (disseny/M11-alt-risc-producte/README.md). Sense
        # l’indici, un producte fora de l’annex I queda resolt com a no alt risc per aquesta via; amb l’indici, no.
        data = entry({'cobert_annex_i': False})
        data['entrada_m10']['fets']['puntuacio_social_perjudicial'] = obs(True)
        result = m11.evaluate(reseal(data))
        screening = result['resultats_antecedents']['m10']
        self.assertEqual((screening['estat_cribratge'], screening['bloqueig_resolutiu']), ('indici_prohibicio', True))
        self.assertEqual(outcome(result), ('revisio_experta', None))
        self.assertEqual(fired_rules(result), ['M11-G01'])
        self.assertEqual(result['traca'][0]['motiu'], 'Cal resoldre una contradicció o un bloqueig en els antecedents.')
        self.assertEqual(
            result['preguntes_pendents'], [{'fet': 'M10', 'tipus': 'revisio', 'pregunta': None, 'accio': REVIEW_CHAIN}]
        )

    def test_identity_not_verified_or_not_matching_stops_before_article_6_1(self):
        # M11-Q01: la unitat ha de ser la de M07, M09 i M10, i ha de constar verificat. Una declaració no n’hi ha
        # prou (pendent); una contradicció o una unitat diferent de la dels antecedents demana revisió.
        declared = entry()
        declared['fets']['mateixa_unitat'] = {
            'valor': True,
            'estat': 'declarat',
            'justificacio': 'Ho declara el sol·licitant.',
        }
        result = m11.evaluate(declared)
        self.assertEqual(outcome(result), ('pendent_informacio', None))
        self.assertEqual(
            result['preguntes_pendents'],
            [{'fet': 'mateixa_unitat', 'tipus': 'informacio', 'pregunta': 'M11-Q01', 'accio': DOCUMENT_FACT}],
        )
        conflicting = entry()
        conflicting['fets']['mateixa_unitat'] = dict(obs(True), estat='contradictori')
        result = m11.evaluate(conflicting)
        self.assertEqual(outcome(result), ('revisio_experta', None))
        self.assertEqual(pending_kinds(result), {'mateixa_unitat': 'revisio'})
        # El fet diu «mateixa unitat», però la versió no és la dels antecedents: M11 ho comprova pel seu compte.
        other_unit = entry()
        other_unit['unitat']['versio'] = '9.9.9'
        result = m11.evaluate(other_unit)
        self.assertEqual(outcome(result), ('revisio_experta', None))
        self.assertEqual(pending_kinds(result), {'unitat_o_expedient': 'revisio'})

    def test_contradictory_article_6_1_fact_goes_to_expert_review(self):
        # M11-X01: un fet contradictori no compta com a acreditat, ni que el valor anotat sigui «cert». No es
        # resol l’alt risc i es demana revisar aquell fet, amb la pregunta del formulari que el recull.
        questions = {
            'cobert_annex_i': 'M11-Q02',
            'sistema_o_component_seguretat': 'M11-Q03',
            'avaluacio_tercer_requerida': 'M11-Q04',
        }
        for field, question in questions.items():
            with self.subTest(field=field):
                data = entry()
                data['fets'][field] = dict(obs(True), estat='contradictori')
                result = m11.evaluate(data)
                self.assertEqual(outcome(result), ('revisio_experta', None))
                self.assertEqual(fired_rules(result), ['M11-X01'])
                self.assertEqual(
                    result['preguntes_pendents'],
                    [{'fet': field, 'tipus': 'revisio', 'pregunta': question, 'accio': DOCUMENT_FACT}],
                )
        # La contradicció pesa més que la falta d’informació, i cada fet conserva la seva mena de pendent.
        data = entry()
        data['fets']['cobert_annex_i'] = dict(obs(True), estat='contradictori')
        del data['fets']['sistema_o_component_seguretat']
        result = m11.evaluate(data)
        self.assertEqual(outcome(result), ('revisio_experta', None))
        self.assertEqual(
            pending_kinds(result), {'cobert_annex_i': 'revisio', 'sistema_o_component_seguretat': 'informacio'}
        )

    def test_validate_alone_accepts_the_contract_and_names_each_violation(self):
        # Contracte d’entrada M11-1.0 (motor_cedial/contracte-m11.md): es pot validar una entrada sense avaluar-la.
        base = entry()
        self.assertIsNone(m11.validate(deepcopy(base)))
        fact = 'cobert_annex_i'
        cases = [
            (lambda d: d.update(extra=True), 'M11: camps arrel absents o desconeguts.'),
            (lambda d: d.pop('sha_m10'), 'M11: camps arrel absents o desconeguts.'),
            (lambda d: d.update(schema_version='M11-2.0'), 'M11: capçalera invàlida.'),
            # M10 es va avaluar el 20/09/2026: M11 no pot portar una data anterior.
            (lambda d: d.update(data_avaluacio='2026-09-19'), 'M11 no pot precedir un mòdul antecedent.'),
            (lambda d: d['unitat'].pop('versio'), 'M11: unitat invàlida.'),
            (lambda d: d.update(sha_m07='0' * 63), 'M11: empremta invàlida.'),
            (lambda d: d.update(sha_m09='G' * 64), 'M11: empremta invàlida.'),
            (lambda d: d['evidencies'].append(deepcopy(d['evidencies'][0])), 'M11: evidència invàlida o duplicada.'),
            (lambda d: d['fets'].update(inventat=obs(True)), 'M11: fet desconegut.'),
            (lambda d: d['fets'][fact].update(estat='aprovat'), fact + ': observació invàlida.'),
            (lambda d: d['fets'][fact].update(valor='sí'), fact + ': valor invàlid.'),
            (
                lambda d: d['fets'].update({fact: {'valor': False, 'estat': 'desconegut'}}),
                fact + ': desconegut requereix null.',
            ),
            (lambda d: d['fets'][fact].update(evidencies=['E-INEXISTENT']), fact + ': evidència inexistent.'),
            (lambda d: d['fets'][fact].update(revisor='  '), fact + ': metadada invàlida.'),
            (lambda d: d['fets'][fact].update(data_revisio='2026-09-21'), fact + ': data invàlida.'),
            (lambda d: d['fets'][fact].pop('justificacio'), fact + ': revisió incompleta.'),
        ]
        for change, message in cases:
            data = deepcopy(base)
            change(data)
            with self.subTest(message=message):
                with self.assertRaises(m11.InputError) as raised:
                    m11.validate(data)
                self.assertEqual(str(raised.exception), message)

    def test_changed_package_stops_the_module_and_the_lock_is_not_repaired(self):
        # RF-025, CA-025: si el paquet de regles no coincideix amb el seu lock, M11 no es pot carregar.
        table = m11.DESIGN + 'taules-decisio.json'
        with tempfile.TemporaryDirectory() as directory:
            root, lock = package_copy(directory)
            # La còpia intacta es llegeix: les quatre regles de la taula i una pregunta per cada fet de M11.
            _, rules, questions = m11.load_package(root)
            self.assertEqual(set(rules), {'M11-G01', 'M11-A01', 'M11-N01', 'M11-X01'})
            self.assertEqual({row['camp'] for row in questions}, m11.FACTS)
            before = (root / LOCK).read_bytes()
            with (root / table).open('a') as changed:
                changed.write(' ')
            with self.assertRaises(m11.PackageError) as raised:
                m11.load_package(root)
            self.assertEqual(str(raised.exception), 'No es pot llegir M11: Paquet M11 modificat: ' + table)
            self.assertEqual((root / LOCK).read_bytes(), before)
            # Treure la taula canviada de l’inventari del lock tampoc serveix per amagar el canvi.
            shorter = dict(lock, fitxers=[row for row in lock['fitxers'] if row['ruta'] != table])
            (root / LOCK).write_text(json.dumps(shorter), encoding='utf-8')
            with self.assertRaises(m11.PackageError) as raised:
                m11.load_package(root)
            self.assertEqual(str(raised.exception), 'No es pot llegir M11: Inventari M11 incomplet.')
        with tempfile.TemporaryDirectory() as directory:
            root, lock = package_copy(directory)
            (root / 'motor_cedial/contracte-m11.md').unlink()
            with self.assertRaises(m11.PackageError) as raised:
                m11.load_package(root)
            self.assertEqual(str(raised.exception), 'No es pot llegir M11: Fitxer M11 absent o fora del paquet.')
            # Un lock d’una altra versió del mòdul no és el d’aquest motor.
            (root / LOCK).write_text(json.dumps(dict(lock, versio='9.9.9')), encoding='utf-8')
            with self.assertRaises(m11.PackageError) as raised:
                m11.load_package(root)
            self.assertEqual(str(raised.exception), 'No es pot llegir M11: Paquet M11 incompatible.')


if __name__ == '__main__':
    unittest.main()
