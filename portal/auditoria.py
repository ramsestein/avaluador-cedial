#!/usr/bin/env python3
"""El registre d’auditoria de l’expedient: qui hi ha fet què, quan i sobre què, sense que es pugui canviar d’amagat.

El servidor (`portal/serveix.py`) hi deixa un registre per cada acció sensible: desar un fitxer, treure’l, buidar
les carpetes i voler entrar amb una credencial que no és l’esperada. Les lectures no s’hi anoten.

On és: `<carpeta de dades>/.auditoria/registre.jsonl`, una línia JSON per registre. Només s’hi afegeix. No és a la
llista tancada de carpetes de l’expedient: no se serveix per HTTP, no s’hi pot escriure per HTTP i buidar
l’expedient no el toca.

Què hi ha a cada registre (`CAMPS`): el número, l’hora (UTC), qui (`actor`: l’usuari de la credencial compartida
o `anonim`; `origen`: l’adreça que veu el procés), què (`accio`, `resultat`, `estat`), sobre què (`recurs`),
l’estat d’abans i el de després com a empremtes SHA-256, la mida escrita i la correlació de la petició. Hi ha
empremtes i mai contingut, i cap credencial.

Com es protegeix: cada registre porta l’empremta de l’anterior (`anterior`) i la seva (`empremta`, el SHA-256 del
JSON canònic del registre sense aquest camp). Canviar-ne, treure’n o moure’n un trenca la cadena. Això ho detecta,
no ho impedeix, i no pot dir que n’han tret els darrers o tot el fitxer si la darrera empremta no s’ha guardat
fora: per això la verificació l’escriu i el servidor en deixa una còpia de cada registre al seu registre.

Un registre «ok» seguit d’un «error» de la mateixa acció i la mateixa correlació vol dir que l’acció s’havia
anotat i al final no s’ha pogut fer.

Ús:
    python portal/auditoria.py verifica <carpeta de dades>

Diu quants registres hi ha i la darrera empremta. Acaba amb 0 si la cadena és íntegra i amb 1 si no ho és.
"""

import argparse
import hashlib
import json
import os
import sys
import threading
from datetime import datetime, timezone
from pathlib import Path

CARPETA, FITXER = '.auditoria', 'registre.jsonl'
# L’«anterior» del primer registre.
INICI = '0' * 64
ANONIM = 'anonim'
ACCIONS = ('desa', 'treu', 'buida', 'autenticacio_fallida')
CAMPS = (
    'n',
    'timestamp',
    'actor',
    'origen',
    'accio',
    'recurs',
    'resultat',
    'estat',
    'abans_sha256',
    'despres_sha256',
    'mida',
    'correlation_id',
    'anterior',
    'empremta',
)
# El que es llegeix del final del fitxer per trobar-ne el darrer registre: un registre fa menys d’1 kB.
CUA = 64 * 1024


class ErrorAuditoria(Exception):
    """El registre no es pot escriure, o la cadena no és íntegra."""


