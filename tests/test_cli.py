"""La línia d’ordres escriu els tres fitxers i mostra l’empremta que demanen els mòduls següents.

Una entrada que no es pot avaluar es rebutja amb un missatge i el codi 2, sense traça de Python ni fitxers.
"""

import copy
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from motor_cedial.__main__ import MAX_NESTING, read_input
from motor_cedial.m05 import digest
from portal import expedient_demo

ROOT = Path(__file__).resolve().parents[1]
# Camps amb un valor d’un tipus que el contracte no admet. Sense el control de la línia d’ordres, cadascun feia
# fallar el mòdul amb un error de Python (el validador el fa servir abans de comprovar-ne el tipus).
MAL_TIPATS = [
    ('M01', ['fase'], []),
    ('M01', ['derivacions_inicials'], [[]]),
    ('M02', ['fets', 0, 'estat'], []),
    ('M03', ['fets', 0, 'estat'], []),
    ('M04', ['actors', 0, 'id'], []),
    ('M04', ['rols', 0, 'actor_id'], {}),
    ('M16', ['politica_conclusio', 'estat'], []),
    ('M17', ['decisio_institucional', 'estat'], []),
    ('M18', ['decisio_m17', 'estat'], []),
]
# Nombres que Python llegeix però que no són JSON vàlid o que el motor no pot conservar. Es posen en un camp
# de l’entrada M14 que el validador no mira: abans arribaven fins al càlcul de l’empremta, que fallava.
NO_FINITS = {
    'NaN': 'NaN',
    'Infinity': 'Infinity',
    '-Infinity': '-Infinity',
    '1e999': 'fora de rang',
    '-1e999': 'fora de rang',
}
NO_JSON = {
    'enter desmesurat': '{"schema_version": ' + '9' * 5000 + '}',
    'massa nivells': '[' * 100000 + ']' * 100000,
    'no és un objecte': '[1, 2]',
    'JSON tallat': '{"schema_version": ',
}


def fondaria(valor):
    """Nivells d’objectes i llistes niats d’un valor JSON."""
    if not isinstance(valor, (dict, list)):
        return 0
    return 1 + max(map(fondaria, valor.values() if isinstance(valor, dict) else valor), default=0)


