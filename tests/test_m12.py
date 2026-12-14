from copy import deepcopy
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from motor_cedial import m09, m10, m12
from tests.test_m10 import entry as m10_entry
from tests.test_m09 import obs

ROOT = Path(__file__).resolve().parents[1]
LOCK = 'motor_cedial/paquet-m12.lock.json'
# Les dues accions que M12 pot demanar a qui revisa: tornar a la cadena d’antecedents o documentar un fet propi.
REVIEW_CHAIN = 'Revisar la cadena d’antecedents.'
DOCUMENT_FACT = 'Aportar o revisar la justificació documentada.'


def entry(facts=None):
    upstream10 = m10_entry()
    upstream09 = upstream10['entrada_m09']
    values = {
        'mateixa_unitat': True,
        'cas_annex_iii': 'cap',
        'filtre_art_6_3_documentat': False,
        'perfilat_persones_fisiques': False,
    }
    values.update(facts or {})
    return {
        'schema_version': 'M12-1.0',
        'expedient': upstream09['expedient'],
        'data_avaluacio': '2026-09-20',
        'unitat': deepcopy(upstream09['unitat']),
        'entrada_m09': upstream09,
        'sha_m09': m09.digest(m09.evaluate(upstream09)),
        'entrada_m10': upstream10,
        'sha_m10': m10.digest(m10.evaluate(upstream10)),
        'evidencies': deepcopy(upstream10['evidencies']),
        'fets': {key: obs(value) for key, value in values.items()},
    }


def reseal(data):
    """Torna a calcular les empremtes de la cadena després de canviar un fet d’un antecedent.

    L’entrada continua sent coherent: M12 rep exactament el que M09 i M10 calculen ara. Sense això, el canvi es
    rebutjaria com a cadena alterada i no es veuria com M12 tracta l’estat de l’antecedent.
    """
    upstream10 = data['entrada_m10']
    upstream10['resultat_m09_sha256'] = m09.digest(m09.evaluate(upstream10['entrada_m09']))
    data['sha_m09'] = m09.digest(m09.evaluate(data['entrada_m09']))
    data['sha_m10'] = m10.digest(m10.evaluate(upstream10))
    return data


def outcome(result):
    return result['estat'], result['alt_risc_via_us']


def fired_rules(result):
    return [row['regla'] for row in result['traca']]


def pending_kinds(result):
    """Què queda pendent i de quina mena: «revisio» (contradicció o bloqueig) o «informacio» (falta acreditar-ho)."""
    return {row['fet']: row['tipus'] for row in result['preguntes_pendents']}


def package_copy(directory):
    """Copia el paquet M12 (els fitxers del lock i el lock) a una carpeta temporal, per poder-lo alterar."""
    root = Path(directory)
    lock = json.loads((ROOT / LOCK).read_text(encoding='utf-8'))
    for path in [row['ruta'] for row in lock['fitxers']] + [LOCK]:
        destination = root / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / path, destination)
    return root, lock


