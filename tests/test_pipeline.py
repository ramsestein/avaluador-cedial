"""El pipeline ha de reconèixer el que escriu el motor i el que exporta el revisor, i no proposar passos falsos.

Les entrades i els resultats surten d’executar el motor sobre l’expedient sintètic del portal (19 mòduls).
"""

import json
import re
import subprocess
import unittest
from pathlib import Path

from motor_cedial import m05, m19
from portal import expedient_demo

ROOT = Path(__file__).resolve().parents[1]
MODULS = ['M%02d' % n for n in range(19)]
# Les ordres que el pipeline pot proposar: els mòduls de l’expedient i M19, la revisió de software comercial (T-032).
ORDRES = [*MODULS, 'M19']
# Noms de fitxer que, enganxats en un terminal, tancarien l’argument o executarien una altra ordre.
NOMS_PERILLOSOS = [
    'a$(echo PWNED).json',
    'a`echo PWNED`.json',
    'a";echo PWNED;".json',
    'a;echo PWNED.json',
    'a&echo PWNED.json',
    'a|echo PWNED.json',
    'a>PWNED.json',
    'a%PWNED%.json',
    'a!PWNED!.json',
    'a\\PWNED.json',
    'a\necho PWNED.json',
    'a”;echo PWNED;“.json',
    'a\u202ePWNED.json',
    'a\u00a0PWNED.json',
    'a\tPWNED.json',
    '   ',
]
# Noms que es poden escriure: tal com són, entre cometes, o amb «./» perquè no es llegeixin com una opció.
NOMS_SEGURS = {
    'entrada-m04.json': 'entrada-m04.json',
    'EXP 001-M04-entrada (1).json': '"EXP 001-M04-entrada (1).json"',
    'Expedient núm. 3 (còpia).json': '"Expedient núm. 3 (còpia).json"',
    'l\'entrada d’actors [2].json': '"l\'entrada d’actors [2].json"',
    'e\u0301s.json': '"e\u0301s.json"',
    '-rf.json': './-rf.json',
    '--modul M05.json': '"./--modul M05.json"',
}
# Una ordre per línia, sense res més que el nom del fitxer (o la ruta d’exemple) i el mòdul.
ORDRE = re.compile(
    r'python3 -m motor_cedial ([A-Za-z0-9_./-]+|"[^"$`\\\\%!\n]+") --modul (M\d\d) --sortida sortides/(M\d\d)/prova-(m\d\d)-001'
)

NODE = r'''
const fs=require('fs'),vm=require('vm');
const elements={};const element=()=>({value:'',innerHTML:'',textContent:'',className:''});
global.window={};global.document={getElementById:id=>elements[id]||(elements[id]=element())};
const page=fs.readFileSync('pipeline/index.html','utf8');
vm.runInThisContext(page.match(/<script>\r?\n([\s\S]*?)\r?\n<\/script>/)[1]);
const pipeline=window.CEDIAL_PIPELINE;
const plain=markup=>String(markup).replace(/&quot;/g,'"').replace(/&#39;/g,"'").replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&amp;/g,'&');
const text=markup=>plain(String(markup).replace(/<[^>]+>/g,' ')).replace(/\s+/g,' ').trim();
function view(value,name){
  try{pipeline.render(value,name)}catch(error){return {error:error.message}}
  const markup=elements.pipeline.innerHTML;
  return {module:pipeline.moduleOf(value),next:[...markup.matchAll(/<strong>(M\d\d)<\/strong>/g)].map(match=>match[1]).slice(1),
    listed:text(markup),command:text(elements.command.innerHTML),lines:plain(elements.command.innerHTML.replace(/<[^>]+>/g,'')).split('\n'),
    hint:elements.next.textContent,summaryHidden:elements.summary.className==='hidden'};
}
const cases=JSON.parse(fs.readFileSync(0,'utf8'));
const out=Object.fromEntries(Object.entries(cases).map(([name,item])=>[name,view(item.value,item.name)]));
process.stdout.write(JSON.stringify({views:out,antecedents:pipeline.antecedents,hiddenRule:/\.hidden\{display:none\}/.test(page)}));
'''