def run(*args):
    return subprocess.run(
        [sys.executable, '-m', 'motor_cedial', *map(str, args)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding='utf-8',
        env={**os.environ, 'PYTHONUTF8': '1'},
    )


class CliTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Entrades vàlides dels 19 mòduls: les de l’expedient sintètic del portal.
        cls.entrades = {pas['modul']: pas['entrada'] for pas in expedient_demo.executa()}

    def test_writes_the_outputs_and_prints_the_result_fingerprint(self):
        with tempfile.TemporaryDirectory() as tmp:
            # L’entrada M05 que l’exemple M06 incorpora com a antecedent, amb l’empremta que en declara.
            m06_entry = json.loads((ROOT / 'exemples/M06/diagnostic-III.json').read_text(encoding='utf-8'))
            entrada = Path(tmp) / 'entrada-m05.json'
            entrada.write_text(json.dumps(m06_entry['entrada_m05'], ensure_ascii=False), encoding='utf-8')
            sortida = Path(tmp) / 'M05'
            result = run(entrada, '--modul', 'M05', '--sortida', sortida)
            self.assertEqual(result.returncode, 0, result.stderr)
            lines = result.stdout.splitlines()
            self.assertTrue(lines[0].endswith('Prototip no aprovat.'), lines[0])
            written = json.loads((sortida / 'resultat.json').read_text(encoding='utf-8'))
            # És l’empremta que una entrada M06 ha de declarar a «resultat_m05_sha256».
            self.assertEqual(lines[1], 'Empremta del resultat (sha256): ' + digest(written))
            self.assertEqual(
                sorted(path.name for path in sortida.iterdir()), ['entrada.json', 'informe.md', 'resultat.json']
            )
            self.assertEqual(
                json.loads((sortida / 'entrada.json').read_text(encoding='utf-8')), m06_entry['entrada_m05']
            )
            self.assertEqual(digest(written), m06_entry['resultat_m05_sha256'])

    def test_m19_writes_a_dictamen_or_an_orientation_instead_of_a_report(self):
        # T-028: la sortida de M19 es diu com a la branca de l’equip; la resta de mòduls escriuen informe.md.
        entrada = json.loads((ROOT / 'exemples/M19/baix-risc.json').read_text(encoding='utf-8'))
        consulta = copy.deepcopy(entrada)
        consulta['identitat']['tipus_peticio_comercial'] = 'consulta_inicial'
        # Tot dictamen favorable porta la condició de l’article 4: el cas de baix risc surt «condicionado».
        for dades, esperat, estat in [
            (entrada, 'dictamen.md', 'dictamen_favorable_condicionado'),
            (consulta, 'orientacio.md', 'orientacion_favorable'),
        ]:
            with self.subTest(fitxer=esperat), tempfile.TemporaryDirectory() as tmp:
                origen = Path(tmp) / 'entrada.json'
                origen.write_text(json.dumps(dades, ensure_ascii=False), encoding='utf-8')
                resultat = run(origen, '--modul', 'M19', '--sortida', Path(tmp) / 'sortida')
                self.assertEqual(resultat.returncode, 0, resultat.stderr)
                self.assertTrue(resultat.stdout.startswith(estat + ': ' + estat + ' / '), resultat.stdout)
                self.assertEqual(
                    sorted(f.name for f in (Path(tmp) / 'sortida').iterdir()),
                    sorted(['entrada.json', 'resultat.json', esperat]),
                )

    def test_refuses_an_existing_output_folder_and_invalid_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            existing = run(ROOT / 'exemples/M05/diagnostic-sintetic.json', '--sortida', tmp)
            self.assertEqual(existing.returncode, 2)
            self.assertIn('No s’ha completat l’avaluació', existing.stderr)
            self.assertEqual(list(Path(tmp).iterdir()), [])
            broken = Path(tmp) / 'entrada.json'
            broken.write_text('{"schema_version": "2.0", "schema_version": "2.0"}', encoding='utf-8')
            duplicated = run(broken, '--sortida', Path(tmp) / 'sortida')
            self.assertEqual(duplicated.returncode, 2)
            self.assertIn('Clau JSON duplicada', duplicated.stderr)
            self.assertFalse((Path(tmp) / 'sortida').exists())

    def assert_rejected(self, result, sortida):
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertTrue(result.stderr.startswith('No s’ha completat l’avaluació: '), result.stderr)
        self.assertEqual(len(result.stderr.splitlines()), 1, result.stderr)
        self.assertNotIn('Traceback', result.stderr)
        self.assertEqual(result.stdout, '')
        self.assertFalse(sortida.exists())

    def test_wrongly_typed_fields_are_rejected_without_a_traceback(self):
        entrades = self.entrades
        with tempfile.TemporaryDirectory() as tmp:
            for index, (modul, cami, valor) in enumerate(MAL_TIPATS):
                with self.subTest(modul=modul, camp=cami):
                    entrada = copy.deepcopy(entrades[modul])
                    node = entrada
                    for clau in cami[:-1]:
                        # Un índex sobre un diccionari tria la clau que ocupa aquella posició.
                        node = node[list(node)[clau] if isinstance(node, dict) and isinstance(clau, int) else clau]
                    self.assertIn(cami[-1], node)
                    node[cami[-1]] = valor
                    fitxer = Path(tmp) / ('entrada-%d.json' % index)
                    fitxer.write_text(json.dumps(entrada, ensure_ascii=False), encoding='utf-8')
                    sortida = Path(tmp) / ('sortida-%d' % index)
                    result = run(fitxer, '--modul', modul, '--sortida', sortida)
                    self.assert_rejected(result, sortida)
                    self.assertIn('no té el format que demana el contracte de ' + modul, result.stderr)
                    self.assertIn('TypeError', result.stderr)
                    # La mateixa entrada sense el canvi és vàlida: el rebuig ve del camp mal tipat.
                    fitxer.write_text(json.dumps(entrades[modul], ensure_ascii=False), encoding='utf-8')
                    self.assertEqual(run(fitxer, '--modul', modul, '--sortida', sortida).returncode, 0)

    def test_text_that_is_not_valid_json_is_rejected_without_a_traceback(self):
        with tempfile.TemporaryDirectory() as tmp:
            for index, (nom, text) in enumerate(NO_JSON.items()):
                with self.subTest(cas=nom):
                    fitxer = Path(tmp) / ('entrada-%d.json' % index)
                    fitxer.write_text(text, encoding='utf-8')
                    sortida = Path(tmp) / ('sortida-%d' % index)
                    self.assert_rejected(run(fitxer, '--modul', 'M14', '--sortida', sortida), sortida)

    def test_nesting_has_an_explicit_limit_and_brackets_inside_text_do_not_count(self):
        # El límit no depèn de la pila de l’intèrpret: és el mateix a la línia d’ordres i al navegador.
        with tempfile.TemporaryDirectory() as tmp:
            fitxer, sortida = Path(tmp) / 'entrada.json', Path(tmp) / 'sortida'
            for nivells, massa in [(MAX_NESTING + 1, True), (MAX_NESTING, False)]:
                with self.subTest(nivells=nivells):
                    fitxer.write_text('[' * nivells + ']' * nivells, encoding='utf-8')
                    result = run(fitxer, '--modul', 'M14', '--sortida', sortida)
                    self.assert_rejected(result, sortida)
                    self.assertEqual('massa nivells niats' in result.stderr, massa, result.stderr)
            # Claudàtors dins d’un text, amb cometes i barres inverses escapades: no són nivells.
            valor = {'a': '[' * 500 + '"' + '\\' + '{' * 500, 'b': ['\\"[' * 300, {'c': '}]' * 300}]}
            fitxer.write_text(json.dumps(valor), encoding='utf-8')
            self.assertEqual(read_input(fitxer), valor)
            # Cap entrada real no s’hi acosta.
            self.assertLess(max(map(fondaria, self.entrades.values())), MAX_NESTING // 5)

    def test_non_finite_numbers_are_rejected_when_the_entry_is_read(self):
        entrada = {**self.entrades['M14'], 'paquet_obligacions': {'estat': '@VALOR@'}}
        plantilla = json.dumps(entrada, ensure_ascii=False)
        with tempfile.TemporaryDirectory() as tmp:
            for index, (literal, missatge) in enumerate(NO_FINITS.items()):
                with self.subTest(valor=literal):
                    fitxer = Path(tmp) / ('entrada-%d.json' % index)
                    fitxer.write_text(plantilla.replace('"@VALOR@"', literal), encoding='utf-8')
                    sortida = Path(tmp) / ('sortida-%d' % index)
                    result = run(fitxer, '--modul', 'M14', '--sortida', sortida)
                    self.assert_rejected(result, sortida)
                    self.assertIn(missatge, result.stderr)

    def test_the_debug_option_keeps_the_python_traceback(self):
        entrada = copy.deepcopy(self.entrades['M04'])
        entrada['actors'][0]['id'] = []
        with tempfile.TemporaryDirectory() as tmp:
            fitxer = Path(tmp) / 'entrada.json'
            fitxer.write_text(json.dumps(entrada, ensure_ascii=False), encoding='utf-8')
            result = run(fitxer, '--modul', 'M04', '--sortida', Path(tmp) / 'sortida', '--depura')
            self.assertEqual(result.returncode, 1)
            self.assertIn('Traceback', result.stderr)
            self.assertIn('TypeError', result.stderr)
            self.assertFalse((Path(tmp) / 'sortida').exists())


if __name__ == '__main__':
    unittest.main()
