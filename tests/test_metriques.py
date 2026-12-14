"""Les mètriques del servei: quant trànsit hi ha, quant triga, què falla i quant expedient hi ha desat (RF-029).

Qui opera l’aplicació les llegeix a `/metriques`, en el format de text de Prometheus. Compten respostes, no
persones ni adreces: cap etiqueta porta res que hagi escrit qui fa la petició. Es prova amb peticions HTTP de
veritat i llegint el que el servidor publica.
"""

import io
import json
import re
import tempfile
import unittest
from pathlib import Path

from servidor_de_prova import CLAU, credencial_de_prova, demana, engega, espera, lloc_de_prova

from portal import serveix

METRIQUES = '/metriques'
# Una mostra: nom, etiquetes entre claus i valor. Les línies que comencen amb # són l’ajuda i el tipus.
MOSTRA = re.compile(r'^([a-z_]+)(\{[a-z_]+="[^"\\\n]*"(?:,[a-z_]+="[^"\\\n]*")*\})? (-?[0-9]+(?:\.[0-9]+)?)$')
ENTRADA = serveix.API + 'M05/entrada.json'
RESULTAT = serveix.API + 'M05/resultat.json'


class MetriquesTests(unittest.TestCase):
    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.tmp = Path(carpeta.name)
        self.lloc = lloc_de_prova(self.tmp / 'lloc')
        self.magatzem = serveix.Magatzem(self.tmp / 'expedient')
        self.sortida = io.StringIO()
        self.registre = serveix.Registre(self.sortida, entorn='proves', versio='v-prova', nivell='DEBUG')
        self.servidor = engega(self.addCleanup, self.lloc, magatzem=self.magatzem, registre=self.registre)
        self.fetes = 0

    def demana(self, metode, ruta, cos=None, capcaleres=None, servidor=None):
        resposta = demana(servidor or self.servidor, metode, ruta, cos, capcaleres)
        if servidor is None:
            self.fetes += 1
            # La petició es compta quan ja s’ha respost: la prova espera que hi sigui.
            espera(lambda: len(self.sortida.getvalue().splitlines()) >= self.fetes)
        return resposta

    def mostres(self, **opcions):
        """El que publica el servidor ara: «nom{etiquetes}» → valor."""
        estat, capcaleres, cos = self.demana('GET', METRIQUES, **opcions)
        self.assertEqual((estat, capcaleres['Content-Type']), (200, 'text/plain; version=0.0.4; charset=utf-8'))
        mostres = {}
        for linia in cos.decode('utf-8').splitlines():
            if linia.startswith('# HELP ') or linia.startswith('# TYPE '):
                continue
            trobada = MOSTRA.match(linia)
            self.assertIsNotNone(trobada, linia)
            self.assertNotIn(trobada.group(1) + (trobada.group(2) or ''), mostres, linia)
            mostres[trobada.group(1) + (trobada.group(2) or '')] = float(trobada.group(3))
        return mostres

    def mostres_quan(self, condicio, **opcions):
        """Llegeix les mètriques fins que compleixen la condició: un servidor sense registre no avisa de quan ha comptat."""

        def llegeix():
            actuals = self.mostres(**opcions)
            return actuals if condicio(actuals) else None

        return espera(llegeix)

    def test_every_answer_is_counted_by_method_and_status(self):
        self.demana('GET', '/')
        self.demana('GET', '/')
        self.demana('HEAD', '/')
        self.demana('GET', '/no-hi-es')
        self.demana('PUT', ENTRADA, b'{}')
        self.demana('POST', '/')
        mostres = self.mostres()
        peticions = {nom: valor for nom, valor in mostres.items() if nom.startswith('cedial_peticions_total')}
        self.assertEqual(
            peticions,
            {
                'cedial_peticions_total{metode="GET",estat="200"}': 2,
                'cedial_peticions_total{metode="HEAD",estat="200"}': 1,
                'cedial_peticions_total{metode="GET",estat="404"}': 1,
                'cedial_peticions_total{metode="PUT",estat="200"}': 1,
                'cedial_peticions_total{metode="POST",estat="501"}': 1,
            },
        )
        # La lectura de les mètriques també és una petició: surt a la lectura següent.
        self.assertEqual(self.mostres()['cedial_peticions_total{metode="GET",estat="200"}'], 3)

    def test_the_time_each_answer_takes_is_a_histogram(self):
        for _ in range(5):
            self.demana('GET', '/')
        mostres = self.mostres()
        limits = ['0.05', '0.1', '0.25', '0.5', '1', '2.5', '+Inf']
        galledes = [mostres['cedial_durada_segons_bucket{le="%s"}' % limit] for limit in limits]
        self.assertEqual(galledes, sorted(galledes))
        self.assertEqual(galledes[-1], 5)
        self.assertEqual(mostres['cedial_durada_segons_count'], 5)
        self.assertGreater(mostres['cedial_durada_segons_sum'], 0)
        self.assertLess(mostres['cedial_durada_segons_sum'], 5 * 2.5)
        # Una petició local a un fitxer en memòria no triga ni de bon tros dos segons i mig.
        self.assertEqual(mostres['cedial_durada_segons_bucket{le="2.5"}'], 5)

    def test_errors_are_counted_by_their_code(self):
        self.demana('GET', '/no-hi-es')
        self.demana('GET', '/tampoc')
        self.demana('PUT', serveix.API + 'M99/entrada.json', b'{}')
        self.demana('PUT', ENTRADA, b'\xff\xfe')
        mostres = self.mostres()
        errors = {nom: valor for nom, valor in mostres.items() if nom.startswith('cedial_errors_total')}
        self.assertEqual(
            errors,
            {
                'cedial_errors_total{codi="LLOC-404"}': 2,
                'cedial_errors_total{codi="DAD-404"}': 1,
                'cedial_errors_total{codi="DAD-400-UTF8"}': 1,
            },
        )

    def test_what_is_stored_is_counted_as_writes_and_as_files(self):
        mostres = self.mostres()
        self.assertEqual((mostres['cedial_fitxers_expedient'], mostres['cedial_moduls_avaluats']), (0, 0))
        self.demana('PUT', ENTRADA, b'{}')
        self.demana('PUT', RESULTAT, b'{}')
        self.demana('PUT', serveix.API + 'M06/entrada.json', b'{}')
        self.demana('PUT', serveix.API + 'M06/entrada.json', b'{"a": 1}')
        self.demana('DELETE', serveix.API + 'M06/entrada.json')
        # Una escriptura rebutjada no és una escriptura.
        self.demana('PUT', ENTRADA, b'\xff\xfe')
        mostres = self.mostres()
        self.assertEqual(mostres['cedial_escriptures_total{operacio="desa"}'], 4)
        self.assertEqual(mostres['cedial_escriptures_total{operacio="treu"}'], 1)
        self.assertNotIn('cedial_escriptures_total{operacio="buida"}', mostres)
        # Fitxers que hi ha ara a les carpetes, i mòduls que tenen resultat.
        self.assertEqual((mostres['cedial_fitxers_expedient'], mostres['cedial_moduls_avaluats']), (2, 1))
        self.demana('DELETE', serveix.API)
        mostres = self.mostres()
        self.assertEqual(mostres['cedial_escriptures_total{operacio="buida"}'], 1)
        self.assertEqual((mostres['cedial_fitxers_expedient'], mostres['cedial_moduls_avaluats']), (0, 0))

    def test_no_label_carries_what_the_caller_wrote(self):
        # Un mètode inventat, una adreça amb text i una correlació triada per qui fa la petició.
        self.demana('PROPFIND', '/qualsevol-cosa', capcaleres={'X-Correlation-ID': 'text-de-qui-crida'})
        self.demana('GET', '/text-de-qui-crida?consulta=text-de-qui-crida')
        estat, _, cos = self.demana('GET', METRIQUES)
        text = cos.decode('utf-8')
        self.assertEqual(estat, 200)
        self.assertNotIn('text-de-qui-crida', text)
        self.assertNotIn('PROPFIND', text)
        self.assertIn('cedial_peticions_total{metode="altres",estat="501"} 1\n', text)
        # Les etiquetes només poden tenir els valors d’una llista tancada.
        for etiqueta, valor in re.findall(r'([a-z_]+)="([^"]*)"', text):
            self.assertRegex(valor, r'^[A-Za-z0-9.+_-]+$', etiqueta)

    def test_the_service_says_what_it_is_and_how_long_it_has_been_up(self):
        mostres = self.mostres()
        self.assertEqual(mostres['cedial_info{versio="v-prova",entorn="proves"}'], 1)
        primera = mostres['cedial_engegat_segons']
        self.assertGreaterEqual(primera, 0)
        self.assertLess(primera, 60)
        self.assertGreaterEqual(self.mostres()['cedial_engegat_segons'], primera)
        # Cada mètrica s’explica i diu de quin tipus és.
        _, _, cos = self.demana('GET', METRIQUES)
        text = cos.decode('utf-8')
        noms = set(re.findall(r'^# TYPE ([a-z_]+) (?:counter|gauge|histogram)$', text, re.M))
        self.assertEqual(noms, set(re.findall(r'^# HELP ([a-z_]+) \S', text, re.M)))
        self.assertEqual(
            noms,
            {
                'cedial_info',
                'cedial_engegat_segons',
                'cedial_peticions_total',
                'cedial_durada_segons',
                'cedial_errors_total',
                'cedial_errors_registre_total',
                'cedial_escriptures_total',
                'cedial_autenticacions_fallides_total',
                'cedial_peticions_limitades_total',
                'cedial_fitxers_expedient',
                'cedial_moduls_avaluats',
            },
        )

    def test_reading_the_metrics_does_not_fill_the_log_and_is_read_only(self):
        self.demana('GET', METRIQUES)
        self.assertEqual(self.demana('HEAD', METRIQUES)[::2], (200, b''))
        linies = [json.loads(linia) for linia in self.sortida.getvalue().splitlines()]
        self.assertEqual([(linia['level'], linia['operation']) for linia in linies], [('DEBUG', 'metriques')] * 2)
        estat, capcaleres, _ = self.demana('PUT', METRIQUES, b'x')
        self.assertEqual((estat, capcaleres['X-Error-Code'], capcaleres['Allow']), (405, 'MTR-405', 'GET, HEAD'))
        self.assertEqual(self.demana('DELETE', METRIQUES)[0], 405)

    def test_with_a_password_the_metrics_are_closed_and_failed_attempts_are_counted(self):
        tancat = engega(self.addCleanup, self.lloc, credencial=credencial_de_prova(), magatzem=self.magatzem)
        self.assertEqual(self.demana('GET', METRIQUES, servidor=tancat)[0], 401)
        dolenta = {'Authorization': 'Basic bm86bm8='}
        self.assertEqual(self.demana('GET', METRIQUES, capcaleres=dolenta, servidor=tancat)[0], 401)
        self.assertEqual(self.demana('GET', '/', capcaleres=dolenta, servidor=tancat)[0], 401)
        self.assertEqual(self.demana('PUT', ENTRADA, b'{}', dolenta, servidor=tancat)[0], 401)
        mostres = self.mostres_quan(
            lambda actuals: actuals.get('cedial_autenticacions_fallides_total') == 3, capcaleres=CLAU, servidor=tancat
        )
        # Demanar sense credencial no és un intent fallit: és el que fa un navegador abans de preguntar-la.
        self.assertEqual(mostres['cedial_autenticacions_fallides_total'], 3)
        self.assertEqual(mostres['cedial_errors_total{codi="AUT-401"}'], 4)
        self.assertNotIn('cedial_escriptures_total{operacio="desa"}', mostres)

    def test_a_failed_attempt_says_so_in_the_log_without_the_credential(self):
        sortida = io.StringIO()
        registre = serveix.Registre(sortida, entorn='proves', versio='v', nivell='INFO')
        tancat = engega(self.addCleanup, self.lloc, credencial=credencial_de_prova(), registre=registre)
        self.demana('GET', '/', servidor=tancat)
        self.demana('GET', '/', capcaleres={'Authorization': 'Basic bm86bm8='}, servidor=tancat)
        linies = espera(lambda: sortida.getvalue().splitlines()[1:] and sortida.getvalue().splitlines())
        sense, dolenta = (json.loads(linia) for linia in linies)
        self.assertEqual((sense['error_code'], dolenta['error_code']), ('AUT-401', 'AUT-401'))
        self.assertNotIn('detail', sense)
        self.assertIn('no és l’esperada', dolenta['detail'])
        self.assertNotIn('bm86bm8=', sortida.getvalue())

    def test_without_the_folders_only_the_traffic_is_measured(self):
        sense = engega(self.addCleanup, self.lloc)
        self.demana('GET', '/', servidor=sense)
        mostres = self.mostres_quan(
            lambda actuals: 'cedial_peticions_total{metode="GET",estat="200"}' in actuals, servidor=sense
        )
        self.assertNotIn('cedial_fitxers_expedient', mostres)
        self.assertNotIn('cedial_moduls_avaluats', mostres)
        self.assertIn('cedial_engegat_segons', mostres)


if __name__ == '__main__':
    unittest.main()
