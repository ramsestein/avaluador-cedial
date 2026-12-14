"""Actualitza les empremtes dels exemples i regenera les sortides publicades.

Ús, des de l’arrel del projecte:

    python tests/actualitza_exemples.py

Les empremtes `resultat_mXX_sha256` dels exemples inclouen l’empremta del motor que va calcular
el resultat anterior. Per això qualsevol canvi de codi o de paquet obliga a recalcular-les.
`tests/test_exemples.py` falla si algun exemple o sortida ha quedat desactualitzat.

Una diferència fora de les empremtes és un canvi de resultat. Si n’hi ha cap, l’script diu on és, no
escriu res i acaba amb codi 1. Per acceptar-lo, un cop revisat:

    python tests/actualitza_exemples.py --accepta-canvis
"""

import argparse
import difflib
import importlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from motor_cedial.__main__ import evaluate_module, serialize  # noqa: E402
from motor_cedial.m05 import digest  # noqa: E402

# Fitxers de `exemples/MXX/` que no són entrades del motor.
NOT_ENGINE_INPUTS = {
    'exemples/M04/formulari-revisat-actors.json',  # entrada del revisor HTML, no del motor
}

# Sortides publicades i l’exemple del qual provenen.
SORTIDES = {
    'sortides/M05/demo-diagnostic-v0.2.0': 'exemples/M05/diagnostic-sintetic.json',
    'sortides/M05/demo-fora-abast-v0.2.0': 'exemples/M05/software-fora-abast.json',
    'sortides/M05/demo-recerca-v0.2.0': 'exemples/M05/recerca-contradictoria.json',
    'sortides/M06/demo-classe-previa-discrepant-v0.2.0': 'exemples/M06/classe-previa-discrepant.json',
    'sortides/M06/demo-diagnostic-III-v0.2.0': 'exemples/M06/diagnostic-III.json',
    'sortides/M06/demo-impacte-pendent-v0.2.0': 'exemples/M06/impacte-pendent.json',
    'sortides/M07/demo-in-house-mdr-v0.2.0': 'exemples/M07/in-house-mdr.json',
    'sortides/M07/demo-in-house-pendent-v0.2.0': 'exemples/M07/in-house-pendent.json',
    'sortides/M07/demo-ordinaria-IIa-v0.2.0': 'exemples/M07/ordinaria-IIa.json',
    'sortides/M07/demo-recerca-v0.2.0': 'exemples/M07/recerca.json',
    'sortides/M07/demo-transferencia-externa-v0.2.0': 'exemples/M07/transferencia-externa.json',
}


def engine_examples():
    """Parells (ruta relativa, mòdul) de totes les entrades d’exemple del motor."""
    for path in sorted((ROOT / 'exemples').glob('M[0-9][0-9]/*.json')):
        rel = path.relative_to(ROOT).as_posix()
        if rel not in NOT_ENGINE_INPUTS:
            yield rel, path.parent.name


def read_json(rel):
    return json.loads((ROOT / rel).read_text(encoding='utf-8'))


def refresh(obj):
    """Recalcula, de dins cap enfora, cada `resultat_mXX_sha256`/`sha_mXX` al costat d’una `entrada_mXX`."""
    if isinstance(obj, list):
        for item in obj:
            refresh(item)
        return
    if not isinstance(obj, dict):
        return
    for value in obj.values():
        refresh(value)
    for key in list(obj):
        match = re.fullmatch(r'entrada_m(\d\d)', key)
        if not match:
            continue
        number = match.group(1)
        for sha_key in ('resultat_m%s_sha256' % number, 'sha_m%s' % number):
            if sha_key in obj:
                module = importlib.import_module('motor_cedial.m' + number)
                obj[sha_key] = digest(module.evaluate(obj[key]))


def expected_outputs(case, data=None):
    """Fitxers que la CLI escriuria per a la sortida publicada `case`.

    `data` és l’entrada de l’exemple quan encara no s’ha desat amb les empremtes recalculades.
    """
    modul = case.split('/')[1]
    if data is None:
        data = read_json(SORTIDES[case])
    result, report = evaluate_module(modul, data)
    return {'entrada.json': serialize(data), 'resultat.json': serialize(result), 'informe.md': report}


