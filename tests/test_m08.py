from copy import deepcopy
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from motor_cedial import m08

ROOT = Path(__file__).resolve().parents[1]


def obs(value):
    return {
        'valor': value,
        'estat': 'verificat',
        'evidencies': ['E-SINTETICA'],
        'revisor': 'REVISOR FICTICI — prova tècnica',
        'data_revisio': '2026-09-17',
        'justificacio': 'Hipòtesi de prova; no és evidència d’un producte real.',
    }


def fixture(**changes):
    values = {
        'unitat_delimitada': True,
        'arquitectura_descrita': True,
        'sistema_maquina': True,
        'autonomia': True,
        'adaptabilitat': False,
        'objectius': True,
        'inferencia': True,
        'tecnica': 'aprenentatge_automatic',
        'sortida': True,
        'influencia_entorn': True,
        'models_integrats': False,
    }
    values.update(changes.pop('facts', {}))
    data = {
        'schema_version': 'M08-1.0',
        'expedient': 'M08-SINTETIC',
        'data_avaluacio': '2026-09-17',
        'unitat': {
            'id': 'M08-UNITAT',
            'solucio': 'Solució sintètica',
            'versio': '0.1.0',
            'funcio': 'Funció sintètica',
            'finalitat': 'Finalitat sintètica de prova',
            'context_us': 'Prova local',
        },
        'evidencies': [{'id': 'E-SINTETICA', 'referencia': 'Document fictici', 'localitzador': 'Secció de prova'}],
        'fets': {k: obs(v) for k, v in values.items()},
        'models': changes.pop('models', []),
    }
    data.update(changes)
    return data


def model(review=True):
    return {
        'id': 'MODEL-1',
        'nom': 'Model sintètic',
        'versio': 'v1',
        'procedencia': 'proveidor_extern',
        'tipus': 'model_fundacional',
        'funcio': 'Generar una sortida de prova',
        'revisio': obs(review),
    }