def run(cases):
    payload = json.dumps(
        {name: {'value': value, 'name': filename} for name, (value, filename) in cases.items()}, ensure_ascii=False
    )
    result = subprocess.run(
        ['node', '-e', NODE], cwd=ROOT, input=payload, capture_output=True, text=True, encoding='utf-8', check=True
    )
    return json.loads(result.stdout)


class PipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.passos = {pas['modul']: pas for pas in expedient_demo.executa()}
        cases = {}
        for modul, pas in cls.passos.items():
            cases['entrada-' + modul] = (pas['entrada'], 'entrada-' + modul.lower() + '.json')
            cases['resultat-' + modul] = (pas['resultat'], 'resultat.json')
        fora_abast = json.loads((ROOT / 'exemples/M05/software-fora-abast.json').read_text(encoding='utf-8'))
        m05_entry = cls.passos['M05']['entrada']
        # La ruta de software comercial: la revisió que exporta el revisor és l’entrada de M19; el formulari, encara no.
        m19_entry = json.loads((ROOT / 'exemples/M19/baix-risc.json').read_text(encoding='utf-8'))
        formulari_comercial = {key: value for key, value in m19_entry.items() if key != 'revisio_comercial'}
        cases.update(
            {
                'reavaluacio': ({**cls.passos['M18']['resultat'], 'necessitat_nova_avaluacio': True}, 'resultat.json'),
                'sense-seguent': ({'modul': 'M08', 'estat': 'no_sistema_ia', 'seguent_modul': []}, 'resultat.json'),
                'fora-abast': (m05.evaluate(fora_abast), 'resultat.json'),
                'nom-amb-espais': (cls.passos['M04']['entrada'], 'EXP 001-M04-entrada (1).json'),
                'registre': (
                    {'tipus': 'registre-supervisio-cedial-1.0', 'font': m05_entry, 'entrada_revisada': m05_entry},
                    'registre-supervisio.json',
                ),
                'entrada-revisada': (
                    {**m05_entry, 'revisio': {'revisor': 'R', 'data': '2026-12-04', 'estat': 'parcial'}, 'notes': ''},
                    'entrada-revisada.json',
                ),
                'formulari': (
                    json.loads(
                        (ROOT / 'exemples/formulari-peticionari-complet-sintetic.json').read_text(encoding='utf-8')
                    ),
                    'formulari.json',
                ),
                'claus-de-prototip': (
                    {'modul': 'constructor', 'estat': '__proto__', 'seguent_modul': ['toString']},
                    'resultat.json',
                ),
                'esquema-desconegut': ({'schema_version': 'M99-1.0'}, 'entrada.json'),
                'modul-injectat': (
                    {
                        'modul': 'M06',
                        'estat': 'classificat',
                        'seguent_modul': ['M07; echo PWNED', 'M07', '$(echo PWNED)', 7, 'M99'],
                    },
                    'resultat.json',
                ),
                'nomes-desconeguts': (
                    {'modul': 'M06', 'estat': 'classificat', 'seguent_modul': ['M07 && echo PWNED']},
                    'resultat.json',
                ),
                'derivacio-injectada': (
                    {'modul': 'M05', 'estat': 'qualificat', 'derivacions': ['M06', 'M08 | echo PWNED']},
                    'resultat.json',
                ),
                'entrada-M19': (m19_entry, 'baix-risc.json'),
                'resultat-M19': (m19.evaluate(m19_entry), 'resultat.json'),
                'formulari-comercial': (formulari_comercial, 'formulari.json'),
                'llista': ([1, 2], 'llista.json'),
                'nul': (None, 'nul.json'),
            }
        )
        m04_entry = cls.passos['M04']['entrada']
        cases.update({'perillos-%d' % index: (m04_entry, nom) for index, nom in enumerate(NOMS_PERILLOSOS)})
        cases.update({'segur-%d' % index: (m04_entry, nom) for index, nom in enumerate(NOMS_SEGURS)})
        result = run(cases)
        cls.views, cls.antecedents, cls.hidden_rule = result['views'], result['antecedents'], result['hiddenRule']

    def test_every_engine_entry_and_result_is_recognised(self):
        for modul in MODULS:
            with self.subTest(modul=modul):
                entrada, resultat = self.views['entrada-' + modul], self.views['resultat-' + modul]
                self.assertEqual(entrada['module'], modul + '-INPUT')
                self.assertIn('entrada-' + modul.lower() + '.json --modul ' + modul + ' ', entrada['command'])
                self.assertEqual(resultat['module'], modul)
                self.assertFalse(resultat['summaryHidden'])

    def test_unresolved_results_are_flagged_before_proposing_steps(self):
        for modul in MODULS:
            pendent = self.passos[modul]['resultat']['estat'] in ('pendent_informacio', 'revisio_experta')
            with self.subTest(modul=modul):
                self.assertEqual('no està resolt' in self.views['resultat-' + modul]['listed'], pendent)
        self.assertEqual(self.passos['M14']['resultat']['estat'], 'pendent_informacio')

    def test_next_steps_follow_what_the_engine_declares(self):
        self.assertEqual(self.views['resultat-M05']['next'], self.passos['M05']['resultat']['derivacions'])
        self.assertEqual(self.views['resultat-M06']['next'], self.passos['M06']['resultat']['seguent_modul'])
        self.assertEqual(self.views['resultat-M18']['next'], [])
        self.assertEqual(self.views['reavaluacio']['next'], ['M00'])
        self.assertEqual(self.views['sense-seguent']['next'], [])
        self.assertEqual(self.views['sense-seguent']['command'], '—')
        fora = self.views['fora-abast']
        self.assertEqual(fora['next'], [])
        self.assertIn('fora de l’abast', fora['listed'])
        self.assertEqual(fora['command'], '—')

    def test_antecedent_hints_match_the_entries_the_engine_accepts(self):
        for modul in MODULS:
            entrada = self.passos[modul]['entrada']
            incorporats = {clau[len('entrada_') :].upper() for clau in entrada if clau.startswith('entrada_m')}
            with self.subTest(modul=modul):
                self.assertEqual(set(self.antecedents.get(modul, {})), incorporats)
                for empremta in self.antecedents.get(modul, {}).values():
                    self.assertIn(empremta, entrada)

    def test_m06_entry_is_built_by_the_reviewer_and_the_others_by_contract(self):
        m05 = self.views['resultat-M05']
        self.assertIn('M06', m05['next'])
        self.assertIn('L’entrada de M06 es munta al revisor', m05['hint'])
        self.assertIn('El revisor la munta a partir de l’entrada M05 executada', m05['listed'])
        for modul in MODULS:
            vista = self.views['resultat-' + modul]
            with self.subTest(modul=modul):
                self.assertNotIn('no fabrica entrades', vista['hint'])
                if 'M06' not in vista['next']:
                    self.assertNotIn('es munta al revisor', vista['hint'])
                    self.assertNotIn('El revisor la munta', vista['listed'])

    def test_reviewer_records_and_the_form_are_not_presented_as_engine_entries(self):
        for name, missatge in [
            ('registre', 'registre de revisió'),
            ('entrada-revisada', 'registre de revisió'),
            ('formulari', 'formulari del peticionari'),
        ]:
            with self.subTest(fitxer=name):
                self.assertEqual(self.views[name]['module'], '')
                self.assertIn(missatge, self.views[name]['listed'])
                self.assertEqual(self.views[name]['command'], '—')

    def test_file_names_are_quoted_in_the_command(self):
        self.assertIn('"EXP 001-M04-entrada (1).json" --modul M04', self.views['nom-amb-espais']['command'])

    def test_unsafe_file_names_never_reach_the_command(self):
        for index, nom in enumerate(NOMS_PERILLOSOS):
            vista = self.views['perillos-%d' % index]
            with self.subTest(nom=nom):
                self.assertEqual(
                    vista['lines'],
                    [
                        'python3 -m motor_cedial /ruta/a/entrada-m04.json --modul M04 --sortida sortides/M04/prova-m04-001'
                    ],
                )
                self.assertIn('no es poden escriure amb seguretat', vista['listed'])
        for index, (nom, argument) in enumerate(NOMS_SEGURS.items()):
            vista = self.views['segur-%d' % index]
            with self.subTest(nom=nom):
                self.assertEqual(
                    vista['lines'],
                    ['python3 -m motor_cedial ' + argument + ' --modul M04 --sortida sortides/M04/prova-m04-001'],
                )
                self.assertNotIn('no es poden escriure amb seguretat', vista['listed'])

    def test_only_engine_modules_reach_the_command(self):
        injectat = self.views['modul-injectat']
        self.assertEqual(injectat['next'], ['M07'])
        self.assertEqual(
            injectat['lines'],
            ['python3 -m motor_cedial /ruta/a/entrada-m07.json --modul M07 --sortida sortides/M07/prova-m07-001'],
        )
        self.assertIn('4 valors que aquesta eina no reconeix', injectat['listed'])
        desconeguts = self.views['nomes-desconeguts']
        self.assertEqual(desconeguts['next'], [])
        self.assertEqual(desconeguts['command'], '—')
        self.assertIn('un valor que aquesta eina no reconeix', desconeguts['listed'])
        self.assertNotIn('El motor no declara cap mòdul següent', desconeguts['listed'])
        derivacio = self.views['derivacio-injectada']
        self.assertEqual(derivacio['next'], ['M06'])
        self.assertEqual(len(derivacio['lines']), 1)

    def test_every_command_has_the_expected_shape(self):
        ordres = 0
        for name, vista in self.views.items():
            if 'error' in vista or vista['command'] == '—':
                continue
            for line in vista['lines']:
                with self.subTest(cas=name, ordre=line):
                    found = ORDRE.fullmatch(line)
                    self.assertIsNotNone(found)
                    self.assertEqual({found[2]}, {found[3], found[4].upper()})
                    self.assertIn(found[2], ORDRES)
                    ordres += 1
        self.assertGreater(ordres, 60)

    def test_the_commercial_route_leads_to_m19_and_to_its_signature(self):
        entrada = self.views['entrada-M19']
        self.assertEqual(entrada['module'], 'M19-INPUT')
        self.assertEqual(
            entrada['lines'],
            ['python3 -m motor_cedial baix-risc.json --modul M19 --sortida sortides/M19/prova-m19-001'],
        )
        resultat = self.views['resultat-M19']
        self.assertEqual((resultat['module'], resultat['next'], resultat['command']), ('M19', [], '—'))
        # El dictamen favorable es pot signar: la firma interna és un pas a part, amb la seva ordre o a l’expedient.
        self.assertIn('es pot signar', resultat['listed'])
        self.assertIn('--signar-m19', resultat['listed'])
        # El formulari d’un software comercial encara no és l’entrada: primer el contrasta el revisor.
        formulari = self.views['formulari-comercial']
        self.assertEqual((formulari['module'], formulari['command']), ('', '—'))
        self.assertIn('ruta de software comercialitzat', formulari['listed'])
        self.assertIn('M19', formulari['listed'])

    def test_unexpected_files_do_not_break_the_page(self):
        self.assertEqual(self.views['claus-de-prototip']['next'], [])
        self.assertEqual(self.views['esquema-desconegut']['module'], '')
        for name in ['llista', 'nul']:
            self.assertIn('no conté un objecte JSON', self.views[name]['error'])
        self.assertTrue(self.hidden_rule)

    def test_the_command_sits_in_a_block_open_in_the_repository_page(self):
        # T-020: la pàgina del repositori, que s’obre sola, mostra l’ordre com abans; al lloc amb el motor el pont
        # plega el bloc i porta a avaluar a la pàgina de l’expedient.
        pagina = (ROOT / 'pipeline/index.html').read_text(encoding='utf-8')
        bloc = re.search(
            r'<details id="ordres" open>\s*<summary>Amb la línia d’ordres</summary>(.*?)</details>', pagina, re.S
        )
        self.assertIsNotNone(bloc)
        for ident in ['next', 'command']:
            with self.subTest(element=ident):
                self.assertIn('id="%s"' % ident, bloc.group(1))


if __name__ == '__main__':
    unittest.main()