def canonic(valor):
    """El JSON canònic, el mateix del motor: claus ordenades, sense espais i UTF-8 sense escapar."""
    return json.dumps(valor, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def empremta(registre):
    """L’empremta d’un registre: el SHA-256 del seu JSON canònic sense el camp `empremta`."""
    sense = {camp: valor for camp, valor in registre.items() if camp != 'empremta'}
    return hashlib.sha256(canonic(sense).encode('utf-8')).hexdigest()


def empremta_del_conjunt(empremtes):
    """L’empremta d’un conjunt de fitxers: el SHA-256 del JSON canònic de {ruta: sha256}."""
    return hashlib.sha256(canonic(empremtes).encode('utf-8')).hexdigest()


def fitxer_de(carpeta):
    return Path(carpeta) / CARPETA / FITXER


def desxifra(linia):
    """El registre d’una línia, o None si no és un registre sencer que porti la seva pròpia empremta."""
    try:
        registre = json.loads(linia.decode('utf-8'))
        sencer = linia.endswith(b'\n') and isinstance(registre, dict) and isinstance(registre.get('n'), int)
        return registre if sencer and registre.get('empremta') == empremta(registre) else None
    except ValueError:
        return None


def llegeix(linia, numero, n, anterior):
    """El registre d’una línia, si és el que toca després del número `n` i de l’empremta `anterior`."""
    registre = desxifra(linia)
    if registre is None:
        raise ErrorAuditoria(
            f'La línia {numero} del registre d’auditoria no és un registre sencer o s’ha canviat: '
            'la seva empremta no és la seva.'
        )
    if registre['n'] != n + 1 or registre.get('anterior') != anterior:
        raise ErrorAuditoria(
            f'La línia {numero} del registre d’auditoria no és la que segueix l’anterior: '
            'se n’ha tret o mogut algun registre.'
        )
    return registre


def comprova(fitxer):
    """Recorre tot el registre i en torna el nombre de registres i la darrera empremta.

    Sense fitxer no hi ha cap registre. `ErrorAuditoria` si la cadena no és íntegra: diu a quina línia es trenca.
    """
    n, anterior = 0, INICI
    try:
        obert = open(fitxer, 'rb')
    except FileNotFoundError:
        return n, anterior
    except OSError as exc:
        raise ErrorAuditoria(f'El registre d’auditoria no es pot llegir: {exc.strerror or exc}.') from exc
    with obert:
        for numero, linia in enumerate(obert, 1):
            registre = llegeix(linia, numero, n, anterior)
            n, anterior = registre['n'], registre['empremta']
    return n, anterior


def darrer(fitxer):
    """El número i l’empremta del darrer registre, llegint només el final del fitxer.

    És el que cal per continuar la cadena en engegar. Que tota la cadena és íntegra ho diu `comprova`.
    """
    try:
        with open(fitxer, 'rb') as obert:
            mida = obert.seek(0, os.SEEK_END)
            obert.seek(max(0, mida - CUA))
            cua = obert.read()
    except FileNotFoundError:
        return 0, INICI
    except OSError as exc:
        raise ErrorAuditoria(f'El registre d’auditoria no es pot llegir: {exc.strerror or exc}.') from exc
    if not cua:
        return 0, INICI
    registre = desxifra(cua.splitlines(keepends=True)[-1])
    if registre is None:
        raise ErrorAuditoria(
            'El registre d’auditoria no es pot continuar: el seu darrer registre no és sencer o s’ha canviat. '
            f'Cal verificar-lo i arxivar-lo abans d’engegar (python portal/auditoria.py verifica; fitxer {fitxer}).'
        )
    return registre['n'], registre['empremta']


def ara():
    moment = datetime.now(timezone.utc)
    return moment.strftime('%Y-%m-%dT%H:%M:%S.') + '%03dZ' % (moment.microsecond // 1000)


class Auditoria:
    """El registre d’auditoria d’una carpeta de dades. Continua la cadena que hi troba."""

    def __init__(self, carpeta):
        self.fitxer = fitxer_de(carpeta)
        self.pany = threading.Lock()
        # Registres que no s’han pogut escriure des que el procés està engegat: surt a les mètriques.
        self.fallades = 0
        self.n, self.anterior = darrer(self.fitxer)

    def anota(self, accio, recurs, estat, actor, origen, correlation_id, abans=None, despres=None, mida=None):
        """Afegeix un registre i el torna. `ErrorAuditoria` si no s’ha pogut escriure: no en queda ni la meitat."""
        with self.pany:
            registre = {
                'n': self.n + 1,
                'timestamp': ara(),
                'actor': actor or ANONIM,
                'origen': origen,
                'accio': accio,
                'recurs': recurs,
                'resultat': 'ok' if estat < 400 else 'error',
                'estat': estat,
                'abans_sha256': abans,
                'despres_sha256': despres,
                'mida': mida,
                'correlation_id': correlation_id,
                'anterior': self.anterior,
            }
            registre['empremta'] = empremta(registre)
            try:
                self.afegeix((canonic(registre) + '\n').encode('utf-8'))
            except (OSError, ValueError) as exc:
                self.fallades += 1
                raise ErrorAuditoria('No s’ha pogut escriure el registre d’auditoria.') from exc
            self.n, self.anterior = registre['n'], registre['empremta']
            return registre

    def afegeix(self, linia):
        self.fitxer.parent.mkdir(parents=True, exist_ok=True)
        # Sense memòria intermèdia: el que s’escriu és al fitxer, o no s’hi ha escrit.
        with open(self.fitxer, 'ab', buffering=0) as obert:
            mida = os.fstat(obert.fileno()).st_size
            try:
                if obert.write(linia) != len(linia):
                    raise OSError('El registre no s’ha escrit sencer.')
                os.fsync(obert.fileno())
            except OSError:
                # Mitja línia trencaria la cadena: es torna el fitxer a com estava, si es pot.
                try:
                    obert.truncate(mida)
                except OSError:
                    self.fallades += 1
                raise


def main(argv=None):
    parser = argparse.ArgumentParser(description='Verifica el registre d’auditoria de l’expedient.')
    ordres = parser.add_subparsers(dest='ordre', required=True)
    verifica = ordres.add_parser('verifica', help='Comprova que la cadena de registres és íntegra.')
    verifica.add_argument('carpeta', type=Path, help='La carpeta de dades del servidor (la de CEDIAL_DADES).')
    args = parser.parse_args(argv)
    try:
        registres, darrera = comprova(fitxer_de(args.carpeta))
    except ErrorAuditoria as exc:
        print(f'El registre d’auditoria NO és íntegre. {exc}', file=sys.stderr)
        return 1
    print(f'El registre d’auditoria és íntegre: {registres} registres.')
    print(f'Darrera empremta: {darrera}')
    print('Guarda-la fora del servidor: és el que permet saber, més endavant, que no se n’han tret els darrers.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
