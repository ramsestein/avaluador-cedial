"""L’inventari de components (scripts/sbom.py) diu què porta l’aplicació, què són només eines i fins on arriba.

Es genera a partir de dos fitxers: portal/pyodide.lock.json (l’únic component de tercers que es distribueix) i
requirements-dev.txt (les eines, que no es despleguen). Aquí es genera amb fitxers de prova, i es comprova el
document, cada component i l’ordre «--comprova», que és el que fa servir la porta de qualitat.
"""

import contextlib
import io
import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scripts import sbom

ROOT = Path(__file__).resolve().parents[1]
LOCK = {
    'versio': '9.8.7',
    'python': '3.14.2',
    'llicencia': 'MPL-2.0',
    'origen': 'https://github.com/pyodide/pyodide/releases/download/9.8.7/pyodide-core-9.8.7.tar.bz2',
    'sha256': 'c' * 64,
    'fitxers': [{'ruta': 'pyodide.mjs'}, {'ruta': 'pyodide.asm.wasm'}, {'ruta': 'python_stdlib.zip'}],
}
# Com els escriu pip-compile: un paquet per bloc, amb les empremtes de totes les seves distribucions.
FIXADES = (
    'zeta-eina==2.0.1 \\\n'
    '    --hash=sha256:' + 'a' * 64 + ' \\\n'
    '    --hash=sha256:' + 'b' * 64 + '\n'
    '    # via altra-eina\n'
    'Altra_Eina==1.4 ; python_version < "3.11" \\\n'
    '    --hash=sha256:' + 'd' * 64 + '\n'
    'sense-empremta==0.1\n'
)