class M08Tests(unittest.TestCase):
    def test_positive_ml_and_logic_with_or_without_adaptiveness(self):
        activated = set()
        for technique, adaptive in [('aprenentatge_automatic', False), ('logica_coneixement', True), ('hibrid', None)]:
            with self.subTest(technique=technique, adaptive=adaptive):
                data = fixture(facts={'tecnica': technique, 'adaptabilitat': adaptive})
                if adaptive is None:
                    del data['fets']['adaptabilitat']
                result = m08.evaluate(data)
                self.assertEqual((result['estat'], result['es_sistema_ia']), ('sistema_ia', True))
                activated |= {row['regla'] for row in result['traca']}
        self.assertIn('M08-A01', activated)
        self.assertIn('M08-A02', activated)

    def test_negative_paths_have_explicit_technical_basis(self):
        cases = [
            ({'sistema_maquina': False}, 'M08-N01'),
            ({'autonomia': False}, 'M08-N02'),
            ({'inferencia': False, 'tecnica': 'regles_manuals_només'}, 'M08-N03'),
            ({'inferencia': False, 'tecnica': 'processament_basic'}, 'M08-N03'),
            ({'sortida': False}, 'M08-N04'),
            ({'influencia_entorn': False}, 'M08-N04'),
        ]
        for facts, rule in cases:
            with self.subTest(facts=facts):
                result = m08.evaluate(fixture(facts=facts))
                self.assertEqual((result['estat'], result['es_sistema_ia']), ('no_sistema_ia', False))
                self.assertIn(rule, {row['regla'] for row in result['traca']})

    def test_boundary_techniques_require_expert_review(self):
        for technique in ['optimitzacio_matematica', 'prediccio_simple', 'mixt', 'altre', 'desconegut']:
            with self.subTest(technique=technique):
                result = m08.evaluate(fixture(facts={'tecnica': technique}))
                self.assertEqual((result['estat'], result['es_sistema_ia']), ('revisio_experta', None))
                self.assertIn('M08-X01', {row['regla'] for row in result['traca']})

    def test_unknown_or_declared_material_facts_never_become_non_ai(self):
        for field in [
            'unitat_delimitada',
            'arquitectura_descrita',
            'sistema_maquina',
            'autonomia',
            'objectius',
            'inferencia',
            'tecnica',
            'sortida',
            'influencia_entorn',
            'models_integrats',
        ]:
            with self.subTest(field=field):
                data = fixture()
                data['fets'][field] = {'valor': None, 'estat': 'desconegut'}
                result = m08.evaluate(data)
                self.assertEqual((result['estat'], result['es_sistema_ia']), ('pendent_informacio', None))
                self.assertIn(field, {row['fet'] for row in result['preguntes_pendents']})
                data = fixture()
                data['fets'][field] = {'valor': data['fets'][field]['valor'], 'estat': 'declarat'}
                self.assertEqual(m08.evaluate(data)['estat'], 'pendent_informacio')

    def test_contradictions_take_precedence(self):
        cases = [
            {'inferencia': False, 'tecnica': 'aprenentatge_automatic'},
            {'inferencia': True, 'tecnica': 'regles_manuals_només'},
            {'models_integrats': False},
        ]
        for facts in cases:
            with self.subTest(facts=facts):
                data = fixture(facts=facts)
                if facts.get('models_integrats') is False:
                    data['models'] = [model()]
                self.assertEqual(m08.evaluate(data)['estat'], 'revisio_experta')
                self.assertIn('M08-G04', {row['regla'] for row in m08.evaluate(data)['traca']})

    def test_models_are_recorded_but_not_classified_as_gpai(self):
        data = fixture(facts={'models_integrats': True}, models=[model()])
        result = m08.evaluate(data)
        self.assertEqual(result['estat'], 'sistema_ia')
        self.assertEqual(result['models_identificats'][0]['id'], 'MODEL-1')
        self.assertNotIn('es_gpai', result)
        self.assertNotIn('classificacio_gpai', result)
        self.assertIn('M08-M02', {row['regla'] for row in result['traca']})

    def test_missing_or_rejected_model_blocks_the_conclusion(self):
        data = fixture(facts={'models_integrats': True}, models=[])
        self.assertEqual(m08.evaluate(data)['estat'], 'revisio_experta')
        data = fixture(facts={'models_integrats': True}, models=[model()])
        data['models'][0]['revisio'] = {'valor': None, 'estat': 'desconegut'}
        self.assertEqual(m08.evaluate(data)['estat'], 'pendent_informacio')
        data = fixture(facts={'models_integrats': True}, models=[model(False)])
        self.assertEqual(m08.evaluate(data)['estat'], 'revisio_experta')
        self.assertIn('M08-M03', {row['regla'] for row in m08.evaluate(data)['traca']})

    def test_identity_and_architecture_negative_values_require_review(self):
        for field in ['unitat_delimitada', 'arquitectura_descrita']:
            data = fixture(facts={field: False})
            self.assertEqual(m08.evaluate(data)['estat'], 'revisio_experta')

    def test_invalid_shapes_dates_evidence_and_models_rejected(self):
        changes = [
            lambda d: d.update(extra=True),
            lambda d: d['fets'].update(unknown=obs(True)),
            lambda d: d['fets']['autonomia'].update(valor=1),
            lambda d: d['fets']['autonomia'].update(evidencies=['NO']),
            lambda d: d['fets']['autonomia'].pop('revisor'),
            lambda d: d.update(data_avaluacio='2026-09-16'),
            lambda d: d['evidencies'].append(deepcopy(d['evidencies'][0])),
            lambda d: d.update(models=[model(), model()]),
            lambda d: d.update(models=[dict(model(), procedencia='other')]),
        ]
        for change in changes:
            with self.subTest(change=change):
                data = fixture()
                change(data)
                with self.assertRaises(m08.InputError):
                    m08.evaluate(data)

    def test_determinism_and_no_network(self):
        data = fixture(facts={'models_integrats': True}, models=[model()])
        original = deepcopy(data)
        with patch('socket.socket', side_effect=AssertionError('No network')):
            self.assertEqual(m08.evaluate(data), m08.evaluate(data))
        self.assertEqual(data, original)

    def test_lock_detects_change_without_repairing_it(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            lock = json.loads((ROOT / 'motor_cedial/paquet-m08.lock.json').read_text(encoding='utf-8'))
            for path in [entry['ruta'] for entry in lock['fitxers']] + ['motor_cedial/paquet-m08.lock.json']:
                destination = root / path
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / path, destination)
            before = (root / 'motor_cedial/paquet-m08.lock.json').read_bytes()
            with (root / (m08.DESIGN + 'taules-decisio.json')).open('a') as changed:
                changed.write(' ')
            with self.assertRaises(m08.PackageError):
                m08.load_package(root)
            self.assertEqual((root / 'motor_cedial/paquet-m08.lock.json').read_bytes(), before)

    def test_a_package_file_checked_out_with_crlf_still_matches_the_lock(self):
        # T-028: com a la branca de l’equip, una còpia de Git amb CRLF a Windows no és un canvi del paquet.
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            lock = json.loads((ROOT / 'motor_cedial/paquet-m08.lock.json').read_text(encoding='utf-8'))
            for path in [entry['ruta'] for entry in lock['fitxers']] + ['motor_cedial/paquet-m08.lock.json']:
                destination = root / path
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / path, destination)
            table = root / (m08.DESIGN + 'taules-decisio.json')
            table.write_bytes(table.read_bytes().replace(b'\r\n', b'\n').replace(b'\n', b'\r\n'))
            self.assertEqual(m08.load_package(root)[0]['modul'], 'M08')
            table.write_bytes(table.read_bytes() + b' ')
            with self.assertRaises(m08.PackageError):
                m08.load_package(root)


if __name__ == '__main__':
    unittest.main()