# Tota cadena de 64 xifres hexadecimals és una empremta: del motor, del paquet, de l’entrada, d’un antecedent o
# d’una font. Canvia amb qualsevol edició del codi, encara que el resultat sigui el mateix.
EMPREMTA = re.compile(r'\b[0-9a-f]{64}\b')


def _json_changes(old, new, path):
    if isinstance(old, dict) and isinstance(new, dict):
        for key in sorted(set(old) | set(new)):
            where = path + '.' + key if path else key
            if key not in new:
                yield where + ' (eliminat)'
            elif key not in old:
                yield where + ' (nou)'
            else:
                yield from _json_changes(old[key], new[key], where)
    elif isinstance(old, list) and isinstance(new, list) and len(old) == len(new):
        for index, (before, after) in enumerate(zip(old, new)):
            yield from _json_changes(before, after, '%s[%d]' % (path, index))
    else:
        fingerprints = all(isinstance(value, str) and EMPREMTA.fullmatch(value) for value in (old, new))
        if type(old) is not type(new) or (old != new and not fingerprints):
            yield path or '(arrel)'


def real_changes(name, old, new):
    """On difereixen dues versions d’un fitxer, sense comptar les empremtes: camps del JSON o línies de l’informe.

    Una llista buida vol dir que només han canviat empremtes. Qualsevol altra cosa és un canvi de resultat.
    """
    if name.endswith('.json'):
        return list(_json_changes(json.loads(old), json.loads(new), ''))
    before, after = (EMPREMTA.sub('<empremta>', text).split('\n') for text in (old, new))
    return [
        line
        for line in difflib.unified_diff(before, after, lineterm='', n=0)
        if line[:1] in '+-' and line[:3] not in ('+++', '---')
    ]


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as handle:
        handle.write(text)


def plan():
    """El que caldria escriure, sense escriure-ho: (ruta, text, missatge), i els canvis de resultat que comporta."""
    writes, changes, refreshed = [], [], {}
    for rel, _ in engine_examples():
        raw = (ROOT / rel).read_text(encoding='utf-8')
        data, original = json.loads(raw), json.loads(raw)
        refresh(data)
        refreshed[rel] = data
        if data != original:
            # `refresh` només toca empremtes; si mai canviés res més, que no passi desapercebut.
            where = list(_json_changes(original, data, ''))
            if where:
                changes.append((rel, where))
            indent = 2 if raw.lstrip().startswith('{\n') else None
            writes.append(
                (
                    ROOT / rel,
                    json.dumps(data, ensure_ascii=False, indent=indent) + '\n',
                    'empremtes actualitzades: ' + rel,
                )
            )
    for case in SORTIDES:
        for name, text in expected_outputs(case, refreshed[SORTIDES[case]]).items():
            target, rel = ROOT / case / name, case + '/' + name
            if not target.exists():
                writes.append((target, text, 'sortida nova: ' + rel))
                continue
            current = target.read_text(encoding='utf-8')
            if current != text:
                where = real_changes(name, current, text)
                if where:
                    changes.append((rel, where))
                writes.append(
                    (
                        target,
                        text,
                        ('sortida regenerada, AMB CANVI DE RESULTAT: ' if where else 'sortida regenerada: ') + rel,
                    )
                )
    return writes, changes


def main(argv=None):
    parser = argparse.ArgumentParser(
        description='Actualitza les empremtes dels exemples i regenera les sortides publicades.'
    )
    parser.add_argument(
        '--accepta-canvis',
        action='store_true',
        help='Escriu també les sortides el resultat de les quals canvia, no només les empremtes.',
    )
    args = parser.parse_args(argv)
    writes, changes = plan()
    if changes:
        print('Canvi de resultat, no només d’empremtes, a %d fitxer(s):' % len(changes))
        for rel, where in changes:
            print('  ' + rel)
            for item in where[:20]:
                print('      ' + item)
            if len(where) > 20:
                print('      … i %d més' % (len(where) - 20))
        if not args.accepta_canvis:
            print('No s’ha escrit res. Si el canvi és el que es volia, repeteix l’ordre amb --accepta-canvis.')
            return 1
    for path, text, message in writes:
        write(path, text)
        print(message)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
