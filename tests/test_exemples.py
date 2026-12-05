"""Els exemples documentats s’han de poder executar i les sortides publicades han de coincidir amb el motor."""
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from actualitza_exemples import ROOT, SORTIDES, engine_examples, evaluate_module, expected_outputs, read_json

FIX = 'Executa `python tests/actualitza_exemples.py` i revisa el diff abans de confirmar-lo.'


def published_files(root=ROOT):
    """Fitxers de `sortides/` que formen part del repositori: els que Git segueix.

    Les ordres d’exemple dels README i del pipeline escriuen proves locals a `sortides/MXX/…`. No són sortides
    publicades i no han de fer fallar la bateria. Sense Git (una còpia descarregada) no es poden distingir, i es
    miren tots els fitxers de la carpeta.
    """
    present = sorted(path.relative_to(root).as_posix() for path in (root / 'sortides').glob('M*/*/*') if path.is_file())
    try:
        listed = subprocess.run(['git', 'ls-files', '-z', '--', 'sortides'], cwd=root, capture_output=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return present
    tracked = set(listed.stdout.decode('utf-8').split(chr(0)))
    return [rel for rel in present if rel in tracked] or present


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
        folders = {rel.rsplit('/', 1)[0] for rel in published_files() if rel.endswith('/resultat.json')}
        self.assertEqual(folders, set(SORTIDES))

    @unittest.skipUnless(shutil.which('git'), 'cal Git per distingir les sortides publicades de les proves locals')
    def test_local_runs_are_not_published_outputs(self):
        # Les ordres d’exemple escriuen a `sortides/MXX/…`: una prova local no és una sortida publicada.
        publicada, local = 'sortides/M05/demo/resultat.json', 'sortides/M05/nova-prova/resultat.json'
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for rel in [publicada, local]:
                (root / rel).parent.mkdir(parents=True)
                (root / rel).write_text('{}', encoding='utf-8')
            # Fora d’un repositori no es poden distingir: es miren totes.
            self.assertEqual(published_files(root), [publicada, local])
            for command in [['git', 'init', '-q'], ['git', 'add', '--', publicada]]:
                subprocess.run(command, cwd=root, capture_output=True, check=True)
            self.assertEqual(published_files(root), [publicada])

    def test_published_outputs_match_engine(self):
        for case in SORTIDES:
            for name, text in expected_outputs(case).items():
                with self.subTest(sortida=case + '/' + name):
                    current = (ROOT / case / name).read_text(encoding='utf-8')
                    self.assertTrue(current == text, 'Sortida desactualitzada: ' + case + '/' + name + '. ' + FIX)

    def test_outputs_do_not_embed_machine_paths(self):
        pattern = re.compile(r'/Users/|/home/|\b[A-Za-z]:\\')
        published = published_files()
        self.assertGreaterEqual(len(published), 3 * len(SORTIDES))
        for rel in published:
            with self.subTest(fitxer=rel):
                self.assertIsNone(pattern.search((ROOT / rel).read_text(encoding='utf-8')))


if __name__ == '__main__':
    unittest.main()
