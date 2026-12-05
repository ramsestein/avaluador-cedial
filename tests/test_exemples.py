"""Els exemples documentats s’han de poder executar i les sortides publicades han de coincidir amb el motor."""
import re
import unittest

from actualitza_exemples import ROOT, SORTIDES, engine_examples, evaluate_module, expected_outputs, read_json

FIX = 'Executa `python tests/actualitza_exemples.py` i revisa el diff abans de confirmar-lo.'


class ExemplesTests(unittest.TestCase):
    def test_every_example_runs(self):
        examples = list(engine_examples())
        self.assertGreater(len(examples), 15)
        for rel, modul in examples:
            with self.subTest(exemple=rel):
                try:
                    evaluate_module(modul, read_json(rel))
                except ValueError as exc:  # InputError o PackageError: p. ex. empremta antiga
                    self.fail(rel + ': ' + str(exc) + ' ' + FIX)

    def test_every_published_output_is_mapped(self):
        folders = {path.parent.relative_to(ROOT).as_posix() for path in (ROOT / 'sortides').glob('M*/*/resultat.json')}
        self.assertEqual(folders, set(SORTIDES))

    def test_published_outputs_match_engine(self):
        for case in SORTIDES:
            for name, text in expected_outputs(case).items():
                with self.subTest(sortida=case + '/' + name):
                    current = (ROOT / case / name).read_text(encoding='utf-8')
                    self.assertTrue(current == text, 'Sortida desactualitzada: ' + case + '/' + name + '. ' + FIX)

    def test_outputs_do_not_embed_machine_paths(self):
        pattern = re.compile(r'/Users/|/home/|\b[A-Za-z]:\\')
        for path in (ROOT / 'sortides').glob('M*/*/*'):
            with self.subTest(fitxer=path.relative_to(ROOT).as_posix()):
                self.assertIsNone(pattern.search(path.read_text(encoding='utf-8')))


if __name__ == '__main__':
    unittest.main()
