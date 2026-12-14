"""Comprovacions de qualitat del projecte. Són les mateixes en local i al CI (.github/workflows/qualitat.yml).

    python -m pip install --require-hashes -r requirements-dev.txt    # un cop: les eines, amb versions fixades
    python scripts/qualitat.py                                         # totes les comprovacions
    python scripts/qualitat.py lint tipus                              # només les que es diuen

Cada comprovació acaba en «bé» o «MALAMENT»; el programa surt amb 1 si alguna ha anat malament.

    lint          ruff: errors, seguretat (regles S), complexitat i mida de les funcions; i que el format és el del formatter
    tipus         mypy
    motor         la complexitat, la mida i la duplicació del motor no superen la línia base (vegeu LINIA_BASE)
    duplicacio    fora del motor no hi ha cap bloc repetit de 8 línies o més
    js            tot el JavaScript, també el que va dins de les pàgines, és sintàcticament vàlid
    cobertura     la bateria sencera amb mesura de cobertura: global ≥ 80 %, lògica crítica ≥ 90 %
    dependencies  les eines de requirements-dev.txt no tenen vulnerabilitats conegudes (cal xarxa)
    llicencies    cada component declara una llicència admesa: el que es distribueix i les eines
    sbom          l’inventari de components (scripts/sbom.py) és el que hi ha desat a docs/generada/sbom.json

L’aplicació no depèn de cap d’aquestes eines: la bateria (python -m unittest discover -s tests) continua
passant amb la biblioteca estàndard i prou, que és com es construeix el desplegament (railpack.json).
"""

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
# llindars de la resta del codi (15 i 50) i quants blocs de 8 línies o més es repeteixen.
LINIA_BASE = {
    'complexitat_maxima': 57,
    'funcions_complexes': 13,
    'sentencies_maximes': 163,
    'funcions_llargues': 12,
    'blocs_repetits': 4,
}
LLINDAR_COMPLEXITAT, LLINDAR_SENTENCIES, LINIES_REPETIDES = 15, 50, 8


def executa(ordre, **opcions):
    """Executa una eina del mateix intèrpret (python -m …) o un programa, i en torna el resultat."""
    return subprocess.run(ordre, cwd=ROOT, text=True, encoding='utf-8', errors='replace', **opcions)  # noqa: S603


def eina(*arguments):
    return [sys.executable, '-m', *arguments]


def passa(ordre):
    return executa(ordre).returncode == 0


def lint():
    return passa(eina('ruff', 'check', '.')) and passa(eina('ruff', 'format', '--check', '.'))


def tipus():
    return passa(eina('mypy'))


def mesura_ruff(regla, opcio, carpeta):
    """Valor de cada funció per a una regla de mida: es demana a ruff que les assenyali totes (llindar 1)."""
    ordre = eina(
        'ruff', 'check', '--isolated', '--select', regla, '--config', opcio + ' = 1', '--output-format', 'json', carpeta
    )
    troballes = json.loads(executa(ordre, capture_output=True).stdout or '[]')
    valors = [re.search(r'\((\d+) > 1\)', troballa['message']) for troballa in troballes]
    return [int(valor.group(1)) for valor in valors if valor]


def blocs_repetits(rutes):
    ordre = eina(
        'pylint', '--disable=all', '--enable=duplicate-code', f'--min-similarity-lines={LINIES_REPETIDES}', *rutes
    )
    sortida = executa(ordre, capture_output=True).stdout
    return sortida.count('Similar lines in'), sortida


def motor():
    complexitats = mesura_ruff('C901', 'lint.mccabe.max-complexity', MOTOR)
    sentencies = mesura_ruff('PLR0915', 'lint.pylint.max-statements', MOTOR)
    mesures = {
        'complexitat_maxima': max(complexitats, default=0),
        'funcions_complexes': sum(valor > LLINDAR_COMPLEXITAT for valor in complexitats),
        'sentencies_maximes': max(sentencies, default=0),
        'funcions_llargues': sum(valor > LLINDAR_SENTENCIES for valor in sentencies),
        'blocs_repetits': blocs_repetits([MOTOR])[0],
    }
    be = True
    for nom, base in LINIA_BASE.items():
        pitjor = mesures[nom] > base
        be = be and not pitjor
        print(f'  {nom}: {mesures[nom]} (línia base {base})' + (' — ha empitjorat' if pitjor else ''))
    desa('motor.json', mesures)
    return be


def duplicacio():
    blocs, sortida = blocs_repetits(ALTRES)
    if blocs:
        print(sortida)
    print(f'  blocs repetits de {LINIES_REPETIDES} línies o més fora del motor: {blocs}')
    return blocs == 0


def scripts_de(pagina):
    """El JavaScript que una pàgina porta a dins: (és un mòdul?, text) de cada <script> sense src."""
    text = pagina.read_text(encoding='utf-8')
    for etiqueta, cos in re.findall(r'<script\b([^>]*)>(.*?)</script>', text, re.S | re.I):
        if 'src=' in etiqueta or not cos.strip():
            continue
        tipus_script = re.search(r'type=["\']?([^"\'\s>]+)', etiqueta)
        if tipus_script and tipus_script.group(1) not in ('module', 'text/javascript'):
            continue
        yield bool(tipus_script and tipus_script.group(1) == 'module'), cos


