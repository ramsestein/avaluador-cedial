"""Obté Pyodide, l’intèrpret de Python que executa el motor dins del navegador.

Ús, des de l’arrel del projecte:

    python portal/obte_pyodide.py                    # el descarrega a .pyodide/
    python portal/obte_pyodide.py --arxiu FITXER     # fa servir un arxiu ja descarregat, sense xarxa
    python portal/obte_pyodide.py --desti CARPETA

Pyodide és l’única peça del projecte que no és al repositori. `portal/pyodide.lock.json` en fixa la versió,
l’adreça, la mida i l’empremta de l’arxiu i de cada fitxer que es fa servir. Aquest programa:

- només descarrega de l’adreça del lock, i es nega a continuar si la mida o l’empremta de l’arxiu no coincideixen;
- de l’arxiu, n’extreu únicament els fitxers enumerats al lock, i en comprova la mida i l’empremta un per un;
- no executa res del que descarrega.
"""

import argparse
import hashlib
import io
import json
import sys
import tarfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / 'portal/pyodide.lock.json'
DESTI = ROOT / '.pyodide'
# Les versions de Pyodide només es descarreguen de les publicacions del seu repositori.
ORIGEN = 'https://github.com/pyodide/pyodide/releases/download/'


class ErrorPyodide(Exception):
    pass


def carrega_lock(path=LOCK):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def nom_segur(ruta):
    """El lock només pot enumerar noms de fitxer plans: res no s’escriu fora de la carpeta de destí."""
    return isinstance(ruta, str) and ruta not in {'', '.', '..'} and not set(ruta) & set('/\\:')


def falten(carpeta, lock):
    """Fitxers del lock que no són a `carpeta` o que no tenen la mida i l’empremta fixades."""
    carpeta, dolents = Path(carpeta), []
    for item in lock['fitxers']:
        path = carpeta / item['ruta']
        if not (
            nom_segur(item['ruta'])
            and path.is_file()
            and path.stat().st_size == item['mida']
            and sha256(path.read_bytes()) == item['sha256']
        ):
            dolents.append(item['ruta'])
    return dolents


def verifica(carpeta, lock):
    """Comprova que `carpeta` conté l’intèrpret fixat al lock; retorna el contingut de cada fitxer."""
    dolents = falten(carpeta, lock)
    if dolents:
        raise ErrorPyodide(
            f'{carpeta} no conté Pyodide {lock["versio"]} complet i verificat (falla: '
            + ', '.join(dolents)
            + '). Executa `python portal/obte_pyodide.py`.'
        )
    return {item['ruta']: (Path(carpeta) / item['ruta']).read_bytes() for item in lock['fitxers']}


def descarrega(lock, obre=urllib.request.urlopen):
    """Descarrega l’arxiu del lock. No llegeix mai més bytes dels que el lock declara."""
    origen = lock['origen']
    if not origen.startswith(ORIGEN):
        raise ErrorPyodide('L’adreça del lock no és una publicació de Pyodide: ' + origen)
    with obre(origen) as resposta:
        return resposta.read(lock['mida'] + 1)


def extreu(arxiu, lock):
    """Contingut dels fitxers del lock dins de l’arxiu, un cop verificat tot. No escriu res."""
    if len(arxiu) != lock['mida'] or sha256(arxiu) != lock['sha256']:
        raise ErrorPyodide(
            f'L’arxiu no és el que fixa el lock: {len(arxiu)} bytes, sha256 {sha256(arxiu)}; '
            f's’esperaven {lock["mida"]} bytes, sha256 {lock["sha256"]}.'
        )
    fitxers = {}
    with tarfile.open(fileobj=io.BytesIO(arxiu)) as tar:
        for item in lock['fitxers']:
            if not nom_segur(item['ruta']):
                raise ErrorPyodide('Nom de fitxer no admès al lock: ' + repr(item['ruta']))
            try:
                membre = tar.getmember(lock['prefix'] + item['ruta'])
            except KeyError:
                raise ErrorPyodide('L’arxiu no conté ' + item['ruta']) from None
            if not membre.isreg() or membre.size != item['mida']:
                raise ErrorPyodide(item['ruta'] + ' no és un fitxer de la mida fixada al lock.')
            contingut = tar.extractfile(membre)
            if contingut is None:
                raise ErrorPyodide(item['ruta'] + ' no es pot llegir de l’arxiu.')
            dades = contingut.read()
            if sha256(dades) != item['sha256']:
                raise ErrorPyodide(item['ruta'] + ' no té l’empremta fixada al lock.')
            fitxers[item['ruta']] = dades
    return fitxers


def obte(desti=DESTI, lock=None, arxiu=None, obre=urllib.request.urlopen):
    """Deixa a `desti` els fitxers del lock, verificats. Retorna True si ha calgut escriure’ls."""
    lock = lock or carrega_lock()
    desti = Path(desti)
    if not falten(desti, lock):
        return False
    dades = Path(arxiu).read_bytes() if arxiu else descarrega(lock, obre)
    fitxers = extreu(dades, lock)  # tot verificat abans d’escriure res
    desti.mkdir(parents=True, exist_ok=True)
    for ruta, contingut in fitxers.items():
        (desti / ruta).write_bytes(contingut)
    return True


def main(argv=None):
    parser = argparse.ArgumentParser(description='Obté Pyodide, verificat contra portal/pyodide.lock.json.')
    parser.add_argument('--desti', type=Path, default=DESTI, help='Carpeta on es deixa; per defecte, .pyodide/.')
    parser.add_argument('--arxiu', type=Path, help='Arxiu ja descarregat; si es dona, no es fa servir la xarxa.')
    args = parser.parse_args(argv)
    lock = carrega_lock()
    try:
        escrit = obte(args.desti, lock, args.arxiu)
    except (ErrorPyodide, OSError, tarfile.TarError) as exc:
        print('No s’ha obtingut Pyodide: ' + str(exc), file=sys.stderr)
        return 2
    mida = sum(item['mida'] for item in lock['fitxers'])
    print(
        f'Pyodide {lock["versio"]} (Python {lock["python"]}) a {args.desti}: {len(lock["fitxers"])} fitxers, '
        f'{mida // 1024} kB, ' + ('obtingut i verificat.' if escrit else 'ja hi era, verificat.')
    )
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
