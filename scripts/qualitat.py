"""Comprovacions de qualitat del projecte. Són les mateixes en local i al CI (.github/workflows/qualitat.yml).

    python -m pip install --require-hashes -r requirements-dev.txt    # un cop: les eines, amb versions fixades
    python scripts/qualitat.py                                         # totes les comprovacions
    python scripts/qualitat.py lint tipus                              # només les que es diuen

Cada comprovació acaba en «bé» o «MALAMENT». El programa surt amb 0 si totes han anat bé, amb 1 si alguna ha
anat malament i amb 2 si se li demana una comprovació que no existeix.

Una comprovació que no s’ha pogut fer no es dona per bona. Si l’eina no s’executa (no és instal·lada, no es pot
llançar o acaba amb un codi d’error propi) o no respon el que se n’espera (no és JSON, hi falten camps, no ha
mesurat res), la comprovació acaba en «MALAMENT», amb el motiu, i les altres s’executen igualment.

    lint          ruff: errors, seguretat (regles S), complexitat i mida de les funcions; i que el format és el
                  del formatter
    tipus         mypy
    motor         la complexitat, la mida i la duplicació del motor no superen la línia base (vegeu LINIA_BASE)
    duplicacio    fora del motor no hi ha cap bloc repetit de 8 línies o més
    js            tot el JavaScript, també el que va dins de les pàgines, és sintàcticament vàlid
    cobertura     la bateria sencera amb mesura de cobertura: global ≥ 80 %, lògica crítica ≥ 90 %
    dependencies  les eines de requirements-dev.txt no tenen vulnerabilitats conegudes (cal xarxa)
    llicencies    cada component declara una llicència admesa: el que es distribueix i les eines
    sbom          l’inventari de components (scripts/sbom.py) és el que hi ha desat a docs/generada/sbom.json

L’aplicació no depèn de cap d’aquestes eines: la bateria (python -m unittest discover -s tests) continua
passant amb la biblioteca estàndard i prou, que és com es construeix el desplegament (railpack.json). Les proves
d’aquest programa (tests/test_qualitat.py) tampoc: hi substitueixen `executa` per eines simulades.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from importlib import metadata
from pathlib import Path
from typing import Any, Callable, Iterator, Optional, Sequence

ROOT = Path(__file__).resolve().parents[1]
SORTIDA = ROOT / '_qualitat'
MOTOR = 'motor_cedial'
# Codi Python fora del motor on es busca duplicació.
ALTRES = ['portal', 'scripts', 'revisor/genera-guia.py']
# RNF-008 i RNF de cobertura del resum del projecte.
COBERTURA_GLOBAL = 80.0
COBERTURA_CRITICA = 90.0
# Lògica crítica: els mòduls dels requisits marcats com a crítics (RF-006 … RF-013, M05 … M12), la línia
# d’ordres que els executa i en verifica els paquets (RF-025) i el servidor que desa l’expedient (RF-027).
CRITICS = [
    *(f'{MOTOR}/m{numero:02d}.py' for numero in range(5, 13)),
    f'{MOTOR}/__main__.py',
    'portal/serveix.py',
]
# El text de cada mòdul del motor forma part de l’empremta dels seus resultats, i no es reescriu sense una versió
# nova del motor (docs/specs/adr/ADR-004). Fins llavors, les seves mesures no poden empitjorar respecte de les
# del 2026-12-14: complexitat ciclomàtica i sentències de la funció més gran, quantes funcions passen dels
# llindars de la resta del codi (15 i 50) i quants blocs de 8 línies o més es repeteixen. M19 (P-006, 2026-12-17)
# entra tal com el porta la branca de l’equip, amb una funció de cada mena per sobre dels llindars: 13 i 12 passen
# a 14 i 13. La resta de la base no canvia.
LINIA_BASE = {
    'complexitat_maxima': 57,
    'funcions_complexes': 14,
    'sentencies_maximes': 163,
    'funcions_llargues': 13,
    'blocs_repetits': 4,
}
LLINDAR_COMPLEXITAT, LLINDAR_SENTENCIES, LINIES_REPETIDES = 15, 50, 8


class ErrorEina(Exception):
    """Una eina no s’ha executat bé o no ha respost el que se n’espera: la comprovació no es pot donar per bona."""


def executa(ordre: Sequence[str], **opcions: Any) -> subprocess.CompletedProcess[str]:
    """Executa una eina del mateix intèrpret (python -m …) o un programa, i en torna el resultat."""
    return subprocess.run(ordre, cwd=ROOT, text=True, encoding='utf-8', errors='replace', **opcions)  # noqa: S603


def eina(*arguments: str) -> list[str]:
    return [sys.executable, '-m', *arguments]


def passa(ordre: Sequence[str]) -> bool:
    return executa(ordre).returncode == 0


def darrera_linia(text: Optional[str]) -> str:
    """L’última línia del que ha escrit una eina, que és on en diu el motiu quan acaba malament."""
    linies = (text or '').strip().splitlines()
    return linies[-1].strip() if linies else ''


def exigeix(
    resultat: subprocess.CompletedProcess[str], nom: str, admesos: Sequence[int] = (0,)
) -> subprocess.CompletedProcess[str]:
    """El resultat d’una eina, només si ha acabat amb un dels codis que volen dir que ha fet la seva feina."""
    if resultat.returncode not in admesos:
        motiu = darrera_linia(resultat.stderr)
        raise ErrorEina(f'{nom} ha acabat amb el codi {resultat.returncode}' + (f': {motiu}' if motiu else ''))
    return resultat


def llegeix_json(text: str, origen: str, motiu: str = '') -> Any:
    """El JSON que ha respost una eina. Si no ho és, l’eina no ha fet la seva feina o n’ha canviat el format."""
    try:
        return json.loads(text)
    except ValueError as error:
        raise ErrorEina(f'{origen} no ha respost JSON: {motiu or repr(text.strip()[:120])}') from error


def lint() -> bool:
    return passa(eina('ruff', 'check', '.')) and passa(eina('ruff', 'format', '--check', '.'))


def tipus() -> bool:
    return passa(eina('mypy'))


def mesura_ruff(regla: str, opcio: str, carpeta: str) -> list[int]:
    """Valor de cada funció per a una regla de mida: es demana a ruff que les assenyali totes (llindar 1)."""
    ordre = eina(
        'ruff', 'check', '--isolated', '--select', regla, '--config', opcio + ' = 1', '--output-format', 'json', carpeta
    )
    # ruff acaba amb 1 quan assenyala alguna funció i amb 0 quan no n’assenyala cap; amb 2, si no ha pogut
    # treballar. «python -m ruff» sense ruff instal·lat també acaba amb 1, però no respon JSON.
    resultat = exigeix(executa(ordre, capture_output=True), 'ruff', (0, 1))
    troballes = llegeix_json(resultat.stdout, 'ruff', darrera_linia(resultat.stderr))
    if not isinstance(troballes, list):
        raise ErrorEina(f'ruff no ha respost una llista de troballes en mesurar {regla}')
    valors = []
    for troballa in troballes:
        # Qualsevol troballa que no sigui la mesura demanada (un error de sintaxi, un altre format del missatge)
        # vol dir que no s’ha mesurat tot el que calia.
        missatge = str(troballa.get('message')) if isinstance(troballa, dict) and troballa.get('code') == regla else ''
        valor = re.search(r'\((\d+) > 1\)', missatge)
        if not valor:
            raise ErrorEina(f'ruff ha respost una troballa que no és una mesura de {regla}: {str(troballa)[:120]}')
        valors.append(int(valor.group(1)))
    if not valors:
        raise ErrorEina(f'ruff no ha mesurat cap funció de {carpeta} ({regla})')
    return valors


def blocs_repetits(rutes: Sequence[str]) -> list[str]:
    """Els blocs de LINIES_REPETIDES línies o més que es repeteixen: de cada un, on és i què s’hi repeteix."""
    ordre = eina(
        'pylint',
        '--disable=all',
        '--enable=duplicate-code',
        f'--min-similarity-lines={LINIES_REPETIDES}',
        '--output-format=json2',
        *rutes,
    )
    # El codi de pylint és una suma: 8 vol dir que ha emès missatges de la categoria de duplicate-code, i 0 que
    # no n’ha emès cap. Qualsevol altre (1 fatal, 2 error, 32 ús incorrecte…) és que no ha pogut analitzar el codi.
    resultat = exigeix(executa(ordre, capture_output=True), 'pylint', (0, 8))
    informe = llegeix_json(resultat.stdout, 'pylint', darrera_linia(resultat.stderr))
    try:
        missatges, moduls = informe['messages'], informe['statistics']['modulesLinted']
        blocs = [str(missatge['message']) for missatge in missatges if missatge['symbol'] == 'duplicate-code']
    except (KeyError, TypeError) as error:
        raise ErrorEina('l’informe de pylint no té els camps esperats') from error
    if not isinstance(moduls, int) or moduls < 1:
        raise ErrorEina('pylint no ha analitzat cap mòdul')
    if len(blocs) != len(missatges) or bool(blocs) != (resultat.returncode == 8):
        raise ErrorEina('pylint ha respost missatges que no són de codi repetit, o el seu codi no hi concorda')
    return blocs


def motor() -> bool:
    complexitats = mesura_ruff('C901', 'lint.mccabe.max-complexity', MOTOR)
    sentencies = mesura_ruff('PLR0915', 'lint.pylint.max-statements', MOTOR)
    mesures = {
        'complexitat_maxima': max(complexitats),
        'funcions_complexes': sum(valor > LLINDAR_COMPLEXITAT for valor in complexitats),
        'sentencies_maximes': max(sentencies),
        'funcions_llargues': sum(valor > LLINDAR_SENTENCIES for valor in sentencies),
        'blocs_repetits': len(blocs_repetits([MOTOR])),
    }
    be = True
    for nom, base in LINIA_BASE.items():
        pitjor = mesures[nom] > base
        be = be and not pitjor
        print(f'  {nom}: {mesures[nom]} (línia base {base})' + (' — ha empitjorat' if pitjor else ''))
    desa('motor.json', mesures)
    return be


def duplicacio() -> bool:
    blocs = blocs_repetits(ALTRES)
    for bloc in blocs:
        print(bloc)
    print(f'  blocs repetits de {LINIES_REPETIDES} línies o més fora del motor: {len(blocs)}')
    return not blocs


def scripts_de(pagina: Path) -> Iterator[tuple[bool, str]]:
    """El JavaScript que una pàgina porta a dins: (és un mòdul?, text) de cada <script> sense src."""
    text = pagina.read_text(encoding='utf-8')
    for etiqueta, cos in re.findall(r'<script\b([^>]*)>(.*?)</script\b[^>]*>', text, re.S | re.I):
        if 'src=' in etiqueta or not cos.strip():
            continue
        tipus_script = re.search(r'type=["\']?([^"\'\s>]+)', etiqueta)
        if tipus_script and tipus_script.group(1) not in ('module', 'text/javascript'):
            continue
        yield bool(tipus_script and tipus_script.group(1) == 'module'), cos


def candidats_de(ruta: str, carpeta: Path) -> list[tuple[str, Path]]:
    """(nom, fitxer) de cada script que cal comprovar d’una ruta: el fitxer mateix o els scripts d’una pàgina."""
    fitxer = ROOT / ruta
    if fitxer.suffix != '.html':
        return [(ruta, fitxer)]
    candidats = []
    for index, (modul, cos) in enumerate(scripts_de(fitxer)):
        copia = carpeta / f'{ruta.replace("/", "_")}.{index}{".mjs" if modul else ".js"}'
        copia.write_text(cos, encoding='utf-8')
        candidats.append((f'{ruta} (script {index + 1})', copia))
    return candidats


def js() -> bool:
    node = shutil.which('node')
    if not node:
        print('  Cal node per comprovar el JavaScript.')
        return False
    llista = exigeix(executa(['git', 'ls-files', '*.js', '*.mjs', '*.html'], capture_output=True), 'git ls-files')
    comprovats, be = 0, True
    with tempfile.TemporaryDirectory() as carpeta:
        for ruta in llista.stdout.split():
            if ruta.startswith('docs/'):
                continue
            for nom, candidat in candidats_de(ruta, Path(carpeta)):
                comprovats += 1
                resultat = executa([node, '--check', str(candidat)], capture_output=True)
                if resultat.returncode:
                    be = False
                    print(f'  {nom}: {darrera_linia(resultat.stderr) or "no és vàlid"}')
    print(f'  scripts comprovats: {comprovats}')
    return be and comprovats > 0


def cobertura_suficient(dades: Any) -> bool:
    """Si l’informe de coverage arriba als mínims: el global i el de cada fitxer de la lògica crítica."""
    try:
        total = float(dades['totals']['percent_covered'])
        per_fitxer = {
            nom.replace('\\', '/'): float(fitxer['summary']['percent_covered'])
            for nom, fitxer in dades['files'].items()
        }
    except (AttributeError, KeyError, TypeError, ValueError) as error:
        raise ErrorEina('l’informe de coverage no té els camps esperats') from error
    be = total >= COBERTURA_GLOBAL
    print(f'  global: {total:.1f} % (mínim {COBERTURA_GLOBAL:.0f} %)')
    for nom in CRITICS:
        valor = per_fitxer.get(nom)
        if valor is None or valor < COBERTURA_CRITICA:
            be = False
        mostra = 'sense mesura' if valor is None else f'{valor:.1f} %'
        print(f'  crític {nom}: {mostra} (mínim {COBERTURA_CRITICA:.0f} %)')
    desa('cobertura-resum.json', {'global': round(total, 1), 'critics': {nom: per_fitxer.get(nom) for nom in CRITICS}})
    return be


def cobertura() -> bool:
    for resta in ROOT.glob('.coverage*'):
        resta.unlink()
    SORTIDA.mkdir(exist_ok=True)
    informe = SORTIDA / 'cobertura.json'
    # L’informe d’una execució anterior no pot fer de mesura d’aquesta.
    if informe.exists():
        informe.unlink()
    entorn = {**os.environ, 'CEDIAL_EXIGEIX_PYODIDE': os.environ.get('CEDIAL_EXIGEIX_PYODIDE', '0')}
    if executa(eina('coverage', 'run', '-m', 'unittest', 'discover', '-s', 'tests'), env=entorn).returncode:
        return False
    for pas in (
        ['combine', '-q'],
        ['json', '-q', '-o', str(informe)],
        ['xml', '-q', '-o', str(SORTIDA / 'cobertura.xml')],
        ['report', '--skip-covered'],
    ):
        exigeix(executa(eina('coverage', *pas)), 'coverage ' + pas[0])
    return cobertura_suficient(llegeix_json(informe.read_text(encoding='utf-8'), 'coverage json'))


def dependencies() -> bool:
    return passa(eina('pip_audit', '--require-hashes', '--disable-pip', '-r', 'requirements-dev.txt'))


def sbom() -> bool:
    return passa([sys.executable, 'scripts/sbom.py', '--comprova'])


# Llicències amb què es pot distribuir un component dins l’aplicació, i les que a més s’admeten en una eina de
# desenvolupament, que no es distribueix. Qualsevol altra, o cap, fa fallar la comprovació fins que algú la miri.
DISTRIBUIBLES = {'Apache-2.0', 'BSD', 'BSD-2-Clause', 'BSD-3-Clause', 'ISC', 'MIT', 'MPL-2.0', 'PSF-2.0'}
NOMES_EINES = {'GPL-2.0-or-later', 'LGPL-2.1-or-later'}
# Com escriuen la mateixa llicència els paquets que no la declaren amb el seu identificador SPDX.
SINONIMS = {
    'Apache 2.0': 'Apache-2.0',
    'Apache License': 'Apache-2.0',
    'Apache Software License': 'Apache-2.0',
    'BSD License': 'BSD',
    'Expat license': 'MIT',
    'MIT License': 'MIT',
    'Mozilla Public License 2.0 (MPL 2.0)': 'MPL-2.0',
    'PSFL': 'PSF-2.0',
    'Python Software Foundation License': 'PSF-2.0',
}


def llicencia_declarada(dades: Any) -> str:
    """La llicència que declara un paquet instal·lat: l’expressió SPDX, el camp antic o els classificadors."""
    classificadors = [
        text.split(' :: ')[-1] for text in dades.get_all('Classifier') or [] if text.startswith('License ::')
    ]
    antiga = (dades.get('License') or '').strip().splitlines()[:1]
    return dades.get('License-Expression') or (antiga[0] if antiga else '') or ' OR '.join(classificadors)


def llicencies() -> bool:
    """Cada component declara una llicència admesa: el que es distribueix (Pyodide) i les eines fixades."""
    lock = json.loads((ROOT / 'portal/pyodide.lock.json').read_text(encoding='utf-8'))
    taula = [{'component': 'pyodide', 'versio': lock['versio'], 'llicencia': lock['llicencia'], 'es_distribueix': True}]
    fixades = re.findall(
        r'^([A-Za-z0-9_.-]+)==(\S+)', (ROOT / 'requirements-dev.txt').read_text(encoding='utf-8'), re.M
    )
    for nom, versio in fixades:
        try:
            declarada = llicencia_declarada(metadata.metadata(nom))
        except metadata.PackageNotFoundError:
            # Una eina que no és instal·lada no té llicència llegible: queda com a no declarada, i no s’admet.
            declarada = ''
        taula.append({'component': nom, 'versio': versio, 'llicencia': declarada, 'es_distribueix': False})
    for fila in taula:
        opcions = {SINONIMS.get(opcio.strip(), opcio.strip()) for opcio in fila['llicencia'].split(' OR ')}
        admeses = DISTRIBUIBLES if fila['es_distribueix'] else DISTRIBUIBLES | NOMES_EINES
        fila['admesa'] = bool(opcions & admeses)
    desa('llicencies.json', taula)
    rebutjades = [fila for fila in taula if not fila['admesa']]
    for fila in rebutjades:
        motiu = fila['llicencia'] or 'cap'
        print(f'  {fila["component"]} {fila["versio"]}: llicència no admesa o no declarada ({motiu})')
    print(f'  components: {len(taula)}; amb llicència admesa: {len(taula) - len(rebutjades)}')
    return not rebutjades


def desa(nom: str, dades: Any) -> None:
    SORTIDA.mkdir(exist_ok=True)
    (SORTIDA / nom).write_text(json.dumps(dades, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


COMPROVACIONS: dict[str, Callable[[], bool]] = {
    'lint': lint,
    'tipus': tipus,
    'motor': motor,
    'duplicacio': duplicacio,
    'js': js,
    'cobertura': cobertura,
    'dependencies': dependencies,
    'llicencies': llicencies,
    'sbom': sbom,
}


def comprova(nom: str) -> bool:
    """Fa una comprovació. La que no s’ha pogut fer no es dona per bona, i no impedeix fer les altres."""
    try:
        return bool(COMPROVACIONS[nom]())
    except (ErrorEina, OSError) as error:
        # No es relança: el motiu queda escrit, la comprovació compta com a fallada i la porta acaba amb 1.
        print(f'  No s’ha pogut comprovar: {error}')
        return False


def main(argv: Optional[Sequence[str]] = None) -> int:
    for canal in (sys.stdout, sys.stderr):
        if hasattr(canal, 'reconfigure'):
            canal.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description='Comprovacions de qualitat del projecte.')
    parser.add_argument('comprovacions', nargs='*', choices=[*COMPROVACIONS, []], help='Per defecte, totes.')
    demanades = parser.parse_args(argv).comprovacions or list(COMPROVACIONS)
    resultats = {}
    for nom in demanades:
        print(f'== {nom}', flush=True)
        resultats[nom] = comprova(nom)
        print(f'== {nom}: ' + ('bé' if resultats[nom] else 'MALAMENT'), flush=True)
    desa('resultat.json', resultats)
    return 0 if all(resultats.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())
