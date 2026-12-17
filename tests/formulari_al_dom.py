"""El formulari sencer al DOM mínim, amb una sonda per llegir el que lliura (proves del formulari, T-030).

Node obre `formulari/index.html` amb `tests/dom_minim.js` i hi fa el que faria una persona. La sonda, que només
afegeix la prova, executa ordres sobre el que la pàgina exposa al lloc (`CEDIAL_FORMULARI_CONTRACT`), sobre
l’esborrany que desa al navegador i sobre els camps, i escriu cada resultat a la pàgina.
"""

import html
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORM = 'formulari/index.html'
DOM = ROOT / 'tests' / 'dom_minim.js'

SONDA = '''
<input id="prova-ordre" aria-label="Ordre de la prova"><button type="button" id="prova-fes">Fes</button>
<pre id="prova-resultats">[]</pre>
<script>
  (() => {
    const contracte = window.CEDIAL_FORMULARI_CONTRACT;
    const valor = nom => {
      const camps = [...document.querySelectorAll(`[name="${nom}"]`)];
      const marcats = camps.filter(camp => camp.checked).map(camp => camp.value);
      if (camps[0]?.type === 'checkbox') return marcats;
      if (camps[0]?.type === 'radio') return marcats[0] || '';
      return camps[0]?.value || '';
    };
    const ordres = {
      dades: () => contracte.data(),
      esborrany: () => JSON.parse(localStorage.getItem('cedial-formulari-preparacio')),
      carrega: ordre => contracte.load(ordre.valor),
      recarrega: () => {
        const lliurat = contracte.data();
        const noAplicades = contracte.load(JSON.parse(JSON.stringify(lliurat)));
        return {lliurat, noAplicades, dades: contracte.data()};
      },
      valor: ordre => valor(ordre.nom),
    };
    document.getElementById('prova-fes').addEventListener('click', () => {
      const ordre = JSON.parse(document.getElementById('prova-ordre').value);
      let resultat;
      try { resultat = {ok: ordres[ordre.fn](ordre)}; } catch (error) { resultat = {error: String(error.message)}; }
      const sortida = document.getElementById('prova-resultats');
      sortida.textContent = JSON.stringify([...JSON.parse(sortida.textContent), resultat]);
    });
  })();
</script>
'''


def ordre(fn, **parametres):
    """Les dues accions que fan executar una ordre a la sonda."""
    return [{'escriu': '#prova-ordre', 'valor': json.dumps({'fn': fn, **parametres})}, {'clic': '#prova-fes'}]


def tria(nom, valor):
    return {'escriu': '[name="%s"][value="%s"]' % (nom, valor)}


def escriu(nom, valor):
    return {'escriu': '[name="%s"]' % nom, 'valor': valor}


def obre(accions):
    """Executa les accions al formulari amb la sonda: (resultats de les ordres, en ordre; informe del DOM mínim)."""
    pagina = (ROOT / FORM).read_text(encoding='utf-8').replace('</body>', SONDA + '</body>')
    entrada = {'html': pagina, 'pagina': FORM, 'arrel': str(ROOT), 'accions': accions}
    acabat = subprocess.run(
        ['node', str(DOM)],
        cwd=ROOT,
        input=json.dumps(entrada),
        capture_output=True,
        text=True,
        encoding='utf-8',
        timeout=180,
        check=True,
    )
    informe = json.loads(acabat.stdout)
    trobat = re.search(r'<pre id="prova-resultats">(.*?)</pre>', informe['html'], re.S)
    return json.loads(html.unescape(trobat.group(1))), informe