class InventariTests(unittest.TestCase):
    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.arrel = Path(carpeta.name)
        self.lock = self.arrel / 'portal/pyodide.lock.json'
        self.fixades = self.arrel / 'requirements-dev.txt'
        self.desti = self.arrel / 'docs/generada/sbom.json'
        self.lock.parent.mkdir()
        self.lock.write_text(json.dumps(LOCK), encoding='utf-8')
        self.fixades.write_text(FIXADES, encoding='utf-8')
        for nom, valor in [
            ('ROOT', self.arrel),
            ('PYODIDE', self.lock),
            ('EINES', self.fixades),
            ('DESTI', self.desti),
        ]:
            pegat = mock.patch.object(sbom, nom, valor)
            pegat.start()
            self.addCleanup(pegat.stop)

    def document(self):
        return json.loads(sbom.genera())

    def executa(self, *arguments):
        sortida = io.StringIO()
        with contextlib.redirect_stdout(sortida):
            codi = sbom.main(list(arguments))
        return codi, sortida.getvalue()

    def test_the_document_is_cyclonedx_and_always_the_same(self):
        text = sbom.genera()
        document = json.loads(text)
        self.assertEqual(
            {clau: document[clau] for clau in ['bomFormat', 'specVersion', 'version']},
            {'bomFormat': 'CycloneDX', 'specVersion': '1.5', 'version': 1},
        )
        self.assertEqual(
            document['metadata']['component'],
            {'type': 'application', 'bom-ref': 'avaluador-cedial', 'name': 'avaluador-cedial'},
        )
        # Ni data ni número de sèrie: només canvia si canvia algun dels fitxers de què surt.
        self.assertEqual(set(document), {'bomFormat', 'specVersion', 'version', 'metadata', 'components'})
        self.assertNotIn('timestamp', document['metadata'])
        self.assertEqual(sbom.genera(), text)
        self.assertTrue(text.endswith('}\n'))
        referencies = [component['bom-ref'] for component in document['components']]
        self.assertEqual(len(referencies), len(set(referencies)))
        self.assertEqual(len(referencies), 4)

    def test_the_interpreter_of_the_browser_is_the_one_the_lock_fixes(self):
        pyodide = self.document()['components'][0]
        self.assertEqual(
            {clau: pyodide[clau] for clau in ['type', 'bom-ref', 'name', 'version', 'scope']},
            {
                'type': 'framework',
                'bom-ref': 'pyodide@9.8.7',
                'name': 'pyodide',
                'version': '9.8.7',
                'scope': 'required',
            },
        )
        self.assertEqual(pyodide['licenses'], [{'license': {'id': 'MPL-2.0'}}])
        self.assertEqual(pyodide['hashes'], [{'alg': 'SHA-256', 'content': 'c' * 64}])
        self.assertEqual(pyodide['externalReferences'], [{'type': 'distribution', 'url': LOCK['origen']}])
        self.assertIn('Python 3.14.2', pyodide['description'])
        self.assertIn('3 fitxers', pyodide['description'])

    def test_every_pinned_tool_is_listed_as_not_deployed(self):
        eines = self.document()['components'][1:]
        # Pel nom en minúscules i en ordre, perquè el document no depengui de l’ordre del fitxer.
        self.assertEqual([eina['name'] for eina in eines], ['altra_eina', 'sense-empremta', 'zeta-eina'])
        self.assertEqual([eina['version'] for eina in eines], ['1.4', '0.1', '2.0.1'])
        for eina in eines:
            with self.subTest(eina=eina['name']):
                self.assertEqual((eina['type'], eina['scope']), ('library', 'excluded'))
                self.assertEqual(eina['purl'], f'pkg:pypi/{eina["name"]}@{eina["version"]}')
                self.assertEqual(eina['bom-ref'], eina['purl'])
        # De cada eina, la primera empremta que hi té fixada; cap, si el fitxer no en porta.
        self.assertEqual(eines[2]['hashes'], [{'alg': 'SHA-256', 'content': 'a' * 64}])
        self.assertEqual(eines[0]['hashes'], [{'alg': 'SHA-256', 'content': 'd' * 64}])
        self.assertNotIn('hashes', eines[1])

    def test_without_pinned_tools_only_the_interpreter_is_listed(self):
        self.fixades.unlink()
        self.assertEqual([component['name'] for component in self.document()['components']], ['pyodide'])

    def test_the_document_says_how_far_it_reaches(self):
        # H-23: l’inventari declara què inclou i què no, perquè ningú no el prengui per complet.
        propietats = {propietat['name']: propietat['value'] for propietat in self.document()['metadata']['properties']}
        self.assertIn('cap paquet de tercers', propietats['cedial:execucio'])
        self.assertIn('excluded', propietats['cedial:eines'])
        abast, fora = propietats['cedial:abast'], propietats['cedial:no_inclou']
        # De cada eina només s’hi anota una empremta; totes són al fitxer que les fixa.
        for text in ['Pyodide', 'requirements-dev.txt', 'una sola empremta']:
            self.assertIn(text, abast)
        # El que construeix i executa l’aplicació i no és en aquest inventari.
        for text in ['Python', 'Node', 'railpack.json', 'accions del CI', 'sistema operatiu']:
            self.assertIn(text, fora)

    def test_checking_tells_whether_the_stored_inventory_is_current_and_writes_nothing(self):
        # Sense inventari desat no és vigent, i comprovar-ho no l’escriu.
        self.assertEqual(self.executa('--comprova')[0], 1)
        self.assertFalse(self.desti.exists())
        codi, text = self.executa()
        self.assertEqual((codi, text), (0, 'docs/generada/sbom.json: 4 components\n'))
        self.assertEqual(self.desti.read_bytes(), sbom.genera().encode('utf-8'))
        self.assertEqual(self.executa('--comprova'), (0, 'L’inventari de components és vigent.\n'))
        # Canvia una eina: l’inventari desat deixa de ser vigent, i comprovar-ho no el toca.
        desat = self.desti.read_bytes()
        self.fixades.write_text(FIXADES.replace('zeta-eina==2.0.1', 'zeta-eina==2.0.2'), encoding='utf-8')
        codi, text = self.executa('--comprova')
        self.assertEqual(codi, 1)
        self.assertIn('no és vigent', text)
        self.assertEqual(self.desti.read_bytes(), desat)


class InventariDelProjecteTests(unittest.TestCase):
    def test_the_inventory_of_the_project_lists_the_interpreter_and_every_pinned_tool(self):
        components = json.loads(sbom.genera())['components']
        lock = json.loads((ROOT / 'portal/pyodide.lock.json').read_text(encoding='utf-8'))
        fixades = re.findall(r'^([A-Za-z0-9_.-]+)==', (ROOT / 'requirements-dev.txt').read_text(encoding='utf-8'), re.M)
        self.assertEqual(components[0]['bom-ref'], 'pyodide@' + lock['versio'])
        self.assertEqual([component['name'] for component in components[1:]], sorted(nom.lower() for nom in fixades))
        self.assertGreater(len(fixades), 0)
        # Cada eina fixada porta empremta: s’instal·len amb --require-hashes.
        self.assertTrue(all(len(component['hashes'][0]['content']) == 64 for component in components[1:]))


if __name__ == '__main__':
    unittest.main()
