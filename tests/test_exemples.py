"""Els exemples documentats s’han de poder executar i les sortides publicades han de coincidir amb el motor."""

import contextlib
import io
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import actualitza_exemples
from actualitza_exemples import (
    ROOT,
    SORTIDES,
    engine_examples,
    evaluate_module,
    expected_outputs,
    read_json,
    real_changes,
)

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


class RegeneradorTests(unittest.TestCase):
    """L’script que regenera les sortides no pot donar per bo un canvi de resultat sense que algú ho demani."""

    def test_only_fingerprints_are_not_a_result_change(self):
        a, b = 'a' * 64, 'b' * 64
        old = {
            'estat': 'resolt',
            'traca': [{'regla': 'R1'}],
            'reproduccio': {'motor_sha256': a},
            'resultat_m05_sha256': a,
        }
        text = json.dumps
        only_hashes = {**old, 'reproduccio': {'motor_sha256': b}, 'resultat_m05_sha256': b}
        self.assertEqual(real_changes('resultat.json', text(old), text(only_hashes)), [])
        self.assertEqual(
            real_changes('resultat.json', text(old), text({**only_hashes, 'estat': 'pendent_informacio'})), ['estat']
        )
        self.assertEqual(
            real_changes('resultat.json', text(old), text({**old, 'traca': [{'regla': 'R2'}]})), ['traca[0].regla']
        )
        self.assertEqual(real_changes('resultat.json', text(old), text({**old, 'traca': []})), ['traca'])
        self.assertEqual(real_changes('resultat.json', text(old), text({**old, 'nou': 1})), ['nou (nou)'])
        self.assertEqual(real_changes('resultat.json', text({**old, 'vell': 1}), text(old)), ['vell (eliminat)'])
        # Una empremta substituïda per un altre text, o un cert per un 1, no són canvis d’empremta.
        self.assertEqual(
            real_changes('resultat.json', text(old), text({**old, 'resultat_m05_sha256': 'pendent'})),
            ['resultat_m05_sha256'],
        )
        self.assertEqual(real_changes('resultat.json', text({'x': True}), text({'x': 1})), ['x'])
        informe = '- Estat: **resolt**\n- Motor: `%s`.\n'
        self.assertEqual(real_changes('informe.md', informe % a, informe % b), [])
        self.assertEqual(
            real_changes('informe.md', informe % a, (informe % b).replace('resolt', 'pendent_informacio')),
            ['-- Estat: **resolt**', '+- Estat: **pendent_informacio**'],
        )

    def run_script(self, root, *arguments):
        output = io.StringIO()
        with patch.object(actualitza_exemples, 'ROOT', root), contextlib.redirect_stdout(output):
            code = actualitza_exemples.main(list(arguments))
        return code, output.getvalue()

    def test_a_result_change_is_written_only_when_accepted(self):
        case = 'sortides/M07/demo-ordinaria-IIa-v0.2.0'
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for folder in ['exemples', 'sortides']:
                shutil.copytree(ROOT / folder, root / folder)
            target = root / case / 'resultat.json'
            engine = target.read_text(encoding='utf-8')
            # Res a fer: la còpia coincideix amb el motor.
            self.assertEqual(self.run_script(root), (0, ''))
            # Només una empremta antiga: es regenera sense demanar res.
            stale = json.loads(engine)
            stale['reproduccio']['motor_sha256'] = '0' * 64
            target.write_text(json.dumps(stale), encoding='utf-8')
            code, said = self.run_script(root)
            self.assertEqual((code, target.read_text(encoding='utf-8')), (0, engine), said)
            self.assertIn('sortida regenerada: ' + case + '/resultat.json', said)
            # El motor dona ara un altre resultat que el publicat: s’atura, diu on i no escriu res.
            different = json.loads(engine)
            different['avaluacio_tercers_requerida'] = False
            different['reproduccio']['motor_sha256'] = '0' * 64
            published = json.dumps(different)
            target.write_text(published, encoding='utf-8')
            code, said = self.run_script(root)
            self.assertEqual((code, target.read_text(encoding='utf-8')), (1, published), said)
            self.assertIn(case + '/resultat.json', said)
            self.assertIn('avaluacio_tercers_requerida', said)
            self.assertNotIn('motor_sha256', said)
            self.assertIn('--accepta-canvis', said)
            # Acceptat expressament, s’escriu i es continua dient què ha canviat.
            code, said = self.run_script(root, '--accepta-canvis')
            self.assertEqual((code, target.read_text(encoding='utf-8')), (0, engine), said)
            self.assertIn('AMB CANVI DE RESULTAT: ' + case + '/resultat.json', said)


if __name__ == '__main__':
    unittest.main()
