"""El registre d’auditoria: cada acció sensible hi deixa qui, què, quan i sobre què, i no es pot canviar d’amagat (RF-029).

Desar, treure, buidar i voler entrar amb una credencial que no és l’esperada deixen un registre a
`<carpeta de dades>/.auditoria/registre.jsonl`. Cada registre porta l’empremta de l’anterior i la seva: canviar-ne,
treure’n o moure’n un trenca la cadena, i `python portal/auditoria.py verifica` ho diu. Hi ha empremtes i mai
contingut. Es prova amb peticions HTTP de veritat i llegint el fitxer que en queda.
"""

import contextlib
import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from servidor_de_prova import CLAU, CONTRASENYA, USUARI, credencial_de_prova, demana, engega, espera, lloc_de_prova

from motor_cedial.m05 import digest
from portal import auditoria, serveix

ENTRADA = serveix.API + 'M05/entrada.json'
RESULTAT = serveix.API + 'M05/resultat.json'
# Una credencial que no és l’esperada: «no:no».
DOLENTA = {'Authorization': 'Basic bm86bm8='}


def sha(dades):
    return hashlib.sha256(dades).hexdigest()


class AuditoriaTests(unittest.TestCase):
    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.tmp = Path(carpeta.name)
        self.lloc = lloc_de_prova(self.tmp / 'lloc')
        self.dades = self.tmp / 'expedient'
        self.fitxer = self.dades / '.auditoria' / 'registre.jsonl'
        self.sortida, self.errors = io.StringIO(), io.StringIO()
        self.servidor = self.engega()

    def engega(self):
        """Un servidor amb contrasenya, carpetes i auditoria, sobre la mateixa carpeta de dades."""
        return engega(
            self.addCleanup,
            self.lloc,
            credencial=credencial_de_prova(),
            magatzem=serveix.Magatzem(self.dades),
            auditoria=auditoria.Auditoria(self.dades),
            registre=serveix.Registre(self.sortida, 'proves', 'v-prova', 'DEBUG', self.errors),
        )

    def demana(self, metode, ruta, cos=None, capcaleres=CLAU, servidor=None):
        return demana(servidor or self.servidor, metode, ruta, cos, capcaleres)

    def registres(self):
        if not self.fitxer.is_file():
            return []
        return [json.loads(linia) for linia in self.fitxer.read_text(encoding='utf-8').splitlines()]

    def linies_del_registre(self, quantes):
        espera(lambda: len(self.sortida.getvalue().splitlines()) >= quantes)
        return [json.loads(linia) for linia in self.sortida.getvalue().splitlines()]

    def test_each_sensitive_action_leaves_who_what_when_and_on_what(self):
        primer, segon = b'{"a": 1}', '{"a": "dos"}'.encode()
        respostes = [
            self.demana('PUT', ENTRADA, primer),
            self.demana('PUT', ENTRADA, segon),
            self.demana('DELETE', ENTRADA),
            self.demana('PUT', RESULTAT, primer),
            self.demana('DELETE', serveix.API),
            self.demana('GET', '/pagina?consulta=1', capcaleres=DOLENTA),
        ]
        self.assertEqual([estat for estat, _, _ in respostes], [200, 200, 200, 200, 200, 401])
        registres = self.registres()
        self.assertEqual([registre['n'] for registre in registres], [1, 2, 3, 4, 5, 6])
        self.assertEqual(
            [(r['accio'], r['recurs'], r['resultat'], r['estat']) for r in registres],
            [
                ('desa', 'M05/entrada.json', 'ok', 200),
                ('desa', 'M05/entrada.json', 'ok', 200),
                ('treu', 'M05/entrada.json', 'ok', 200),
                ('desa', 'M05/resultat.json', 'ok', 200),
                ('buida', '*', 'ok', 200),
                ('autenticacio_fallida', '/pagina', 'error', 401),
            ],
        )
        # Qui: l’usuari de la credencial compartida, o ningú. D’on: l’adreça que veu el procés.
        self.assertEqual([registre['actor'] for registre in registres], [USUARI] * 5 + ['anonim'])
        self.assertEqual({registre['origen'] for registre in registres}, {'127.0.0.1'})
        # Des de quina petició: la mateixa correlació que rep qui la fa i que surt al registre del servei.
        self.assertEqual(
            [registre['correlation_id'] for registre in registres],
            [capcaleres['X-Correlation-ID'] for _, capcaleres, _ in respostes],
        )
        # L’estat d’abans i el de després, com a empremtes. En buidar, la del conjunt que hi havia.
        conjunt = digest({'M05/resultat.json': sha(primer)})
        self.assertEqual(
            [(r['abans_sha256'], r['despres_sha256'], r['mida']) for r in registres],
            [
                (None, sha(primer), len(primer)),
                (sha(primer), sha(segon), len(segon)),
                (sha(segon), None, None),
                (None, sha(primer), len(primer)),
                (conjunt, None, None),
                (None, None, None),
            ],
        )
        for registre in registres:
            self.assertEqual(sorted(registre), sorted(auditoria.CAMPS))
            self.assertRegex(registre['timestamp'], r'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z$')

    def test_each_record_carries_the_fingerprint_of_the_one_before(self):
        for cos in (b'1', b'2', b'3'):
            self.demana('PUT', ENTRADA, cos)
        registres = self.registres()
        self.assertEqual(registres[0]['anterior'], '0' * 64)
        for abans, despres in zip(registres, registres[1:]):
            self.assertEqual(despres['anterior'], abans['empremta'])
        for registre in registres:
            # L’empremta és la del JSON canònic del registre sense ella, i el JSON canònic és el del motor.
            self.assertEqual(registre['empremta'], digest({k: v for k, v in registre.items() if k != 'empremta'}))
        self.assertEqual(auditoria.comprova(self.fitxer), (3, registres[-1]['empremta']))

    def test_a_record_changed_removed_or_moved_breaks_the_chain(self):
        for cos in (b'1', b'2', b'3', b'4'):
            self.demana('PUT', ENTRADA, cos)
        linies = self.fitxer.read_bytes().splitlines(keepends=True)
        self.assertIn(b'"estat":200', linies[1])
        casos = {
            'canviat': (2, [linies[0], linies[1].replace(b'"estat":200', b'"estat":201'), *linies[2:]]),
            'tret': (2, [linies[0], *linies[2:]]),
            'mogut': (2, [linies[0], linies[2], linies[1], linies[3]]),
            'tret del començament': (1, linies[1:]),
            'a mitges': (4, [*linies[:3], linies[3][:40]]),
            'il·legible': (4, [*linies[:3], b'no es cap registre\n']),
        }
        for nom, (linia, contingut) in casos.items():
            with self.subTest(nom):
                self.fitxer.write_bytes(b''.join(contingut))
                with self.assertRaises(auditoria.ErrorAuditoria) as error:
                    auditoria.comprova(self.fitxer)
                self.assertIn(f'línia {linia}', str(error.exception))
                sortida, errors = io.StringIO(), io.StringIO()
                with contextlib.redirect_stdout(sortida), contextlib.redirect_stderr(errors):
                    self.assertEqual(auditoria.main(['verifica', str(self.dades)]), 1)
                self.assertIn(f'línia {linia}', errors.getvalue())
        # El que la cadena sola no pot dir: que n’han tret els darrers. Per això es guarda fora la darrera empremta.
        self.fitxer.write_bytes(b''.join(linies[:2]))
        self.assertEqual(auditoria.comprova(self.fitxer)[0], 2)

    def test_the_verification_says_how_many_records_and_the_last_fingerprint(self):
        self.demana('PUT', ENTRADA, b'1')
        self.demana('PUT', ENTRADA, b'2')
        sortida = io.StringIO()
        with contextlib.redirect_stdout(sortida):
            self.assertEqual(auditoria.main(['verifica', str(self.dades)]), 0)
        self.assertIn('2 registres', sortida.getvalue())
        self.assertIn(self.registres()[-1]['empremta'], sortida.getvalue())
        # Una carpeta on encara no s’ha fet res: zero registres, i no és cap error.
        buida = io.StringIO()
        with contextlib.redirect_stdout(buida):
            self.assertEqual(auditoria.main(['verifica', str(self.tmp / 'lloc')]), 0)
        self.assertIn('0 registres', buida.getvalue())

    def test_no_record_holds_what_was_stored_nor_any_credential(self):
        self.demana('PUT', ENTRADA, b'{"nota": "contingut-que-no-ha-de-sortir"}')
        credencial = 'Y3JlZGVuY2lhbDpxdWUtbm8taGEtZGUtc29ydGly'
        self.demana('GET', '/?clau=consulta-que-no-ha-de-sortir', capcaleres={'Authorization': 'Basic ' + credencial})
        self.linies_del_registre(4)
        self.assertEqual(len(self.registres()), 2)
        marques = (
            'contingut-que-no-ha-de-sortir',
            'consulta-que-no-ha-de-sortir',
            credencial,
            'que-no-ha-de-sortir',
            CONTRASENYA,
            CLAU['Authorization'].split()[1],
        )
        for text in (self.fitxer.read_text(encoding='utf-8'), self.sortida.getvalue(), self.errors.getvalue()):
            for marca in marques:
                self.assertNotIn(marca, text)

    def test_a_write_that_is_rejected_is_recorded_as_an_error(self):
        self.demana('PUT', ENTRADA, b'{}')
        self.assertEqual(self.demana('PUT', ENTRADA, b'\xff\xfe')[0], 400)
        massa = {**CLAU, 'Content-Length': str(serveix.LIMIT + 1)}
        self.assertEqual(self.demana('PUT', ENTRADA, b'{}', capcaleres=massa)[0], 413)
        self.assertEqual(
            [
                (r['accio'], r['resultat'], r['estat'], r['abans_sha256'], r['despres_sha256'], r['mida'])
                for r in self.registres()[1:]
            ],
            [('desa', 'error', 400, sha(b'{}'), None, None), ('desa', 'error', 413, sha(b'{}'), None, None)],
        )
        self.assertEqual((self.dades / 'M05' / 'entrada.json').read_bytes(), b'{}')

    def test_reading_and_asking_without_a_credential_leave_no_record(self):
        self.demana('PUT', ENTRADA, b'{}')
        self.assertEqual(self.demana('GET', '/')[0], 200)
        self.assertEqual(self.demana('GET', serveix.ESTAT)[0], 200)
        self.assertEqual(self.demana('GET', ENTRADA)[0], 200)
        # Sense credencial: el que fa un navegador abans de preguntar-la. No és cap intent.
        self.assertEqual(self.demana('GET', '/', capcaleres={})[0], 401)
        self.assertEqual(self.demana('PUT', ENTRADA, b'{"a": 1}', capcaleres={})[0], 401)
        # Fora de la llista tancada no hi ha cap fitxer de l’expedient sobre el qual actuar.
        self.assertEqual(self.demana('PUT', serveix.API + 'M99/entrada.json', b'{}')[0], 404)
        self.assertEqual([registre['accio'] for registre in self.registres()], ['desa'])

    def test_what_cannot_be_recorded_is_not_done(self):
        self.demana('PUT', ENTRADA, b'{"abans": 1}')
        # El registre deixa de poder-se escriure: on hi havia el fitxer ara hi ha una carpeta.
        self.fitxer.rename(self.fitxer.with_name('registre-vell.jsonl'))
        self.fitxer.mkdir()
        estat, capcaleres, cos = self.demana('PUT', ENTRADA, b'{"despres": 2}')
        self.assertEqual((estat, capcaleres['X-Error-Code']), (500, 'AUD-500'))
        self.assertNotIn('.auditoria', cos.decode('utf-8'))
        self.assertEqual(self.demana('DELETE', ENTRADA)[0], 500)
        self.assertEqual(self.demana('DELETE', serveix.API)[0], 500)
        self.assertEqual((self.dades / 'M05' / 'entrada.json').read_bytes(), b'{"abans": 1}')
        self.assertEqual([fitxer.name for fitxer in (self.dades / 'M05').iterdir()], ['entrada.json'])
        # Qui vol entrar amb una credencial dolenta rep la mateixa resposta, encara que no en quedi constància.
        self.assertEqual(self.demana('GET', '/', capcaleres=DOLENTA)[0], 401)
        # No queda en silenci: surt per la sortida d’errors i a les mètriques, sense dir on és el fitxer.
        avisos = [json.loads(linia) for linia in self.errors.getvalue().splitlines()]
        self.assertEqual(len(avisos), 4)
        self.assertEqual(
            {(avis['level'], avis['error_code'], avis['operation']) for avis in avisos},
            {('ERROR', 'AUD-500', 'auditoria')},
        )
        metriques = self.demana('GET', serveix.METRIQUES)[2].decode('utf-8')
        self.assertIn('cedial_errors_registre_total{desti="auditoria"} 4\n', metriques)

    def test_a_write_that_fails_after_its_record_gets_a_second_record_that_says_so(self):
        # On hauria d’anar el fitxer hi ha una carpeta: l’escriptura es pot preparar, però no acabar.
        (self.dades / 'M05' / 'entrada.json').mkdir()
        estat, capcaleres, _ = self.demana('PUT', ENTRADA, b'{}')
        self.assertEqual((estat, capcaleres['X-Error-Code']), (500, 'DAD-500'))
        registres = self.registres()
        self.assertEqual(
            [(r['accio'], r['resultat'], r['estat']) for r in registres], [('desa', 'ok', 200), ('desa', 'error', 500)]
        )
        self.assertEqual({registre['correlation_id'] for registre in registres}, {capcaleres['X-Correlation-ID']})
        self.assertEqual(sorted(fitxer.name for fitxer in (self.dades / 'M05').iterdir()), ['entrada.json'])

    def test_a_server_that_starts_again_continues_the_chain(self):
        self.demana('PUT', ENTRADA, b'1')
        self.demana('PUT', ENTRADA, b'2')
        self.demana('PUT', ENTRADA, b'3', servidor=self.engega())
        registres = self.registres()
        self.assertEqual([registre['n'] for registre in registres], [1, 2, 3])
        self.assertEqual(registres[2]['anterior'], registres[1]['empremta'])
        self.assertEqual(auditoria.comprova(self.fitxer), (3, registres[2]['empremta']))

    def test_the_service_does_not_start_over_a_record_it_cannot_continue(self):
        self.demana('PUT', ENTRADA, b'1')
        bona = self.fitxer.read_bytes()
        for final in (b'{"n": 2, "mig', b'no es cap registre\n', b'{"n":7}\n'):
            with self.subTest(final):
                self.fitxer.write_bytes(bona + final)
                with self.assertRaises(auditoria.ErrorAuditoria):
                    auditoria.Auditoria(self.dades)
        sortida, errors = io.StringIO(), io.StringIO()
        with (
            # Si el servidor arribés a engegar-se, la prova ha de fallar i no quedar-se servint.
            mock.patch.object(serveix.Servidor, 'serve_forever', side_effect=KeyboardInterrupt),
            mock.patch.object(serveix.signal, 'signal'),
            contextlib.redirect_stdout(sortida),
            contextlib.redirect_stderr(errors),
        ):
            codi = serveix.main(['--lloc', str(self.tmp / 'lloc'), '--dades', str(self.dades), '--port', '0'])
        self.assertEqual((codi, sortida.getvalue()), (2, ''))
        (linia,) = (json.loads(text) for text in errors.getvalue().splitlines())
        self.assertEqual((linia['error_code'], linia['operation']), ('ENG-001', 'servei.engega'))
        self.assertIn('auditoria', linia['message'])

    def test_the_audit_folder_is_out_of_reach_of_the_api(self):
        self.demana('PUT', ENTRADA, b'{}')
        for metode, cos in (('GET', None), ('PUT', b'{}'), ('DELETE', None)):
            self.assertEqual(self.demana(metode, serveix.API + '.auditoria/registre.jsonl', cos)[0], 404)
        self.assertEqual(self.demana('GET', '/.auditoria/registre.jsonl')[0], 404)
        self.assertNotIn('auditoria', self.demana('GET', serveix.ESTAT)[2].decode('utf-8'))
        # Buidar l’expedient no buida el registre del que s’hi ha fet.
        self.assertEqual(self.demana('DELETE', serveix.API)[0], 200)
        self.assertEqual([registre['accio'] for registre in self.registres()], ['desa', 'buida'])

    def test_each_record_is_also_a_line_of_the_log_marked_as_audit(self):
        self.demana('PUT', ENTRADA, b'{}')
        linies = self.linies_del_registre(2)
        (copia,) = (linia for linia in linies if linia.get('audit'))
        (registre,) = self.registres()
        self.assertEqual((copia['audit'], copia['level'], copia['operation']), (True, 'INFO', 'auditoria'))
        for camp in (
            'n',
            'accio',
            'recurs',
            'resultat',
            'despres_sha256',
            'mida',
            'anterior',
            'empremta',
            'correlation_id',
        ):
            self.assertEqual(copia[camp], registre[camp], camp)
        self.assertEqual((copia['status'], copia['user_id']), (200, USUARI))
        # L’adreça de qui es connecta només és al fitxer d’auditoria: al registre del servei no hi surt mai.
        self.assertNotIn('origen', copia)
        self.assertNotIn('127.0.0.1', self.sortida.getvalue())

    def test_the_metrics_say_how_many_records_there_are(self):
        self.demana('PUT', ENTRADA, b'1')
        self.demana('GET', '/', capcaleres=DOLENTA)
        metriques = self.demana('GET', serveix.METRIQUES)[2].decode('utf-8')
        self.assertIn('\ncedial_auditoria_registres 2\n', metriques)
        self.assertIn('\ncedial_errors_registre_total{desti="auditoria"} 0\n', metriques)
        self.assertIn('\ncedial_errors_registre_total{desti="log"} 0\n', metriques)


class RegistreQueNoEsPotEscriureTests(unittest.TestCase):
    def test_a_log_that_cannot_be_written_is_said_and_counted(self):
        class Plena(io.StringIO):
            """Una sortida on ja no es pot escriure, com un disc ple."""

            def write(self, text):
                raise OSError(28, 'No space left on device')

        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        errors = io.StringIO()
        registre = serveix.Registre(Plena(), 'proves', 'v-prova', 'INFO', errors)
        servidor = engega(self.addCleanup, lloc_de_prova(Path(carpeta.name) / 'lloc'), registre=registre)
        # La petició es respon igualment.
        self.assertEqual(demana(servidor, 'GET', '/')[0], 200)
        (avis,) = (json.loads(linia) for linia in espera(lambda: errors.getvalue().splitlines()))
        self.assertEqual((avis['level'], avis['error_code'], avis['operation']), ('ERROR', 'REG-001', 'lloc.llegeix'))
        metriques = demana(servidor, 'GET', serveix.METRIQUES)[2].decode('utf-8')
        self.assertIn('\ncedial_errors_registre_total{desti="log"} 1\n', metriques)


if __name__ == '__main__':
    unittest.main()
