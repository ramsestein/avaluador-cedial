"""Les guies i els documents del projecte diuen el mateix que el codi sobre M19 (T-034, P-006).

Les guies del producte expliquen M19, els seus estats, el dictamen preparat i la firma interna, i no diuen que
l’aplicació no prepari dictàmens. Els documents que compten els fitxers, les carpetes o els mòduls de l’expedient
en donen els de `portal/serveix.py`.
"""

import re
import unittest
from pathlib import Path

from portal import serveix

ROOT = Path(__file__).resolve().parents[1]
GUIES = ['README.md', 'GUIA-VALIDACIO.md', 'MANUAL-CEDIAL.md', 'motor/README.md', 'portal/README.md']
# Els estats de sortida de M19 (disseny/M19-revisio-comercial-ia/README.md, «Estats canònics de sortida»).
ESTATS_M19 = [
    'dictamen_favorable',
    'dictamen_favorable_condicionado',
    'orientacion_favorable',
    'pendiente_subsanacion',
    'revision_manual',
    'fuera_de_ambito',
]
# «No emet dictàmens» sense «aprovats»: M19 en prepara, d’esborrany, i la guia no ho pot negar.
NEGA_DICTAMENS = re.compile(
    r'\bno (?:emet|prepara|genera) (?:cap )?(?:dictamen|dictàmens)\b(?! aprovats?)', re.IGNORECASE
)
# Els documents del projecte que compten els fitxers, les carpetes o els mòduls de l’expedient.
DOCUMENTS = [
    'docs/specs/modelo_datos.md',
    'docs/specs/arquitectura.md',
    'docs/specs/api/README.md',
    'docs/specs/api/openapi.yaml',
    'docs/generada/api.md',
    'docs/generada/modelo_datos.md',
    'docs/generada/manual_operacion.md',
    'docs/generada/runbooks/disco_o_volumen_lleno.md',
    'docs/generada/despliegue.md',
    'docs/generada/evidencia_staging.md',
]
# La cadena (M00–M18) i l’expedient sintètic continuen sent 19 mòduls: els documents ho poden dir així, amb
# «de la cadena». El que compta l’expedient sencer, o el que s’avalua a la prova completa, ja en compta 20.
COMPTES_VELLS = re.compile(
    r'\b79 ficheros|\b21 carpetas|exigeix-moduls 19\b|\b19 de 19 módulos\b(?! de la cadena)'
    r'|\b19 módulos\b(?! de la cadena)|× 19\b'
)


def text(ruta):
    return (ROOT / ruta).read_text(encoding='utf-8')


class GuiesM19Tests(unittest.TestCase):
    def test_the_product_guides_name_m19_and_its_internal_signature_and_do_not_deny_its_dictamen(self):
        for guia in GUIES:
            with self.subTest(guia=guia):
                contingut = text(guia)
                self.assertIn('M19', contingut)
                self.assertIn('firma interna', contingut)
                self.assertIn('no és una firma electrònica qualificada', contingut)
                self.assertIsNone(NEGA_DICTAMENS.search(contingut))

    def test_the_manual_gives_the_states_of_m19_its_documents_and_how_to_sign_it(self):
        manual = text('MANUAL-CEDIAL.md')
        for estat in ESTATS_M19:
            with self.subTest(estat=estat):
                self.assertIn('`%s`' % estat, manual)
        for fragment in (
            '--signar-m19',
            '--nom-signant',
            '--carrec-signant',
            '--data-firma',
            '--firma',
            '`dictamen.md`',
            '`orientacio.md`',
            '`dictamen-signat.md`',
            '`signatura.json`',
            '«Avalua M19»',
            '«Signa el dictamen»',
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, manual)

    def test_the_guides_of_the_folders_list_what_the_m19_folder_keeps(self):
        self.assertEqual(serveix.MODULS[-1], 'M19')
        for guia in ['GUIA-VALIDACIO.md', 'motor/README.md', 'portal/README.md']:
            contingut = text(guia)
            for fitxer in serveix.CARPETES['M19']:
                with self.subTest(guia=guia, fitxer=fitxer):
                    self.assertIn('`%s`' % fitxer, contingut)

    def test_the_project_documents_count_the_files_folders_and_modules_of_the_expedient(self):
        fitxers = sum(len(noms) for noms in serveix.CARPETES.values())
        self.assertEqual((fitxers, len(serveix.CARPETES), len(serveix.MODULS)), (87, 22, 20))
        for document in DOCUMENTS:
            with self.subTest(document=document):
                self.assertIsNone(COMPTES_VELLS.search(text(document)))
        for document in ['docs/specs/modelo_datos.md', 'docs/generada/modelo_datos.md', 'docs/generada/api.md']:
            with self.subTest(document=document):
                self.assertIn('22 carpetas y, como máximo, 87 ficheros', text(document))


if __name__ == '__main__':
    unittest.main()
