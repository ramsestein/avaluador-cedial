"""Actualitza les empremtes dels exemples i regenera les sortides publicades.

Ús, des de l’arrel del projecte:

    python tests/actualitza_exemples.py

Les empremtes `resultat_mXX_sha256` dels exemples inclouen l’empremta del motor que va calcular
el resultat anterior. Per això qualsevol canvi de codi o de paquet obliga a recalcular-les.
Revisa el diff abans de confirmar-lo: una diferència fora de les empremtes és un canvi de resultat.
`tests/test_exemples.py` falla si algun exemple o sortida ha quedat desactualitzat.
"""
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


def expected_outputs(case):
    """Fitxers que la CLI escriuria per a la sortida publicada `case`."""
    modul = case.split('/')[1]
    data = read_json(SORTIDES[case])
    result, report = evaluate_module(modul, data)
    return {'entrada.json': serialize(data), 'resultat.json': serialize(result), 'informe.md': report}


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as handle:
        handle.write(text)


def main():
    for rel, _ in engine_examples():
        path = ROOT / rel
        raw = path.read_text(encoding='utf-8')
        data = json.loads(raw)
        before = json.dumps(data, sort_keys=True)
        refresh(data)
        if json.dumps(data, sort_keys=True) != before:
            indent = 2 if raw.lstrip().startswith('{\n') else None
            write(path, json.dumps(data, ensure_ascii=False, indent=indent) + '\n')
            print('empremtes actualitzades:', rel)
    for case in SORTIDES:
        for name, text in expected_outputs(case).items():
            target = ROOT / case / name
            if not target.exists() or target.read_text(encoding='utf-8') != text:
                write(target, text)
                print('sortida regenerada:', case + '/' + name)


if __name__ == '__main__':
    main()
