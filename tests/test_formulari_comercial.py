"""El formulari recull el software comercial com a la branca de l’equip, amb la integració web de main (T-030).

Node obre `formulari/index.html` amb el DOM mínim (`tests/dom_minim.js`), hi fa el que faria la persona
sol·licitant i llegeix el que el formulari lliuraria: el que descarrega i el que el lloc posa a la carpeta
`formulari/` (`CEDIAL_FORMULARI_CONTRACT.data`). Després el torna a carregar, com quan s’obre l’expedient desat.
"""

import html
import json
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORM = 'formulari/index.html'
DOM = ROOT / 'tests' / 'dom_minim.js'

# Només per a la prova: dos botons que escriuen a la pàgina el que el formulari lliura, abans i després de tornar-lo
# a carregar amb el que havia lliurat.
SONDA = '''
<button type="button" id="prova-lliura">Lliura</button><pre id="prova-sortida"></pre>
<button type="button" id="prova-recarrega">Recarrega</button><pre id="prova-recarregat"></pre>
<script>
  const contracte = window.CEDIAL_FORMULARI_CONTRACT;
  document.getElementById('prova-lliura').addEventListener('click', () => {
    document.getElementById('prova-sortida').textContent = JSON.stringify(contracte.data());
  });
  document.getElementById('prova-recarrega').addEventListener('click', () => {
    const lliurat = JSON.parse(document.getElementById('prova-sortida').textContent);
    const noAplicades = contracte.load(lliurat);
    document.getElementById('prova-recarregat').textContent = JSON.stringify({noAplicades, dades: contracte.data()});
  });
</script>
'''

COMERCIAL = [
    {'escriu': '[name="tipus_software"][value="software_comercialitzat_codi_obert"]'},
    {'escriu': '[name="tipus_peticio_comercial"]', 'valor': 'avaluacio_solucio_comercial_previa_desplegament'},
    {'escriu': '[name="solucio"]', 'valor': 'Programari sintètic de prova'},
    {'escriu': '[name="versio"]', 'valor': '2.1'},
    {'escriu': '[name="nom_fabricant"]', 'valor': 'Fabricant sintètic'},
    {'escriu': '[name="ambit_principal_utilitzacio"][value="assistencia"]'},
    {'escriu': '[name="annex_i_ai_act"][value="false"]'},
    {'escriu': '[name="annex_iii_ai_act"][value="true"]'},
    {'escriu': '[name="identificador_producte_annex_iii"]', 'valor': 'ID-SINTETIC-1'},
    {'clic': '#prova-lliura'},
    {'clic': '#prova-recarrega'},
]


def obre(accions):
    """La pàgina amb la sonda, després de les accions: (lliurat, recarregat, informe del DOM mínim)."""
    pagina = (ROOT / FORM).read_text(encoding='utf-8').replace('</body>', SONDA + '</body>')
    entrada = {'html': pagina, 'pagina': FORM, 'arrel': str(ROOT), 'accions': accions}
    acabat = subprocess.run(
        ['node', str(DOM)], cwd=ROOT, input=json.dumps(entrada), capture_output=True, text=True,
        encoding='utf-8', timeout=120, check=True,
    )
    informe = json.loads(acabat.stdout)

    def pre(ident):
        trobat = re.search(r'<pre id="%s">(.*?)</pre>' % ident, informe['html'], re.S)
        return json.loads(html.unescape(trobat.group(1))) if trobat and trobat.group(1) else None

    return pre('prova-sortida'), pre('prova-recarregat'), informe


class FormulariComercialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lliurat, cls.recarregat, cls.informe = obre(COMERCIAL)

    def test_the_page_runs_without_errors_in_the_minimal_dom(self):
        self.assertEqual({clau: self.informe[clau] for clau in ('errors', 'mancances')}, {'errors': [], 'mancances': []})

    def test_the_commercial_route_is_exported_with_the_team_field_names(self):
        identitat = self.lliurat['identitat']
        self.assertEqual(identitat['tipus_software'], 'software_comercialitzat_codi_obert')
        self.assertEqual(identitat['tipus_peticio_comercial'], 'avaluacio_solucio_comercial_previa_desplegament')
        self.assertEqual((identitat['solucio'], identitat['versio'], identitat['nom_fabricant']),
                         ('Programari sintètic de prova', '2.1', 'Fabricant sintètic'))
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
        sense_hora = lambda valor: {clau: v for clau, v in valor.items() if clau != 'creat_localment'}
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
