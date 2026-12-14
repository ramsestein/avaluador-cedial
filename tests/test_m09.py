from copy import deepcopy
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from motor_cedial import m08, m09

ROOT = Path(__file__).resolve().parents[1]


def obs(value):
    return {
        'valor': value,
        'estat': 'verificat',
        'evidencies': ['E-SINTETICA'],
        'revisor': 'REVISOR FICTICI',
        'data_revisio': '2026-09-19',
        'justificacio': 'Hipòtesi sintètica de prova.',
    }


def m08_entry(**facts):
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
    values.update(facts)
    return {
        'schema_version': 'M08-1.0',
        'expedient': 'M09-SINTETIC',
        'data_avaluacio': '2026-09-19',
        'unitat': {
            'id': 'M09-UNITAT',
            'solucio': 'Solució de prova',
            'versio': '0.1.0',
            'funcio': 'Funció sintètica',
            'finalitat': 'Prova tècnica',
            'context_us': 'Local',
        },
        'evidencies': [{'id': 'E-SINTETICA', 'referencia': 'Document fictici', 'localitzador': 'Secció 1'}],
        'fets': {key: obs(value) for key, value in values.items()},
        'models': [],
    }


def entry(m08_facts=None, facts=None):
    upstream = m08_entry(**(m08_facts or {}))
    values = {name: False for name in m09.FACTS}
    values.update({'mateixa_unitat': True, 'actors_i_territori_revisats': True, 'desplegador_ue': True})
    values.update(facts or {})
    return {
        'schema_version': 'M09-1.0',
        'expedient': upstream['expedient'],
        'data_avaluacio': '2026-09-19',
        'unitat': deepcopy(upstream['unitat']),
        'entrada_m08': upstream,
        'resultat_m08_sha256': m08.digest(m08.evaluate(upstream)),
        'evidencies': deepcopy(upstream['evidencies']),
        'fets': {key: obs(value) for key, value in values.items()},
    }


class M09Tests(unittest.TestCase):
    def test_scope_and_no_territorial_connection(self):
        result = m09.evaluate(entry())
        self.assertEqual((result['estat'], result['ambit_ia']), ('resolt', 'dins_ambit'))
        data = entry(facts={'desplegador_ue': False})
        self.assertEqual(
            (m09.evaluate(data)['estat'], m09.evaluate(data)['ambit_ia']), ('resolt', 'fora_ambit_territorial')
        )

    def test_exclusions_are_limited_and_personal_is_partial(self):
        military = m09.evaluate(entry(facts={'finalitat_exclusiva_militar_defensa_seguretat': True}))
        self.assertEqual((military['estat'], military['ambit_ia']), ('resolt', 'exclusio_militar_defensa_seguretat'))
        research = m09.evaluate(entry(facts={'recerca_desenvolupament_premercat': True}))
        self.assertEqual((research['estat'], research['ambit_ia']), ('resolt', 'exclusio_recerca_premercat'))
        personal = m09.evaluate(entry(facts={'desplegador_persona_activitat_personal_no_professional': True}))
        self.assertEqual(personal['ambit_ia'], 'dins_ambit')
        self.assertIn('art_2_10', {item['id'] for item in personal['exclusions_justificades']})

    def test_science_and_third_country_exclusions(self):
        science = m09.evaluate(entry(facts={'recerca_cientifica_exclusiva': True}))
        self.assertEqual(science['ambit_ia'], 'exclusio_recerca_cientifica')
        third = m09.evaluate(entry(facts={'cooperacio_tercer_pais': True, 'garanties_drets_fonamentals': True}))
        self.assertEqual(third['ambit_ia'], 'exclusio_cooperacio_tercer_pais')

    def test_upstream_non_ai_pending_and_conflict_are_not_scope_conclusions(self):
        non_ai = entry(m08_facts={'inferencia': False, 'tecnica': 'regles_manuals_només'})
        self.assertEqual(
            (m09.evaluate(non_ai)['estat'], m09.evaluate(non_ai)['ambit_ia']),
            ('no_aplicable', 'no_aplicable_no_sistema_ia'),
        )
        pending = entry()
        pending['entrada_m08']['fets']['inferencia'] = {'valor': None, 'estat': 'desconegut'}
        pending['resultat_m08_sha256'] = m08.digest(m08.evaluate(pending['entrada_m08']))
        self.assertEqual(m09.evaluate(pending)['estat'], 'pendent_informacio')
        conflict = entry(
            facts={'finalitat_exclusiva_militar_defensa_seguretat': True, 'finalitat_mixta_o_no_exclosa': True}
        )
        self.assertEqual(m09.evaluate(conflict)['estat'], 'revisio_experta')

    def test_real_world_testing_and_missing_material_facts_are_safe(self):
        data = entry(facts={'recerca_desenvolupament_premercat': True, 'prova_condicions_reals': True})
        self.assertEqual(m09.evaluate(data)['estat'], 'revisio_experta')
        for field in ['mateixa_unitat', 'actors_i_territori_revisats', 'desplegador_ue']:
            data = entry()
            data['fets'][field] = {'valor': None, 'estat': 'desconegut'}
            self.assertEqual(m09.evaluate(data)['estat'], 'pendent_informacio')

    def test_input_determinism_and_lock(self):
        data = entry()
        original = deepcopy(data)
        with patch('socket.socket', side_effect=AssertionError('Sense xarxa')):
            self.assertEqual(m09.evaluate(data), m09.evaluate(data))
        self.assertEqual(data, original)
        for change in [
            lambda d: d.update(extra=True),
            lambda d: d['fets'].update(extra=obs(True)),
            lambda d: d['fets']['desplegador_ue'].update(valor=1),
            lambda d: d['fets']['desplegador_ue'].update(evidencies=['NO']),
            lambda d: d.update(resultat_m08_sha256='0' * 64),
        ]:
            invalid = entry()
            change(invalid)
            with self.assertRaises(m09.InputError):
                m09.evaluate(invalid)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            lock = json.loads((ROOT / 'motor_cedial/paquet-m09.lock.json').read_text(encoding='utf-8'))
            for path in [row['ruta'] for row in lock['fitxers']] + ['motor_cedial/paquet-m09.lock.json']:
                destination = root / path
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / path, destination)
            before = (root / 'motor_cedial/paquet-m09.lock.json').read_bytes()
            with (root / (m09.DESIGN + 'taules-decisio.json')).open('a') as changed:
                changed.write(' ')
            with self.assertRaises(m09.PackageError):
                m09.load_package(root)
            self.assertEqual((root / 'motor_cedial/paquet-m09.lock.json').read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
