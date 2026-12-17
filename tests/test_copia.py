"""La còpia i la restauració de l’expedient: el treball no es perd i una còpia dolenta no escriu res (RF-030, RNF-011).

`python portal/copia.py` desa totes les carpetes de l’expedient en un zip amb un manifest d’empremtes (`desa`), el
comprova (`comprova`) i el restaura deixant les carpetes exactament com diu el manifest (`restaura`), contra una
carpeta o contra l’adreça d’un servei (CA-030). Una còpia que no encaixa amb el seu manifest, o que porta res de
fora de la llista tancada de carpetes (RN-014), no escriu res; una restauració que falla a mitges torna a deixar el
que hi havia. Es prova amb carpetes de veritat i amb un servidor de veritat, amb contrasenya, auditoria i límits.
"""

import contextlib
import hashlib
import io
import itertools
import json
import os
import secrets
import socket
import subprocess
import sys
import tempfile
import tracemalloc
import unittest
import warnings
import zipfile
from pathlib import Path
from unittest import mock

from servidor_de_prova import CLAU, CONTRASENYA, USUARI, credencial_de_prova, engega, lloc_de_prova

from portal import auditoria, copia, serveix

ROOT = Path(__file__).resolve().parents[1]
# Les variables d’entorn d’on l’ordre treu la credencial: l’usuari i la contrasenya del servidor de prova.
ENTORN = {serveix.USUARI: USUARI, serveix.CONTRASENYA: CONTRASENYA}
# Tot el que hi pot haver a l’expedient: la llista tancada, com a «carpeta/fitxer».
RUTES = sorted(carpeta + '/' + nom for carpeta, noms in serveix.CARPETES.items() for nom in noms)
# Un expedient petit amb el que una còpia no pot espatllar: accents, salts de línia de Windows, un fitxer buit, una
# marca d’ordre d’octets, una barra invertida i un caràcter de quatre octets.
EXPEDIENT = {
    'formulari/formulari.json': '{"nom": "Aplicació d’assaig", "notes": "àèéíòóú ç·l"}\n'.encode(),
    'formulari/pendent-de-revisio.txt': b'',
    'revisio/revisio.json': b'{"estat": "en curs"}',
    'M00/entrada.json': b'{"a": 1}\r\n',
    'M05/entrada.json': b'{"modul": "M05"}\n',
    'M05/resultat.json': '{"classe": "IIa", "motiu": "regla 11 \\u2014 «a»"}\n'.encode(),
    'M05/informe.md': '# Informe\r\n\r\nUna línia amb «cometes», un tabulador\ti una cara 🙂.\n'.encode(),
    'M18/resum.txt': b'\xef\xbb\xbfcomen\xc3\xa7a amb la marca d\xe2\x80\x99ordre d\xe2\x80\x99octets\n',
}
# El que hi ha en un destí abans de restaurar-hi: cap d’aquests fitxers no és igual a la còpia.
ABANS = {
    'formulari/formulari.json': b'{"nom": "el que hi havia"}',
    'M05/entrada.json': b'{"abans": true}',
    'M07/resum.txt': 'només era aquí\n'.encode(),
}


def sha(dades):
    return hashlib.sha256(dades).hexdigest()


def omple(carpeta, fitxers):
    """Posa aquests fitxers (ruta → octets) en una carpeta, que queda creada encara que no n’hi hagi cap."""
    carpeta.mkdir(parents=True, exist_ok=True)
    for ruta, dades in fitxers.items():
        (carpeta / ruta).parent.mkdir(parents=True, exist_ok=True)
        (carpeta / ruta).write_bytes(dades)
    return carpeta


def arbre(carpeta):
    """Tot el que hi ha sota una carpeta, també les subcarpetes buides: per saber si s’hi ha escrit res."""
    return {
        cami.relative_to(carpeta).as_posix(): cami.read_bytes() if cami.is_file() else None
        for cami in sorted(carpeta.rglob('*'))
    }


def expedient(carpeta):
    """Els fitxers que hi ha sota una carpeta de dades, ruta → octets. El registre d’auditoria no n’és part."""
    return {
        ruta: dades
        for ruta, dades in arbre(carpeta).items()
        if dades is not None and not ruta.startswith(auditoria.CARPETA + '/')
    }


def executa(*arguments, entorn=ENTORN):
    """Executa l’ordre com des de la línia d’ordres, amb aquestes variables de credencial i cap més.

    Torna el codi de sortida, el que ha escrit per la sortida i el que ha escrit per la sortida d’errors.
    """
    sortida, errors = io.StringIO(), io.StringIO()
    with mock.patch.dict(os.environ), contextlib.redirect_stdout(sortida), contextlib.redirect_stderr(errors):
        for nom in ENTORN:
            os.environ.pop(nom, None)
        os.environ.update(entorn)
        codi = copia.main([str(argument) for argument in arguments])
    return codi, sortida.getvalue(), errors.getvalue()


def entrades(fitxer):
    """Les entrades d’un zip, en ordre: [(nom, octets)]."""
    with zipfile.ZipFile(fitxer) as arxiu:
        return [(info.filename, arxiu.read(info)) for info in arxiu.infolist()]


def escriu_zip(fitxer, parells, compressio=zipfile.ZIP_DEFLATED):
    """Escriu un zip amb aquestes entrades tal qual: també les que una còpia bona no porta mai."""
    fitxer.parent.mkdir(parents=True, exist_ok=True)
    with warnings.catch_warnings():
        # Dues entrades amb el mateix nom: zipfile n’avisa, i és justament el que es vol provar.
        warnings.simplefilter('ignore', UserWarning)
        with zipfile.ZipFile(fitxer, 'w', compressio) as arxiu:
            for nom, dades in parells:
                arxiu.writestr(nom, dades)
    return fitxer


def retoca(octets, marques=None, compressio=None):
    """Canvia, a totes les capçaleres d’un zip, les marques o la manera de comprimir que hi diu cada entrada."""
    retocat = bytearray(octets)
    # La capçalera de cada entrada i la del directori: la signatura, i on hi ha les marques i la compressió.
    for signatura, on_marques, on_compressio in ((b'PK\x03\x04', 6, 8), (b'PK\x01\x02', 8, 10)):
        inici = retocat.find(signatura)
        while inici >= 0:
            if marques is not None:
                retocat[inici + on_marques : inici + on_marques + 2] = marques.to_bytes(2, 'little')
            if compressio is not None:
                retocat[inici + on_compressio : inici + on_compressio + 2] = compressio.to_bytes(2, 'little')
            inici = retocat.find(signatura, inici + 4)
    return bytes(retocat)