def js():
    node = shutil.which('node')
    if not node:
        print('  Cal node per comprovar el JavaScript.')
        return False
    seguits = executa(['git', 'ls-files', '*.js', '*.mjs', '*.html'], capture_output=True).stdout.split()
    comprovats, be = 0, True
    with tempfile.TemporaryDirectory() as carpeta:
        for ruta in seguits:
            if ruta.startswith('docs/'):
                continue
            fitxer = ROOT / ruta
            if fitxer.suffix == '.html':
                candidats = []
                for index, (modul, cos) in enumerate(scripts_de(fitxer)):
                    copia = Path(carpeta) / f'{ruta.replace("/", "_")}.{index}{".mjs" if modul else ".js"}'
                    copia.write_text(cos, encoding='utf-8')
                    candidats.append((f'{ruta} (script {index + 1})', copia))
            else:
                candidats = [(ruta, fitxer)]
            for nom, candidat in candidats:
                comprovats += 1
                resultat = executa([node, '--check', str(candidat)], capture_output=True)
                if resultat.returncode:
                    be = False
                    print(
                        f'  {nom}: {resultat.stderr.strip().splitlines()[-1] if resultat.stderr.strip() else "no és vàlid"}'
                    )
    print(f'  scripts comprovats: {comprovats}')
    return be and comprovats > 0


def cobertura():
    for resta in ROOT.glob('.coverage*'):
        resta.unlink()
    entorn = {**os.environ, 'CEDIAL_EXIGEIX_PYODIDE': os.environ.get('CEDIAL_EXIGEIX_PYODIDE', '0')}
    if executa(eina('coverage', 'run', '-m', 'unittest', 'discover', '-s', 'tests'), env=entorn).returncode:
        return False
    executa(eina('coverage', 'combine', '-q'))
    SORTIDA.mkdir(exist_ok=True)
    executa(eina('coverage', 'json', '-q', '-o', str(SORTIDA / 'cobertura.json')))
    executa(eina('coverage', 'xml', '-q', '-o', str(SORTIDA / 'cobertura.xml')))
    executa(eina('coverage', 'report', '--skip-covered'))
    dades = json.loads((SORTIDA / 'cobertura.json').read_text(encoding='utf-8'))
    per_fitxer = {
        nom.replace('\\', '/'): fitxer['summary']['percent_covered'] for nom, fitxer in dades['files'].items()
    }
    total = dades['totals']['percent_covered']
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


def dependencies():
    return passa(eina('pip_audit', '--require-hashes', '--disable-pip', '-r', 'requirements-dev.txt'))


def sbom():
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


def llicencia_declarada(dades):
    """La llicència que declara un paquet instal·lat: l’expressió SPDX, el camp antic o els classificadors."""
    classificadors = [
        text.split(' :: ')[-1] for text in dades.get_all('Classifier') or [] if text.startswith('License ::')
    ]
    antiga = (dades.get('License') or '').strip().splitlines()[:1]
    return dades.get('License-Expression') or (antiga[0] if antiga else '') or ' OR '.join(classificadors)


def llicencies():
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
            declarada = ''
        taula.append({'component': nom, 'versio': versio, 'llicencia': declarada, 'es_distribueix': False})
    for fila in taula:
        opcions = {SINONIMS.get(opcio.strip(), opcio.strip()) for opcio in fila['llicencia'].split(' OR ')}
        admeses = DISTRIBUIBLES if fila['es_distribueix'] else DISTRIBUIBLES | NOMES_EINES
        fila['admesa'] = bool(opcions & admeses)
    desa('llicencies.json', taula)
    rebutjades = [fila for fila in taula if not fila['admesa']]
    for fila in rebutjades:
        print(
            f'  {fila["component"]} {fila["versio"]}: llicència no admesa o no declarada ({fila["llicencia"] or "cap"})'
        )
    print(f'  components: {len(taula)}; amb llicència admesa: {len(taula) - len(rebutjades)}')
    return not rebutjades


def desa(nom, dades):
    SORTIDA.mkdir(exist_ok=True)
    (SORTIDA / nom).write_text(json.dumps(dades, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


COMPROVACIONS = {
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


def main(argv=None):
    for canal in (sys.stdout, sys.stderr):
        if hasattr(canal, 'reconfigure'):
            canal.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description='Comprovacions de qualitat del projecte.')
    parser.add_argument('comprovacions', nargs='*', choices=[*COMPROVACIONS, []], help='Per defecte, totes.')
    demanades = parser.parse_args(argv).comprovacions or list(COMPROVACIONS)
    resultats = {}
    for nom in demanades:
        print(f'== {nom}', flush=True)
        resultats[nom] = bool(COMPROVACIONS[nom]())
        print(f'== {nom}: ' + ('bé' if resultats[nom] else 'MALAMENT'), flush=True)
    desa('resultat.json', resultats)
    return 0 if all(resultats.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())