class M12Tests(unittest.TestCase):
    def test_annex_iii_and_profiling_are_resolved_conservatively(self):
        self.assertEqual((m12.evaluate(entry())['estat'], m12.evaluate(entry())['alt_risc_via_us']), ('resolt', False))
        high = m12.evaluate(entry({'cas_annex_iii': 'ocupacio'}))
        self.assertEqual((high['estat'], high['alt_risc_via_us']), ('resolt', True))
        profiled = m12.evaluate(
            entry({'cas_annex_iii': 'ocupacio', 'perfilat_persones_fisiques': True, 'filtre_art_6_3_documentat': True})
        )
        self.assertEqual((profiled['estat'], profiled['alt_risc_via_us']), ('resolt', True))

    def test_filter_and_missing_data_do_not_close_the_case(self):
        filtered = m12.evaluate(entry({'cas_annex_iii': 'ocupacio', 'filtre_art_6_3_documentat': True}))
        self.assertEqual((filtered['estat'], filtered['alt_risc_via_us']), ('revisio_experta', None))
        data = entry()
        data['fets']['cas_annex_iii'] = {'valor': None, 'estat': 'desconegut'}
        self.assertEqual(m12.evaluate(data)['estat'], 'pendent_informacio')
        self.assertEqual(m12.evaluate(entry({'mateixa_unitat': False}))['estat'], 'revisio_experta')

    def test_is_deterministic_and_verifies_chain(self):
        data = entry()
        original = deepcopy(data)
        with patch('socket.socket', side_effect=AssertionError('Sense xarxa')):
            self.assertEqual(m12.evaluate(data), m12.evaluate(data))
        self.assertEqual(data, original)
        data = entry()
        data['sha_m10'] = '0' * 64
        with self.assertRaises(m12.InputError):
            m12.evaluate(data)

    def test_m09_under_review_or_pending_does_not_close_the_result(self):
        # M12-G01 (RF-013, CA-013): si M09 no ha resolt l’àmbit de l’AI Act, M12 no tanca el resultat. Sense aquest
        # fre, l’entrada de base (cap cas de l’annex III) quedaria resolta com a no alt risc. M10 es calcula sobre
        # aquest mateix M09: no pot descartar indicis i hi afegeix el seu bloqueig.
        review = entry()
        facts = review['entrada_m09']['fets']
        facts['finalitat_exclusiva_militar_defensa_seguretat'] = obs(True)
        facts['finalitat_mixta_o_no_exclosa'] = obs(True)  # exclusiva i mixta alhora: M09 ho deriva a revisió
        result = m12.evaluate(reseal(review))
        self.assertEqual(result['resultats_antecedents']['m09']['estat'], 'revisio_experta')
        self.assertEqual(outcome(result), ('revisio_experta', None))
        self.assertEqual(fired_rules(result), ['M12-G01'])
        self.assertEqual(pending_kinds(result), {'M09': 'revisio', 'M10': 'revisio'})
        waiting = entry()
        waiting['entrada_m09']['fets']['desplegador_ue'] = {'valor': None, 'estat': 'desconegut'}
        result = m12.evaluate(reseal(waiting))
        upstream = result['resultats_antecedents']
        self.assertEqual(upstream['m09']['estat'], 'pendent_informacio')
        self.assertTrue(upstream['m10']['bloqueig_resolutiu'])
        # El que falta a M09 és informació; el que porta el resultat a revisió és el bloqueig de M10.
        self.assertEqual(outcome(result), ('revisio_experta', None))
        self.assertEqual(pending_kinds(result), {'M09': 'informacio', 'M10': 'revisio'})

    def test_unresolved_m10_indicator_blocks_a_favourable_conclusion(self):
        # «Un indici o revisió oberta de M10 bloquejarà qualsevol conclusió favorable»
        # (disseny/M12-alt-risc-cas-us/README.md). Sense l’indici, «cap cas de l’annex III» és no alt risc.
        data = entry()
        data['entrada_m10']['fets']['raspallat_facial_no_dirigit'] = obs(True)
        result = m12.evaluate(reseal(data))
        screening = result['resultats_antecedents']['m10']
        self.assertEqual((screening['estat_cribratge'], screening['bloqueig_resolutiu']), ('indici_prohibicio', True))
        self.assertEqual(outcome(result), ('revisio_experta', None))
        self.assertEqual(fired_rules(result), ['M12-G01'])
        self.assertEqual(result['traca'][0]['motiu'], 'Cal resoldre una contradicció o un bloqueig en els antecedents.')
        self.assertEqual(
            result['preguntes_pendents'], [{'fet': 'M10', 'tipus': 'revisio', 'pregunta': None, 'accio': REVIEW_CHAIN}]
        )

    def test_unit_outside_the_ai_act_scope_is_not_screened_against_annex_iii(self):
        # M12-G01: si M09 resol la unitat fora de l’àmbit de l’AI Act, la via de l’annex III no és aplicable. M12
        # no diu ni que sigui d’alt risc ni que no ho sigui, encara que el cas declarat sigui un punt de l’annex III.
        scopes = [
            ({'desplegador_ue': False}, 'fora_ambit_territorial'),
            ({'recerca_cientifica_exclusiva': True}, 'exclusio_recerca_cientifica'),
        ]
        for facts, scope in scopes:
            with self.subTest(scope=scope):
                data = entry({'cas_annex_iii': 'ocupacio'})
                for name, value in facts.items():
                    data['entrada_m09']['fets'][name] = obs(value)
                result = m12.evaluate(reseal(data))
                self.assertEqual(result['resultats_antecedents']['m09']['ambit_ia'], scope)
                self.assertEqual(outcome(result), ('no_aplicable', None))
                self.assertEqual(fired_rules(result), ['M12-G01'])
                self.assertEqual(
                    result['traca'][0]['motiu'], 'Aquesta via no és aplicable a la unitat resolta per M09.'
                )
                self.assertEqual(result['preguntes_pendents'], [])

    def test_identity_not_verified_or_not_matching_stops_before_annex_iii(self):
        # M12-Q01: la unitat ha de ser la de M09 i M10, i ha de constar verificat. Una declaració no n’hi ha prou
        # (pendent); una contradicció o un expedient diferent del dels antecedents demana revisió.
        declared = entry()
        declared['fets']['mateixa_unitat'] = {
            'valor': True,
            'estat': 'declarat',
            'justificacio': 'Ho declara el sol·licitant.',
        }
        result = m12.evaluate(declared)
        self.assertEqual(outcome(result), ('pendent_informacio', None))
        self.assertEqual(fired_rules(result), ['M12-G01'])
        self.assertEqual(
            result['preguntes_pendents'],
            [{'fet': 'mateixa_unitat', 'tipus': 'informacio', 'pregunta': 'M12-Q01', 'accio': DOCUMENT_FACT}],
        )
        conflicting = entry()
        conflicting['fets']['mateixa_unitat'] = dict(obs(True), estat='contradictori')
        result = m12.evaluate(conflicting)
        self.assertEqual(outcome(result), ('revisio_experta', None))
        self.assertEqual(pending_kinds(result), {'mateixa_unitat': 'revisio'})
        # El fet diu «mateixa unitat», però els antecedents són d’un altre expedient: M12 ho comprova pel seu compte.
        other_file = entry()
        other_file['expedient'] = 'UN-ALTRE-EXPEDIENT'
        result = m12.evaluate(other_file)
        self.assertEqual(outcome(result), ('revisio_experta', None))
        self.assertEqual(pending_kinds(result), {'unitat_o_expedient': 'revisio'})

    def test_contradictory_annex_iii_fact_goes_to_expert_review(self):
        # M12-X01: un fet contradictori no compta com a acreditat, sigui quin sigui el valor anotat. Amb «ocupació»
        # verificat l’entrada es resoldria com a alt risc; cap d’aquestes tres contradiccions ho permet, i es
        # demana revisar aquell fet, amb la pregunta del formulari que el recull.
        contradictions = {
            'cas_annex_iii': ('cap', 'M12-Q02'),
            'filtre_art_6_3_documentat': (False, 'M12-Q03'),
            'perfilat_persones_fisiques': (False, 'M12-Q04'),
        }
        for field, (value, question) in contradictions.items():
            with self.subTest(field=field):
                data = entry({'cas_annex_iii': 'ocupacio'})
                data['fets'][field] = dict(obs(value), estat='contradictori')
                result = m12.evaluate(data)
                self.assertEqual(outcome(result), ('revisio_experta', None))
                self.assertEqual(fired_rules(result), ['M12-X01'])
                self.assertEqual(
                    result['preguntes_pendents'],
                    [{'fet': field, 'tipus': 'revisio', 'pregunta': question, 'accio': DOCUMENT_FACT}],
                )

    def test_every_annex_iii_point_of_the_form_is_high_risk_without_filter_or_profiling(self):
        # «cas_annex_iii és un valor tancat del formulari» (motor_cedial/contracte-m12.md): el motor accepta totes
        # les opcions del formulari i les resol amb M12-A01 (alt risc), tret de «cap», que és M12-N01.
        form = json.loads((ROOT / (m12.DESIGN + 'formulari.json')).read_text(encoding='utf-8'))
        options = next(row['opcions'] for row in form['preguntes'] if row['camp'] == 'cas_annex_iii')
        self.assertEqual(len(options), 9)  # els vuit àmbits de l’annex III i «cap»
        for option in options:
            with self.subTest(option=option):
                result = m12.evaluate(entry({'cas_annex_iii': option}))
                if option == 'cap':
                    self.assertEqual(outcome(result), ('resolt', False))
                    self.assertEqual(fired_rules(result), ['M12-N01'])
                else:
                    self.assertEqual(outcome(result), ('resolt', True))
                    self.assertEqual(fired_rules(result), ['M12-A01'])

    def test_validate_alone_accepts_the_contract_and_names_each_violation(self):
        # Contracte d’entrada M12-1.0 (motor_cedial/contracte-m12.md): es pot validar una entrada sense avaluar-la.
        base = entry()
        self.assertIsNone(m12.validate(deepcopy(base)))
        fact = 'cas_annex_iii'
        cases = [
            (lambda d: d.update(extra=True), 'M12: camps arrel absents o desconeguts.'),
            (lambda d: d.pop('entrada_m10'), 'M12: camps arrel absents o desconeguts.'),
            (lambda d: d.update(schema_version='M11-1.0'), 'M12: capçalera invàlida.'),
            # M10 es va avaluar el 20/09/2026: M12 no pot portar una data anterior.
            (lambda d: d.update(data_avaluacio='2026-09-19'), 'M12 no pot precedir un mòdul antecedent.'),
            (lambda d: d['unitat'].update(finalitat=' '), 'M12: unitat invàlida.'),
            (lambda d: d.update(sha_m09='0' * 63), 'M12: empremta invàlida.'),
            (lambda d: d.update(sha_m10='G' * 64), 'M12: empremta invàlida.'),
            (lambda d: d['evidencies'].append(deepcopy(d['evidencies'][0])), 'M12: evidència invàlida o duplicada.'),
            (lambda d: d['fets'].update(inventat=obs(True)), 'M12: fet desconegut.'),
            (lambda d: d['fets'][fact].update(estat='aprovat'), fact + ': observació invàlida.'),
            # El cas de l’annex III és una llista tancada; els altres tres fets són booleans.
            (lambda d: d['fets'][fact].update(valor='sanitat'), fact + ': valor invàlid.'),
            (lambda d: d['fets'][fact].update(valor=True), fact + ': valor invàlid.'),
            (
                lambda d: d['fets']['perfilat_persones_fisiques'].update(valor='cap'),
                'perfilat_persones_fisiques: valor invàlid.',
            ),
            (
                lambda d: d['fets'].update({fact: {'valor': 'cap', 'estat': 'desconegut'}}),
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
                with self.assertRaises(m12.InputError) as raised:
                    m12.validate(data)
                self.assertEqual(str(raised.exception), message)

    def test_changed_package_stops_the_module_and_the_lock_is_not_repaired(self):
        # RF-025, CA-025: si el paquet de regles no coincideix amb el seu lock, M12 no es pot carregar.
        table = m12.DESIGN + 'taules-decisio.json'
        with tempfile.TemporaryDirectory() as directory:
            root, lock = package_copy(directory)
            # La còpia intacta es llegeix: les cinc regles de la taula i una pregunta per cada fet de M12.
            _, rules, questions = m12.load_package(root)
            self.assertEqual(set(rules), {'M12-G01', 'M12-A01', 'M12-N01', 'M12-F01', 'M12-X01'})
            self.assertEqual({row['camp'] for row in questions}, m12.FACTS)
            before = (root / LOCK).read_bytes()
            with (root / table).open('a') as changed:
                changed.write(' ')
            with self.assertRaises(m12.PackageError) as raised:
                m12.load_package(root)
            self.assertEqual(str(raised.exception), 'No es pot llegir M12: Paquet M12 modificat: ' + table)
            self.assertEqual((root / LOCK).read_bytes(), before)
            # Treure la taula canviada de l’inventari del lock tampoc serveix per amagar el canvi.
            shorter = dict(lock, fitxers=[row for row in lock['fitxers'] if row['ruta'] != table])
            (root / LOCK).write_text(json.dumps(shorter), encoding='utf-8')
            with self.assertRaises(m12.PackageError) as raised:
                m12.load_package(root)
            self.assertEqual(str(raised.exception), 'No es pot llegir M12: Inventari M12 incomplet.')
        with tempfile.TemporaryDirectory() as directory:
            root, lock = package_copy(directory)
            (root / 'motor_cedial/contracte-m12.md').unlink()
            with self.assertRaises(m12.PackageError) as raised:
                m12.load_package(root)
            self.assertEqual(str(raised.exception), 'No es pot llegir M12: Fitxer M12 absent o fora del paquet.')
            # Un lock d’una altra versió del mòdul no és el d’aquest motor.
            (root / LOCK).write_text(json.dumps(dict(lock, versio='9.9.9')), encoding='utf-8')
            with self.assertRaises(m12.PackageError) as raised:
                m12.load_package(root)
            self.assertEqual(str(raised.exception), 'No es pot llegir M12: Paquet M12 incompatible.')


if __name__ == '__main__':
    unittest.main()
