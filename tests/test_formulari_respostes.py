"""El formulari només exporta el que el peticionari ha respost, i una importació substitueix l’expedient.

Executa la pàgina sencera de `formulari/index.html` al DOM mínim (`tests/formulari_al_dom.py`): una pregunta sense
resposta no pot aparèixer a l’expedient com si s’hagués contestat. Les preguntes són de la via reguladora, que el
formulari de la branca de l’equip mostra i exporta per al software desenvolupat internament (T-030).
"""

import json
import unittest

from tests.formulari_al_dom import ROOT, escriu, obre, ordre, tria

ESTRANY = [
    {'format': 'una-altra-cosa'},
    None,
    {'format': 'cedial-formulari-preparacio-1.0', 'respostes': []},
    {'format': 'cedial-formulari-preparacio-1.0', 'identitat': 'text'},
]

ACCIONS = [
    tria('tipus_software', 'software_desenvolupat_internament'),
    # 0–3: en blanc.
    *ordre('dades'),
    *ordre('valor', nom='Q06'),
    *ordre('valor', nom='Q08'),
    *ordre('valor', nom='Q01'),
    # 4: respostes donades.
    tria('Q06', 'no'),
    tria('Q08', 'arxiva'),
    escriu('Q01', 'Text lliure'),
    *ordre('dades'),
    # 5: preguntes condicionals visibles.
    tria('Q-M07-via_solicitada', 'in_house'),
    escriu('Q-M07-H03', 'Transferència a un altre centre'),
    tria('M06-Q02', 'nomes_control'),
    escriu('M06-Q39', 'Ajusta el cabal'),
    *ordre('dades'),
    # 6–7: les mateixes, ocultes: no s’exporten però es conserven a l’esborrany.
    tria('Q-M07-via_solicitada', 'recerca'),
    tria('M06-Q02', 'accessori'),
    *ordre('dades'),
    *ordre('esborrany'),
    # 8–14: importació, que substitueix i diu el que no ha pogut aplicar.
    escriu('expedient', 'F-ANT456'),
    *ordre(
        'carrega',
        valor={
            'format': 'cedial-formulari-preparacio-1.0',
            'identitat': {'expedient': 'F-NOU123', 'tipus_software': 'software_desenvolupat_internament'},
            'respostes': {
                'Q08': {'declaracio': ['arxiva', 'calcula'], 'evidencies_declarades': 'Manual'},
                'Q01': {'declaracio': 'Nou text'},
                'Q06': {'declaracio': 'Text lliure en una pregunta tancada'},
                'Q77': {'declaracio': 'si'},
                'Q05b': None,
            },
        },
    ),
    *ordre('valor', nom='Q06'),
    *ordre('valor', nom='Q08'),
    *ordre('valor', nom='Q01'),
    *ordre('valor', nom='expedient'),
    *ordre('valor', nom='e-Q08'),
    *ordre('valor', nom='Q-M07-via_solicitada'),
    # 15–18: un fitxer que no és del formulari es rebutja sense tocar el que hi havia; 19: el que hi havia.
    tria('Q06', 'si'),
    *[accio for valor in ESTRANY for accio in ordre('carrega', valor=valor)],
    *ordre('valor', nom='Q06'),
]


class FormulariRespostesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r, cls.informe = obre(ACCIONS)

    def ok(self, index):
        return self.r[index]['ok']

    def test_the_page_runs_without_errors_in_the_minimal_dom(self):
        self.assertEqual(
            {clau: self.informe[clau] for clau in ('errors', 'mancances')}, {'errors': [], 'mancances': []}
        )

    def test_unanswered_questions_are_not_exported(self):
        # Només els dos marcadors intencionats del detall de control; cap pregunta tancada rep un valor per defecte.
        self.assertEqual(sorted(self.ok(0)['respostes']), ['M06-Q03', 'M06-Q39'])
        self.assertEqual([self.ok(1), self.ok(2), self.ok(3)], ['', [], ''])

    def test_answers_are_exported_as_given(self):
        answered = self.ok(4)['respostes']
        self.assertEqual(answered['Q06']['declaracio'], 'no')
        self.assertEqual(answered['Q08']['declaracio'], ['arxiva'])
        self.assertEqual(answered['Q01']['declaracio'], 'Text lliure')

    def test_hidden_conditional_answers_stay_in_the_draft_only(self):
        visible, ocult, esborrany = self.ok(5)['respostes'], self.ok(6)['respostes'], self.ok(7)['respostes']
        self.assertEqual(visible['Q-M07-H03']['declaracio'], 'Transferència a un altre centre')
        self.assertEqual(visible['M06-Q39']['declaracio'], 'Ajusta el cabal')
        for question in ['Q-M07-H03', 'M06-Q03', 'M06-Q39']:
            self.assertNotIn(question, ocult)
        self.assertEqual(esborrany['Q-M07-H03']['declaracio'], 'Transferència a un altre centre')
        self.assertEqual(esborrany['M06-Q39']['declaracio'], 'Ajusta el cabal')

    def test_import_replaces_the_form_and_reports_what_it_could_not_apply(self):
        self.assertEqual(self.ok(8), ['Q06', 'Q77', 'Q05b'])
        self.assertEqual(
            [self.ok(index) for index in range(9, 15)],
            ['', ['arxiva', 'calcula'], 'Nou text', 'F-NOU123', 'Manual', ''],
        )

    def test_foreign_files_are_rejected_without_touching_the_form(self):
        self.assertEqual([sorted(self.r[index]) for index in range(15, 19)], [['error']] * 4)
        self.assertEqual(self.ok(19), 'si')


class FormulariSinteticTests(unittest.TestCase):
    """El formulari sintètic que el lloc ofereix arriba al revisor amb totes les respostes que el formulari pot aplicar."""

    def test_the_synthetic_form_hands_over_its_answers(self):
        sintetic = json.loads(
            (ROOT / 'exemples/formulari-peticionari-complet-sintetic.json').read_text(encoding='utf-8')
        )
        (no_aplicades, dades), informe = obre([*ordre('carrega', valor=sintetic), *ordre('dades')])
        self.assertEqual((informe['errors'], informe['mancances']), ([], []))
        # Les mateixes cinc que no s’aplicaven amb el formulari anterior: opcions o files que el formulari no té.
        self.assertEqual(no_aplicades['ok'], ['M06-Q12', 'M09-Q16', 'M10-Q08', 'M12-Q01', 'M13-Q11'])
        self.assertEqual(dades['ok']['identitat']['tipus_software'], 'software_desenvolupat_internament')
        self.assertEqual(len(dades['ok']['respostes']), 112)


if __name__ == '__main__':
    unittest.main()