def manifest_de(contingut):
    """El manifest que toca a una còpia amb aquests fitxers (ruta → octets)."""
    return {
        'format': 'cedial-copia-1.0',
        'creada': '2026-12-14T12:00:00Z',
        'origen': 'prova',
        'fitxers': [
            {'ruta': ruta, 'mida': len(dades), 'sha256': sha(dades)} for ruta, dades in sorted(contingut.items())
        ],
    }


def parells(contingut, manifest=None):
    """Les entrades d’una còpia feta a mà: el manifest que es digui, o el que toca, i una entrada per fitxer."""
    text = json.dumps(manifest_de(contingut) if manifest is None else manifest)
    return [('manifest.json', text.encode()), *(('dades/' + ruta, dades) for ruta, dades in sorted(contingut.items()))]


def disc_ple(*_):
    raise OSError(28, 'No space left on device')


@contextlib.contextmanager
def disc_que(fa):
    """Mentre dura, cada escriptura a les carpetes passa per `fa(número, octets)`: torna el que s’escriu, o falla.

    La primera escriptura és la 1. No simula la restauració: fa fallar el disc on escriuen el servidor i l’ordre.
    """
    de_veritat, numero = serveix.Magatzem.desa, itertools.count(1)

    def desa(magatzem, fitxer, dades, anota=None):
        return de_veritat(magatzem, fitxer, fa(next(numero), dades), anota)

    with mock.patch.object(serveix.Magatzem, 'desa', desa):
        yield


@contextlib.contextmanager
def tallada_a(classe, *quines):
    """Mentre dura, qui executa l’ordre la talla (Ctrl-C) just quan anava a escriure els fitxers número `quines`.

    Compta el que l’ordre escriu al destí, sigui una carpeta (`copia.Carpeta`) o un servei (`copia.Servei`).
    """
    de_veritat, numero = classe.desa, itertools.count(1)

    def desa(lloc, ruta, octets):
        if next(numero) in quines:
            raise KeyboardInterrupt
        return de_veritat(lloc, ruta, octets)

    with mock.patch.object(classe, 'desa', desa):
        yield


class AmbCarpetes(unittest.TestCase):
    """Una carpeta amb un expedient, i servidors de veritat sobre la carpeta de dades que es digui."""

    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.tmp = Path(carpeta.name)
        self.origen = omple(self.tmp / 'origen', EXPEDIENT)
        self.copia = self.tmp / 'copia.zip'
        self.lloc = lloc_de_prova(self.tmp / 'lloc')

    def desa(self, origen=None):
        """Fa la còpia de l’expedient d’origen amb l’ordre i en torna el fitxer."""
        codi, _, errors = executa('desa', '--origen', origen or self.origen, '--sortida', self.copia)
        self.assertEqual((codi, errors), (0, ''))
        return self.copia

    def servidor(self, dades, **opcions):
        """Engega un servidor amb contrasenya, auditoria i límits sobre una carpeta de dades. En torna l’adreça."""
        servidor = engega(
            self.addCleanup,
            self.lloc,
            credencial=credencial_de_prova(),
            magatzem=serveix.Magatzem(dades),
            auditoria=auditoria.Auditoria(dades),
            **opcions,
        )
        # El darrer servidor engegat, per a la prova que l’ha d’aturar a mitges.
        self.engegat = servidor
        return 'http://127.0.0.1:%d' % servidor.server_address[1]

    def registres(self, dades):
        """Els registres d’auditoria que ha deixat el servidor d’aquesta carpeta de dades."""
        fitxer = auditoria.fitxer_de(dades)
        if not fitxer.is_file():
            return []
        return [json.loads(linia) for linia in fitxer.read_text(encoding='utf-8').splitlines()]


