"""El formulari recull el software comercial com a la branca de l’equip, amb la integració web de main (T-030).

Node obre `formulari/index.html` amb el DOM mínim, hi fa el que faria la persona sol·licitant i llegeix el que el
formulari lliuraria: el que descarrega i el que el lloc posa a la carpeta `formulari/`
(`CEDIAL_FORMULARI_CONTRACT.data`). Després el torna a carregar, com quan s’obre l’expedient desat.
"""

import unittest

from tests.formulari_al_dom import FORM, ROOT, escriu, obre, ordre, tria

COMERCIAL = [
    tria('tipus_software', 'software_comercialitzat_codi_obert'),
    escriu('tipus_peticio_comercial', 'avaluacio_solucio_comercial_previa_desplegament'),
    escriu('solucio', 'Programari sintètic de prova'),
    escriu('versio', '2.1'),
    escriu('nom_fabricant', 'Fabricant sintètic'),
    tria('ambit_principal_utilitzacio', 'assistencia'),
    tria('annex_i_ai_act', 'false'),
    tria('annex_iii_ai_act', 'true'),
    escriu('identificador_producte_annex_iii', 'ID-SINTETIC-1'),
    *ordre('recarrega'),
]


class FormulariComercialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (resultat,), cls.informe = obre(COMERCIAL)
        cls.recarregat = resultat.get('ok') or {}
        cls.lliurat = cls.recarregat.get('lliurat') or {}

    def test_the_page_runs_without_errors_in_the_minimal_dom(self):
        self.assertEqual(
            {clau: self.informe[clau] for clau in ('errors', 'mancances')}, {'errors': [], 'mancances': []}
        )

    def test_the_commercial_route_is_exported_with_the_team_field_names(self):
        identitat = self.lliurat['identitat']
        self.assertEqual(identitat['tipus_software'], 'software_comercialitzat_codi_obert')
        self.assertEqual(identitat['tipus_peticio_comercial'], 'avaluacio_solucio_comercial_previa_desplegament')
        self.assertEqual(
            (identitat['solucio'], identitat['versio'], identitat['nom_fabricant']),
            ('Programari sintètic de prova', '2.1', 'Fabricant sintètic'),
        )
        self.assertIs(identitat['annex_i_ai_act'], False)
        self.assertIs(identitat['annex_iii_ai_act'], True)
        self.assertRegex(identitat['expedient'], r'^F-[A-Z0-9]{6}$')
        self.assertEqual(self.lliurat['annex_iii']['identificador_producte'], 'ID-SINTETIC-1')
        for clau in ['contactes_empresa', 'agents_economics', 'documents', 'mes_informacio_software']:
            self.assertIn(clau, self.lliurat)
        # La via comercial no exporta les preguntes de la via reguladora (M05–M13).
        self.assertEqual(self.lliurat['respostes'], {})

    def test_what_the_site_saves_comes_back_when_the_expedient_is_reopened(self):
        self.assertEqual(self.recarregat['noAplicades'], [])

        def sense_hora(valor):
            return {clau: v for clau, v in valor.items() if clau != 'creat_localment'}

        self.assertEqual(sense_hora(self.recarregat['dades']), sense_hora(self.lliurat))

    def test_the_page_asks_for_no_font_and_nothing_outside_the_site_and_keeps_the_identity_bar(self):
        pagina = (ROOT / FORM).read_text(encoding='utf-8')
        self.assertNotIn('@font-face', pagina)
        self.assertNotIn('assets/', pagina)
        self.assertIn('<div class="clinic-barra" id="clinic-barra">', pagina)
        self.assertIn('<link rel="stylesheet" href="../marca/clinic.css">', pagina)
        self.assertIn('<a href="../index.html">← Portal de l’Avaluador CEDIAL</a>', pagina)


if __name__ == '__main__':
    unittest.main()