class CopiaTests(AmbCarpetes):
    def test_the_copy_holds_every_file_and_a_manifest_with_its_fingerprint(self):
        # El que hi ha a la carpeta i no és de la llista tancada no entra a la còpia: ni el registre d’auditoria.
        de_fora = {'.auditoria/registre.jsonl': b'{}\n', 'M05/esborrany.txt': b'no', 'M99/entrada.json': b'{}'}
        omple(self.origen, {**de_fora, 'solt.txt': b'no'})
        abans = arbre(self.origen)
        codi, sortida, errors = executa('desa', '--origen', self.origen, '--sortida', self.copia)
        self.assertEqual((codi, errors), (0, ''))
        self.assertIn(f'{len(EXPEDIENT)} fitxers', sortida)
        contingut = dict(entrades(self.copia))
        self.assertEqual(sorted(contingut), sorted(['manifest.json', *('dades/' + ruta for ruta in EXPEDIENT)]))
        for ruta, dades in EXPEDIENT.items():
            self.assertEqual(contingut['dades/' + ruta], dades, ruta)
        manifest = json.loads(contingut['manifest.json'].decode('utf-8'))
        self.assertEqual(sorted(manifest), ['creada', 'fitxers', 'format', 'origen'])
        self.assertEqual(manifest['format'], 'cedial-copia-1.0')
        self.assertRegex(manifest['creada'], r'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$')
        self.assertEqual(manifest['origen'], str(self.origen))
        # La ruta, la mida i l’empremta de cada fitxer, per ordre de ruta.
        self.assertEqual(manifest['fitxers'], manifest_de(EXPEDIENT)['fitxers'])
        # Fer la còpia no toca l’origen: ni hi crea les carpetes que no hi eren.
        self.assertEqual(arbre(self.origen), abans)
        # I no en trepitja cap altra: una còpia que ja existeix es queda com estava.
        feta = self.copia.read_bytes()
        (self.origen / 'M00' / 'entrada.json').write_bytes(b'{"a": 2}')
        codi, sortida, errors = executa('desa', '--origen', self.origen, '--sortida', self.copia)
        self.assertEqual((codi, sortida), (2, ''))
        self.assertIn('ja existeix', errors)
        self.assertEqual(self.copia.read_bytes(), feta)

    def test_the_copy_is_the_same_from_a_folder_and_from_a_server(self):
        de_la_carpeta = self.desa()
        adreca = self.servidor(self.origen)
        del_servidor = self.tmp / 'del-servidor.zip'
        codi, sortida, errors = executa('desa', '--origen', adreca + '/', '--sortida', del_servidor)
        self.assertEqual((codi, errors), (0, ''))
        self.assertIn(f'{len(EXPEDIENT)} fitxers', sortida)
        una, altra = entrades(de_la_carpeta), entrades(del_servidor)
        self.assertEqual([nom for nom, _ in una], [nom for nom, _ in altra])
        # Els mateixos fitxers, octet a octet, i les mateixes empremtes al manifest.
        self.assertEqual(una[1:], altra[1:])
        self.assertEqual(dict(altra[1:]), {'dades/' + ruta: dades for ruta, dades in EXPEDIENT.items()})
        manifests = [json.loads(dades.decode('utf-8')) for (_, dades), *_ in (una, altra)]
        self.assertEqual(manifests[0]['fitxers'], manifests[1]['fitxers'])
        # D’on ve cada còpia: la carpeta o l’adreça, tal com s’han dit.
        self.assertEqual([manifest['origen'] for manifest in manifests], [str(self.origen), adreca])
        # Fer la còpia només llegeix: al servidor no hi queda cap acció anotada.
        self.assertEqual(self.registres(self.origen), [])

    def test_a_restored_copy_is_byte_for_byte_what_was_stored(self):
        self.desa()
        desti = omple(self.tmp / 'desti', {})
        codi, sortida, errors = executa('restaura', '--copia', self.copia, '--desti', desti)
        self.assertEqual((codi, errors), (0, ''))
        self.assertIn(f'{len(EXPEDIENT)} fitxers', sortida)
        self.assertEqual(expedient(desti), EXPEDIENT)
        # I contra un servei, per la mateixa API que fan servir les pàgines.
        dades = self.tmp / 'servei'
        adreca = self.servidor(dades)
        codi, sortida, errors = executa('restaura', '--copia', self.copia, '--desti', adreca)
        self.assertEqual((codi, errors), (0, ''))
        self.assertIn(f'{len(EXPEDIENT)} fitxers', sortida)
        self.assertEqual(expedient(dades), EXPEDIENT)
        # Per això queda dit a l’auditoria qui ha restaurat i què: un buidat i una escriptura per fitxer.
        registres = self.registres(dades)
        self.assertEqual(
            [(registre['accio'], registre['recurs']) for registre in registres],
            [('buida', '*'), *(('desa', ruta) for ruta in sorted(EXPEDIENT))],
        )
        self.assertEqual({(registre['actor'], registre['resultat']) for registre in registres}, {(USUARI, 'ok')})
        # Totes les peticions d’una restauració porten un mateix identificador, que l’ordre diu en acabar.
        (correlacio,) = {registre['correlation_id'] for registre in registres}
        self.assertRegex(correlacio, r'^copia-[0-9a-f]{16}$')
        self.assertIn(correlacio, sortida)
        # La còpia del que s’ha restaurat torna a ser la mateixa còpia.
        tornada = self.tmp / 'tornada.zip'
        self.assertEqual(executa('desa', '--origen', adreca, '--sortida', tornada)[0], 0)
        self.assertEqual(entrades(tornada)[1:], entrades(self.copia)[1:])

    def test_an_altered_copy_is_refused_and_nothing_is_written(self):
        bona = entrades(self.desa())
        ruta = 'M05/resultat.json'
        # Algú ha canviat un fitxer de dins de la còpia, i el manifest diu el que hi havia.
        alterada = escriu_zip(
            self.tmp / 'alterada.zip',
            [(nom, dades.replace(b'IIa', b'III') if nom == 'dades/' + ruta else dades) for nom, dades in bona],
        )
        self.assertNotEqual(entrades(alterada), bona)
        desti = omple(self.tmp / 'desti', ABANS)
        dades = omple(self.tmp / 'servei', ABANS)
        adreca = self.servidor(dades)
        abans = arbre(self.tmp)
        codi, sortida, errors = executa('comprova', alterada)
        self.assertEqual((codi, sortida), (1, ''))
        self.assertIn(ruta, errors)
        for on in (desti, adreca):
            with self.subTest(desti=on):
                # Amb --substitueix: l’únic que impedeix escriure és que la còpia no és bona.
                codi, sortida, errors = executa('restaura', '--copia', alterada, '--desti', on, '--substitueix')
                self.assertEqual((codi, sortida), (1, ''))
                self.assertIn(ruta, errors)
                self.assertIn('No s’ha escrit res', errors)
        # Ni a la carpeta ni al servei no s’ha tocat res, i al servei no s’hi ha arribat a demanar cap canvi.
        self.assertEqual(arbre(self.tmp), abans)
        self.assertEqual(self.registres(dades), [])

    def test_a_damaged_copy_is_refused_and_nothing_is_written(self):
        contingut = {'M05/entrada.json': b'{"sense": "comprimir"}', 'revisio/revisio.json': b'{}'}
        sencera = escriu_zip(self.tmp / 'sencera.zip', parells(contingut), zipfile.ZIP_STORED).read_bytes()
        casos = {
            # Un octet canviat dins del zip: ni la suma de control del zip ni l’empremta del manifest no hi encaixen.
            'un octet canviat': sencera.replace(b'{"sense"', b'{"sensa"'),
            'tallada': sencera[: len(sencera) // 2],
            'no és cap zip': b'aix\xc3\xb2 no \xc3\xa9s cap c\xc3\xb2pia',
            'buida': b'',
            # Zips preparats: entrades que es diuen xifrades, o comprimides d’una manera que l’ordre no fa servir.
            'xifrada': retoca(sencera, marques=1),
            'comprimida d’una altra manera': retoca(sencera, compressio=zipfile.ZIP_LZMA),
            # Un zip sencer i amb el manifest que toca, però comprimit d’una manera que no té límit en desplegar-se.
            'ben feta, amb una compressió que no és la de la còpia': escriu_zip(
                self.tmp / 'bzip2.zip', parells(contingut), zipfile.ZIP_BZIP2
            ).read_bytes(),
        }
        self.assertNotEqual(casos['un octet canviat'], sencera)
        desti = omple(self.tmp / 'desti', ABANS)
        for nom, octets in casos.items():
            with self.subTest(nom):
                malmesa = self.tmp / 'malmesa.zip'
                malmesa.write_bytes(octets)
                self.assertEqual(executa('comprova', malmesa)[0], 1)
                codi, sortida, errors = executa('restaura', '--copia', malmesa, '--desti', desti, '--substitueix')
                self.assertEqual((codi, sortida), (1, ''))
                self.assertIn('No s’ha escrit res', errors)
                self.assertEqual(expedient(desti), ABANS)

    def test_a_copy_with_a_huge_entry_is_refused_without_holding_it_in_memory(self):
        un = b'{"a": 1}'
        # El manifest diu vuit octets. L’entrada, comprimida, no arriba a cent mil, i se’n despleguen 64 milions.
        enorme = escriu_zip(
            self.tmp / 'enorme.zip',
            parells({'M05/entrada.json': bytes(64 * serveix.LIMIT)}, manifest_de({'M05/entrada.json': un})),
        )
        self.assertLess(enorme.stat().st_size, 100_000)
        desti = omple(self.tmp / 'desti', ABANS)
        tracemalloc.start()
        self.addCleanup(tracemalloc.stop)
        codi, sortida, errors = executa('restaura', '--copia', enorme, '--desti', desti, '--substitueix')
        _, maxim = tracemalloc.get_traced_memory()
        self.assertEqual((codi, sortida), (1, ''))
        self.assertIn('M05/entrada.json', errors)
        self.assertIn('No s’ha escrit res', errors)
        self.assertEqual(expedient(desti), ABANS)
        # Una mida falsa no pot esgotar la memòria: de l’entrada no se n’ha arribat a tenir ni una desena part.
        self.assertLess(maxim, 6 * serveix.LIMIT)

    def test_a_copy_with_a_file_out_of_the_list_is_refused(self):
        un = b'{"a": 1}'
        bo = {'M05/entrada.json': un, 'revisio/revisio.json': b'{}'}
        manifest = manifest_de(bo)

        def canviat(**camps):
            """El manifest bo amb el que diu del primer fitxer (M05/entrada.json) canviat."""
            primer, *resta = manifest['fitxers']
            return {**manifest, 'fitxers': [{**primer, **camps}, *resta]}

        # Què porta cada còpia i què n’ha de dir l’ordre: el fitxer o l’entrada que no hi encaixa.
        casos = {
            'una carpeta que no és de la llista': (parells({**bo, 'M99/entrada.json': un}), 'M99/entrada.json'),
            'un fitxer que no és de la seva carpeta': (parells({**bo, 'M05/formulari.json': un}), 'M05/formulari.json'),
            'una ruta que surt de les carpetes': (parells({**bo, '../fora.json': un}), '../fora.json'),
            'una ruta que surt i torna a entrar': (parells({**bo, 'M05/../M06/entrada.json': un}), 'M05/../M06'),
            'una ruta més avall': (parells({**bo, 'M05/sota/entrada.json': un}), 'M05/sota/entrada.json'),
            'una ruta des de l’arrel': (parells({**bo, '/M05/entrada.json': un}), '/M05/entrada.json'),
            'el registre d’auditoria': (parells({**bo, '.auditoria/registre.jsonl': b'{}\n'}), '.auditoria'),
            'una entrada de més': ([*parells(bo), ('dades/M05/resum.txt', b'de mes')], 'dades/M05/resum.txt'),
            'una entrada de més, fora de dades': ([*parells(bo), ('notes.txt', b'de mes')], 'notes.txt'),
            'una carpeta com a entrada': ([*parells(bo), ('dades/M06/', b'')], 'dades/M06/'),
            'una entrada repetida': ([*parells(bo), ('dades/M05/entrada.json', un)], 'dades/M05/entrada.json'),
            'dos manifests': ([*parells(bo), ('manifest.json', b'{}')], 'manifest.json'),
            'un fitxer dit dues vegades': (
                parells(bo, {**manifest, 'fitxers': [*manifest['fitxers'], manifest['fitxers'][0]]}),
                'M05/entrada.json',
            ),
            'un fitxer que el manifest diu i no hi és': (parells(bo)[:1] + parells(bo)[2:], 'M05/entrada.json'),
            'una mida falsa, més petita': (parells(bo, canviat(mida=len(un) - 1)), 'M05/entrada.json'),
            'una mida falsa, més gran': (parells(bo, canviat(mida=len(un) + 1)), 'M05/entrada.json'),
            'una mida que no és un nombre': (parells(bo, canviat(mida=str(len(un)))), 'manifest'),
            'una mida que és cert o fals': (parells(bo, canviat(mida=True)), 'manifest'),
            'una mida negativa': (parells(bo, canviat(mida=-1)), 'manifest'),
            'una empremta que no ho és': (parells(bo, canviat(sha256='no')), 'manifest'),
            'una empremta que no és la del fitxer': (parells(bo, canviat(sha256=sha(b'un altre'))), 'M05/entrada.json'),
            'un camp de més a un fitxer': (parells(bo, canviat(desti='/etc/passwd')), 'manifest'),
            'un fitxer massa gran': (
                parells({**bo, 'M06/entrada.json': b' ' * (serveix.LIMIT + 1)}),
                'M06/entrada.json',
            ),
            'un fitxer que no és text': (parells({**bo, 'M06/entrada.json': b'\xff\xfe'}), 'M06/entrada.json'),
            'un altre format': (parells(bo, {**manifest, 'format': 'cedial-copia-2.0'}), 'cedial-copia-1.0'),
            'un manifest sense fitxers': (parells(bo, {'format': 'cedial-copia-1.0'}), 'manifest'),
            'un manifest que no és cap objecte': (parells(bo, [manifest]), 'manifest'),
            'un manifest amb fitxers que no són cap llista': (parells(bo, {**manifest, 'fitxers': {}}), 'manifest'),
            'un manifest que no és JSON': ([('manifest.json', b'{no'), *parells(bo)[1:]], 'manifest'),
            'un manifest massa enrevessat': ([('manifest.json', b'[' * 200_000), *parells(bo)[1:]], 'manifest'),
            'cap manifest': (parells(bo)[1:], 'manifest.json'),
        }
        copies = {}
        for numero, (nom, (contingut, _)) in enumerate(casos.items()):
            copies[nom] = escriu_zip(self.tmp / 'copies' / f'{numero}.zip', contingut)
        desti = omple(self.tmp / 'on' / 'desti', ABANS)
        abans = arbre(self.tmp)
        for nom, (_, motiu) in casos.items():
            with self.subTest(nom):
                codi, sortida, errors = executa('comprova', copies[nom])
                self.assertEqual((codi, sortida), (1, ''))
                self.assertIn(motiu, errors)
                codi, sortida, errors = executa('restaura', '--copia', copies[nom], '--desti', desti, '--substitueix')
                self.assertEqual((codi, sortida), (1, ''))
                self.assertIn(motiu, errors)
                self.assertIn('No s’ha escrit res', errors)
        # Res no s’ha escrit: ni al destí, ni al costat (on aniria a parar «../fora.json»), ni enlloc més.
        self.assertEqual(arbre(self.tmp), abans)
        # I la còpia bona de la qual surten totes aquestes sí que es pot restaurar.
        bona = escriu_zip(self.tmp / 'bona.zip', parells(bo))
        self.assertEqual(executa('restaura', '--copia', bona, '--desti', desti, '--substitueix')[0], 0)
        self.assertEqual(expedient(desti), bo)

    def test_a_destination_with_files_is_not_replaced_unless_asked(self):
        self.desa()
        # El que hi ha a la carpeta i no és de l’expedient ni compta ni es toca: el registre d’auditoria, per exemple.
        de_fora = {'.auditoria/registre.jsonl': b'{"n":1}\n', 'M05/notes.txt': b'no es de la llista'}
        desti = omple(self.tmp / 'desti', {**ABANS, **de_fora})
        dades = omple(self.tmp / 'servei', ABANS)
        adreca = self.servidor(dades)
        abans = arbre(self.tmp)
        for on in (desti, adreca):
            with self.subTest(desti=on):
                codi, sortida, errors = executa('restaura', '--copia', self.copia, '--desti', on)
                self.assertEqual((codi, sortida), (1, ''))
                # Diu quants fitxers es perdrien i què cal fer si és el que es vol.
                self.assertIn(f'{len(ABANS)} fitxers', errors)
                self.assertIn('--substitueix', errors)
                self.assertIn('No s’ha escrit res', errors)
        self.assertEqual(arbre(self.tmp), abans)
        self.assertEqual(self.registres(dades), [])
        for on in (desti, adreca):
            with self.subTest(desti=on, substitueix=True):
                codi, _, errors = executa('restaura', '--copia', self.copia, '--desti', on, '--substitueix')
                self.assertEqual((codi, errors), (0, ''))
        # El destí és la còpia i res més: el fitxer que només hi era abans (M07/resum.txt) ja no hi és.
        self.assertEqual(expedient(dades), EXPEDIENT)
        self.assertEqual(expedient(desti), {**EXPEDIENT, 'M05/notes.txt': de_fora['M05/notes.txt']})
        self.assertEqual(auditoria.fitxer_de(desti).read_bytes(), de_fora['.auditoria/registre.jsonl'])
        # Una carpeta on només hi ha coses de fora de la llista és un destí buit.
        nomes_de_fora = omple(self.tmp / 'nomes-de-fora', de_fora)
        self.assertEqual(executa('restaura', '--copia', self.copia, '--desti', nomes_de_fora)[0], 0)
        self.assertEqual(expedient(nomes_de_fora), {**EXPEDIENT, 'M05/notes.txt': de_fora['M05/notes.txt']})

    def test_a_restore_that_fails_halfway_puts_back_what_was_there(self):
        self.desa()
        desti = omple(self.tmp / 'desti', ABANS)
        dades = omple(self.tmp / 'servei', ABANS)
        adreca = self.servidor(dades)
        tercer = sorted(EXPEDIENT)[2]
        for on, carpeta in ((desti, desti), (adreca, dades)):
            with self.subTest(desti=on):
                # El disc deixa escriure dos fitxers de la còpia i falla al tercer.
                with disc_que(lambda numero, octets: disc_ple() if numero == 3 else octets):
                    codi, sortida, errors = executa('restaura', '--copia', self.copia, '--desti', on, '--substitueix')
                self.assertEqual((codi, sortida), (1, ''))
                # Diu quin fitxer no s’ha pogut escriure i que s’ha tornat a deixar el que hi havia.
                self.assertIn(tercer, errors)
                self.assertIn('S’ha tornat a deixar el que hi havia', errors)
                self.assertEqual(expedient(carpeta), ABANS)
        # Al servei, tot el que s’ha fet i s’ha desfet ha quedat dit a l’auditoria.
        self.assertEqual(
            [(registre['accio'], registre['resultat']) for registre in self.registres(dades)],
            [
                ('buida', 'ok'),
                ('desa', 'ok'),
                ('desa', 'ok'),
                ('desa', 'error'),
                ('buida', 'ok'),
                *[('desa', 'ok')] * len(ABANS),
            ],
        )

    def test_a_restore_that_does_not_leave_what_the_copy_says_is_undone(self):
        self.desa()
        desti = omple(self.tmp / 'desti', ABANS)
        dades = omple(self.tmp / 'servei', ABANS)
        adreca = self.servidor(dades)
        for on, carpeta in ((desti, desti), (adreca, dades)):
            with self.subTest(desti=on):
                # Totes les escriptures diuen que han anat bé, però al segon fitxer hi queda una altra cosa.
                with disc_que(lambda numero, octets: b'una altra cosa' if numero == 2 else octets):
                    codi, sortida, errors = executa('restaura', '--copia', self.copia, '--desti', on, '--substitueix')
                self.assertEqual((codi, sortida), (1, ''))
                self.assertIn('S’ha tornat a deixar el que hi havia', errors)
                self.assertEqual(expedient(carpeta), ABANS)

    def test_a_restore_that_cannot_go_back_says_which_files_are_missing(self):
        self.desa()
        desti = omple(self.tmp / 'desti', ABANS)
        dades = omple(self.tmp / 'servei', ABANS)
        adreca = self.servidor(dades)
        for on, carpeta in ((desti, desti), (adreca, dades)):
            with self.subTest(desti=on):
                # A partir de la tercera escriptura el disc ja no deixa escriure res: tampoc el que hi havia.
                with disc_que(lambda numero, octets: disc_ple() if numero >= 3 else octets):
                    codi, sortida, errors = executa('restaura', '--copia', self.copia, '--desti', on, '--substitueix')
                self.assertEqual((codi, sortida), (1, ''))
                self.assertNotIn('S’ha tornat a deixar el que hi havia', errors)
                self.assertIn('no s’ha pogut tornar a deixar el que hi havia', errors)
                # És l’únic cas en què el destí no queda ni com estava ni com la còpia: diu quins fitxers hi falten.
                for ruta in ABANS:
                    self.assertIn(ruta, errors)
                self.assertEqual(expedient(carpeta), {})

    def test_a_restore_that_cannot_even_empty_the_destination_says_nothing_has_changed(self):
        self.desa()
        desti = omple(self.tmp / 'desti', ABANS)
        dades = omple(self.tmp / 'servei', ABANS)
        adreca = self.servidor(dades)
        for on, carpeta in ((desti, desti), (adreca, dades)):
            with self.subTest(desti=on):
                # El disc no deixa ni buidar les carpetes: ni restaurant ni tornant enrere no s’arriba a canviar res.
                with mock.patch.object(serveix.Magatzem, 'buida', disc_ple):
                    codi, sortida, errors = executa('restaura', '--copia', self.copia, '--desti', on, '--substitueix')
                self.assertEqual((codi, sortida), (1, ''))
                self.assertIn('buidar', errors)
                # No espanta dient que el destí ha quedat a mitges: ho ha mirat, i hi ha el que hi havia.
                self.assertIn('no hi ha canviat res', errors)
                self.assertNotIn('a mitges', errors)
                self.assertEqual(expedient(carpeta), ABANS)

    def test_a_restore_that_is_interrupted_puts_back_what_was_there(self):
        self.desa()
        desti = omple(self.tmp / 'desti', ABANS)
        dades = omple(self.tmp / 'servei', ABANS)
        adreca = self.servidor(dades)
        for on, carpeta, classe in ((desti, desti, copia.Carpeta), (adreca, dades, copia.Servei)):
            with self.subTest(desti=on):
                # Qui executa l’ordre la talla quan ja ha buidat el destí i hi ha escrit dos fitxers de la còpia.
                with tallada_a(classe, 3):
                    codi, sortida, errors = executa('restaura', '--copia', self.copia, '--desti', on, '--substitueix')
                self.assertEqual((codi, sortida), (1, ''))
                self.assertIn('interromput', errors)
                self.assertIn('S’ha tornat a deixar el que hi havia', errors)
                self.assertEqual(expedient(carpeta), ABANS)

    def test_a_restore_interrupted_twice_says_which_files_are_missing(self):
        self.desa()
        desti = omple(self.tmp / 'desti', ABANS)
        dades = omple(self.tmp / 'servei', ABANS)
        adreca = self.servidor(dades)
        primer, *resta = sorted(ABANS)
        for on, carpeta, classe in ((desti, desti, copia.Carpeta), (adreca, dades, copia.Servei)):
            with self.subTest(desti=on):
                # La talla al tercer fitxer i la torna a tallar quan, desfent-ho, ja s’havia tornat a posar el primer.
                with tallada_a(classe, 3, 5):
                    codi, sortida, errors = executa('restaura', '--copia', self.copia, '--desti', on, '--substitueix')
                self.assertEqual((codi, sortida), (1, ''))
                self.assertNotIn('S’ha tornat a deixar el que hi havia', errors)
                self.assertIn('no s’ha pogut tornar a deixar el que hi havia', errors)
                # Diu els fitxers d’abans que hi falten, i no el que sí que hi ha tornat.
                for ruta in resta:
                    self.assertIn(ruta, errors)
                self.assertNotIn(primer, errors)
                self.assertEqual(expedient(carpeta), {primer: ABANS[primer]})

    def test_a_service_that_goes_away_halfway_leaves_a_list_of_what_may_be_missing(self):
        self.desa()
        dades = omple(self.tmp / 'servei', ABANS)
        adreca = self.servidor(dades)

        def atura(numero, octets):
            # El servei deixa d’atendre mentre desa el segon fitxer: ja no es pot escriure, desfer ni llegir.
            if numero == 2:
                self.engegat.shutdown()
                self.engegat.server_close()
            return octets

        with disc_que(atura):
            codi, sortida, errors = executa('restaura', '--copia', self.copia, '--desti', adreca, '--substitueix')
        self.assertEqual((codi, sortida), (1, ''))
        self.assertIn('no s’ha pogut tornar a deixar el que hi havia', errors)
        # Com que el destí ja no es pot llegir, diu tots els fitxers que hi havia: pot ser que hi faltin tots.
        for ruta in ABANS:
            self.assertIn(ruta, errors)
        self.assertEqual(expedient(dades), {ruta: EXPEDIENT[ruta] for ruta in sorted(EXPEDIENT)[:2]})

    def test_the_writing_end_refuses_by_itself_what_is_out_of_the_list(self):
        # Encara que la comprovació de la còpia fallés: on s’escriu, fora de la llista tancada no s’hi pot escriure.
        desti = omple(self.tmp / 'on' / 'desti', ABANS)
        dades = omple(self.tmp / 'servei', ABANS)
        llocs = {'carpeta': copia.Carpeta(desti), 'servei': copia.Servei(self.servidor(dades), credencial_de_prova())}
        de_fora = ('../fora.json', 'M05/../../fora.json', 'M99/entrada.json', 'M05/formulari.json', '/M05/entrada.json')
        for nom, lloc in llocs.items():
            for ruta in (*de_fora, '.auditoria/registre.jsonl', 'M05/sota/entrada.json', 'M05/entrada.json/', ''):
                with self.subTest(lloc=nom, ruta=ruta):
                    with self.assertRaises(copia.ErrorCopia):
                        lloc.desa(ruta, b'{"de": "fora"}')
        # No hi ha cap fitxer nou enlloc, i els que hi havia són com eren.
        self.assertEqual(expedient(self.tmp / 'on'), {'desti/' + ruta: dades_ for ruta, dades_ in ABANS.items()})
        self.assertEqual(expedient(dades), ABANS)
        self.assertEqual(self.registres(dades), [])
        # I per la mateixa porta sí que hi passa el que és de la llista.
        for nom, lloc in llocs.items():
            with self.subTest(lloc=nom):
                lloc.desa('M05/entrada.json', b'{"de": "dins"}')
        self.assertEqual((desti / 'M05' / 'entrada.json').read_bytes(), b'{"de": "dins"}')
        self.assertEqual((dades / 'M05' / 'entrada.json').read_bytes(), b'{"de": "dins"}')

    def test_a_restore_waits_when_the_server_says_there_have_been_too_many_writes(self):
        self.desa()
        dades = omple(self.tmp / 'servei', ABANS)
        # Quatre escriptures per minut, amb un rellotge que només avança quan l’ordre s’espera.
        self.ara = 1000.0
        adreca = self.servidor(dades, limits=(serveix.Limit(4, 60, lambda: self.ara), serveix.Limit(10, 300)))
        esperes = []

        def espera(segons):
            esperes.append(segons)
            self.ara += segons

        with mock.patch.object(copia.Servei, 'espera', side_effect=espera):
            codi, sortida, errors = executa('restaura', '--copia', self.copia, '--desti', adreca, '--substitueix')
        self.assertEqual(codi, 0, errors)
        self.assertEqual(expedient(dades), EXPEDIENT)
        # Un buidat i vuit fitxers, de quatre en quatre: dues esperes, del temps que ha dit el servei cada vegada.
        self.assertEqual(esperes, [60, 60])
        self.assertIn('60', errors)
        # El que el servei ha refusat no s’havia fet: a l’auditoria cada fitxer hi és una sola vegada.
        self.assertEqual(
            [(registre['accio'], registre['resultat']) for registre in self.registres(dades)],
            [('buida', 'ok'), *[('desa', 'ok')] * len(EXPEDIENT)],
        )

    def test_a_restore_the_server_keeps_refusing_gives_up_and_says_what_is_missing(self):
        self.desa()
        # El rellotge del servidor no avança: per molt que l’ordre s’esperi, la quarta escriptura no passa mai.
        casos = {'el servei diu un minut': (60, copia.INTENTS * 2), 'el servei diu més que la seva finestra': (600, 0)}
        for nom, (finestra, esperes) in casos.items():
            with self.subTest(nom):
                dades = omple(self.tmp / nom, ABANS)
                limits = (serveix.Limit(3, finestra, lambda: 1000.0), serveix.Limit(10, 300))
                adreca = self.servidor(dades, limits=limits)
                with mock.patch.object(copia.Servei, 'espera') as espera:
                    codi, sortida, errors = executa(
                        'restaura', '--copia', self.copia, '--desti', adreca, '--substitueix'
                    )
                self.assertEqual((codi, sortida), (1, ''))
                # S’ha esperat les vegades que toca per a la tercera escriptura i per al buidat de tornar enrere.
                self.assertEqual(espera.call_count, esperes)
                self.assertIn('no s’ha pogut tornar a deixar el que hi havia', errors)
                for ruta in ABANS:
                    self.assertIn(ruta, errors)
                # Hi ha quedat el que s’havia arribat a escriure: els dos primers fitxers de la còpia.
                self.assertEqual(expedient(dades), {ruta: EXPEDIENT[ruta] for ruta in sorted(EXPEDIENT)[:2]})

    def test_a_whole_expedient_and_its_way_back_fit_within_the_write_limit(self):
        # El disseny comptava 80 escriptures per restaurar (un buidat i 79 fitxers) i 160 si calia tornar enrere.
        # Amb els quatre fitxers propis de M19 i els seus quatre de sempre (ADR-012), en són 88 i 176.
        self.assertEqual(len(RUTES), 87)
        self.assertLess(3 * (1 + len(RUTES)), serveix.LIMIT_ESCRIPTURES[0])
        sencer = {ruta: ('{"fitxer": "%s"}\n' % ruta).encode() for ruta in RUTES}
        self.desa(omple(self.tmp / 'sencer', sencer))
        dades = self.tmp / 'servei'
        # Un servidor amb els límits del disseny: 300 escriptures per minut.
        adreca = self.servidor(dades)
        with mock.patch.object(copia.Servei, 'espera') as espera:
            codi, _, errors = executa('restaura', '--copia', self.copia, '--desti', adreca)
            self.assertEqual((codi, errors), (0, ''))
            self.assertEqual(expedient(dades), sencer)
            # Una segona restauració que falla al darrer fitxer i torna enrere: 264 escriptures en total.
            with disc_que(lambda numero, octets: disc_ple() if numero == len(RUTES) else octets):
                codi, _, errors = executa('restaura', '--copia', self.copia, '--desti', adreca, '--substitueix')
            self.assertEqual(codi, 1)
            self.assertIn('S’ha tornat a deixar el que hi havia', errors)
        self.assertEqual(expedient(dades), sencer)
        # En cap moment no ha calgut esperar: el servei no ha refusat res.
        espera.assert_not_called()

    def test_checking_a_copy_writes_nothing(self):
        self.desa()
        dolenta = escriu_zip(self.tmp / 'dolenta.zip', parells({'M99/entrada.json': b'{}'}))
        abans = arbre(self.tmp)
        # No li cal cap destí ni cap credencial: tampoc no mira si les variables hi són totes dues.
        for entorn in (ENTORN, {}, {serveix.USUARI: USUARI}):
            codi, sortida, errors = executa('comprova', self.copia, entorn=entorn)
            self.assertEqual((codi, errors), (0, ''))
            self.assertIn('Còpia correcta', sortida)
            self.assertIn(f'{len(EXPEDIENT)} fitxers', sortida)
        codi, sortida, errors = executa('comprova', dolenta)
        self.assertEqual((codi, sortida), (1, ''))
        self.assertIn('M99/entrada.json', errors)
        # Comprovar no admet cap destí on escriure.
        self.assertEqual(executa('comprova', self.copia, '--desti', self.origen)[0], 2)
        self.assertEqual(arbre(self.tmp), abans)

    def test_the_password_comes_from_the_environment_and_is_never_shown(self):
        adreca = self.servidor(self.origen)
        codi, sortida, errors = executa('desa', '--origen', adreca, '--sortida', self.copia)
        self.assertEqual((codi, errors), (0, ''))
        # Ni a la sortida ni a la còpia: ni la contrasenya ni el que se n’envia al servei.
        escrit = [sortida, errors, *(dades.decode('utf-8') for _, dades in entrades(self.copia))]
        for text in escrit:
            for secret in (CONTRASENYA, CLAU['Authorization'].split()[1]):
                self.assertNotIn(secret, text)
        manifest = json.loads(entrades(self.copia)[0][1].decode('utf-8'))
        self.assertEqual(manifest['origen'], adreca)
        self.assertNotIn(USUARI, json.dumps(manifest))
        # Sense les variables el servei no deixa entrar: l’ordre diu quines calen i no escriu cap còpia.
        nova = self.tmp / 'nova.zip'
        codi, sortida, errors = executa('desa', '--origen', adreca, '--sortida', nova, entorn={})
        self.assertEqual((codi, sortida), (1, ''))
        self.assertIn(serveix.USUARI, errors)
        self.assertIn(serveix.CONTRASENYA, errors)
        # Una contrasenya que no és la del servei: tampoc no surt enlloc.
        dolenta = secrets.token_urlsafe(12)
        entorn = {serveix.USUARI: USUARI, serveix.CONTRASENYA: dolenta}
        codi, sortida, errors = executa('desa', '--origen', adreca, '--sortida', nova, entorn=entorn)
        self.assertEqual((codi, sortida), (1, ''))
        self.assertNotIn(dolenta, errors)
        # Amb només una de les dues variables no es demana res al servei.
        for entorn in ({serveix.USUARI: USUARI}, {serveix.CONTRASENYA: dolenta}):
            codi, sortida, errors = executa('desa', '--origen', adreca, '--sortida', nova, entorn=entorn)
            self.assertEqual((codi, sortida), (2, ''))
            self.assertNotIn(dolenta, errors)
        # Una adreça amb l’usuari i la contrasenya a dins es rebutja, i el que se n’escriu no la repeteix.
        amb_clau = adreca.replace('://', f'://{USUARI}:{dolenta}@')
        casos = [
            ('desa', '--origen', amb_clau, '--sortida', nova),
            ('desa', '--origen', adreca.replace('://', f'://{dolenta}@'), '--sortida', nova),
            ('desa', '--origen', amb_clau.replace('http://', ''), '--sortida', nova),
            ('restaura', '--copia', self.copia, '--desti', amb_clau, '--substitueix'),
            # Tampoc si l’ordre està mal escrita, ni com a opció: la contrasenya no es pot passar per aquí.
            ('desa', amb_clau, '--sortida', nova),
            ('comprova', self.copia, amb_clau),
            ('comprova', amb_clau),
            ('restaura', '--copia', amb_clau, '--desti', self.origen, '--substitueix'),
            ('desa', '--origen', adreca, '--sortida', nova, '--contrasenya', dolenta),
            ('desa', '--origen', adreca, '--sortida', nova, f'--contrasenya={dolenta}'),
        ]
        for arguments in casos:
            with self.subTest(arguments=arguments[:2]):
                codi, sortida, errors = executa(*arguments)
                self.assertEqual((codi, sortida), (2, ''))
                self.assertNotIn(dolenta, errors)
        # Ni tan sols si s’ha posat on anava el nom de la còpia, que així no es pot escriure.
        codi, sortida, errors = executa('desa', '--origen', self.origen, '--sortida', amb_clau)
        self.assertEqual((codi, sortida), (1, ''))
        self.assertNotIn(dolenta, errors)
        self.assertFalse(nova.exists())
        self.assertEqual(expedient(self.origen), EXPEDIENT)
        # Al servei només hi ha arribat un intent amb una credencial dolenta: el de la contrasenya equivocada.
        self.assertEqual([registre['accio'] for registre in self.registres(self.origen)], ['autenticacio_fallida'])

    def test_what_cannot_be_copied_whole_is_not_copied(self):
        ruta = 'M05/entrada.json'
        casos = {'un fitxer que no és text': b'\xff\xfe', 'un fitxer massa gran': b' ' * (serveix.LIMIT + 1)}
        for nom, dades in casos.items():
            with self.subTest(nom):
                origen = omple(self.tmp / nom, {**EXPEDIENT, ruta: dades})
                codi, sortida, errors = executa('desa', '--origen', origen, '--sortida', self.copia)
                self.assertEqual((codi, sortida), (1, ''))
                self.assertIn(ruta, errors)
                self.assertFalse(self.copia.exists())
        # El mateix si el fitxer massa gran és a les carpetes d’un servei.
        adreca = self.servidor(origen)
        codi, sortida, errors = executa('desa', '--origen', adreca, '--sortida', self.copia)
        self.assertEqual((codi, sortida), (1, ''))
        self.assertIn(ruta, errors)
        self.assertFalse(self.copia.exists())
        # I no es restaura damunt d’un destí on hi ha un fitxer així: no es podria tornar a deixar com estava.
        bona = self.desa()
        abans = arbre(origen)
        codi, sortida, errors = executa('restaura', '--copia', bona, '--desti', origen, '--substitueix')
        self.assertEqual((codi, sortida), (1, ''))
        self.assertIn(ruta, errors)
        self.assertEqual(arbre(origen), abans)

    def test_an_address_that_is_not_the_service_or_does_not_answer_is_an_error(self):
        self.desa()
        # Un lloc sense carpetes de l’expedient: el que hi ha a l’adreça de l’estat no defineix res.
        sense_carpetes = engega(self.addCleanup, self.lloc)
        # Qui hi parla una altra cosa que HTTP no hi té la connexió oberta trenta segons.
        sense_carpetes.temps_connexio = 0.3
        with socket.socket() as lliure:
            lliure.bind(('127.0.0.1', 0))
            ningu = lliure.getsockname()[1]
        casos = {
            'un lloc sense carpetes': 'http://127.0.0.1:%d' % sense_carpetes.server_address[1],
            'ningú no hi escolta': 'http://127.0.0.1:%d' % ningu,
            # Es demana https a un servei que parla http: la connexió segura no es pot establir.
            'no parla https': 'https://127.0.0.1:%d' % sense_carpetes.server_address[1],
        }
        for nom, adreca in casos.items():
            with self.subTest(nom):
                nova = self.tmp / 'nova.zip'
                codi, sortida, errors = executa('desa', '--origen', adreca, '--sortida', nova, entorn={})
                self.assertEqual((codi, sortida), (1, ''))
                self.assertIn(adreca, errors)
                self.assertFalse(nova.exists())
                codi, sortida, errors = executa('restaura', '--copia', self.copia, '--desti', adreca, entorn={})
                self.assertEqual((codi, sortida), (1, ''))
                self.assertIn(adreca, errors)

    def test_wrong_arguments_end_with_code_2_and_say_how_the_order_is_used(self):
        self.desa()
        nova, desti = self.tmp / 'nova.zip', omple(self.tmp / 'desti', ABANS)
        casos = [
            (),
            ('esborra',),
            ('desa',),
            ('desa', '--origen', self.origen),
            ('desa', '--sortida', nova),
            ('comprova',),
            ('comprova', self.tmp / 'no-hi-es.zip'),
            ('restaura', '--copia', self.copia),
            ('restaura', '--desti', desti),
            ('restaura', '--copia', self.tmp / 'no-hi-es.zip', '--desti', desti, '--substitueix'),
            ('restaura', '--copia', self.copia, '--desti', self.tmp / 'no-hi-es', '--substitueix'),
            # Ni una carpeta que existeixi ni una adreça del servei, sense res més.
            ('desa', '--origen', self.tmp / 'no-hi-es', '--sortida', nova),
            ('desa', '--origen', self.copia, '--sortida', nova),
            ('desa', '--origen', 'ftp://servei.example', '--sortida', nova),
            ('desa', '--origen', 'https://servei.example/una/pagina', '--sortida', nova),
            ('desa', '--origen', 'https://servei.example/?clau=1', '--sortida', nova),
            ('desa', '--origen', 'https://servei.example:port', '--sortida', nova),
            ('desa', '--origen', 'https://', '--sortida', nova),
        ]
        abans = arbre(self.tmp)
        for arguments in casos:
            with self.subTest(arguments=arguments):
                codi, sortida, errors = executa(*arguments)
                self.assertEqual((codi, sortida), (2, ''))
                # Diu com es fa servir, amb les tres ordres.
                for ordre in ('desa --origen', 'comprova', 'restaura --copia'):
                    self.assertIn('python portal/copia.py ' + ordre, errors)
        self.assertEqual(arbre(self.tmp), abans)

    def test_the_order_runs_from_the_command_line(self):
        self.desa()

        def ordre(*arguments):
            return subprocess.run(
                [sys.executable, str(ROOT / 'portal' / 'copia.py'), *map(str, arguments)],
                # Des de qualsevol carpeta, no només des de l’arrel del projecte.
                cwd=self.tmp,
                capture_output=True,
                text=True,
                encoding='utf-8',
                env={**os.environ, 'PYTHONUTF8': '1'},
            )

        desti = omple(self.tmp / 'desti', {})
        resultat = ordre('comprova', self.copia)
        self.assertEqual((resultat.returncode, resultat.stderr), (0, ''))
        self.assertIn('Còpia correcta', resultat.stdout)
        resultat = ordre('restaura', '--copia', self.copia, '--desti', desti)
        self.assertEqual((resultat.returncode, resultat.stderr), (0, ''))
        self.assertEqual(expedient(desti), EXPEDIENT)
        # Sense --substitueix, la segona vegada ja no escriu: codi 1. I sense arguments, codi 2.
        self.assertEqual(ordre('restaura', '--copia', self.copia, '--desti', desti).returncode, 1)
        resultat = ordre()
        self.assertEqual((resultat.returncode, resultat.stdout), (2, ''))
        self.assertIn('python portal/copia.py', resultat.stderr)


if __name__ == '__main__':
    unittest.main()
