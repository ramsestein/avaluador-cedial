import argparse
import importlib
import json
from pathlib import Path
import sys
from .m05 import InputError, PackageError, digest

MODULES = ['M%02d' % n for n in range(19)]

def no_duplicates(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise InputError('Clau JSON duplicada: ' + k)
        result[k] = v
    return result

def evaluate_module(modul, data):
    """Executa un mòdul i en retorna el resultat i l’informe, sense escriure fitxers."""
    module = importlib.import_module('.' + modul.lower(), __package__ or 'motor_cedial')
    result = module.evaluate(data)
    return result, module.report(result)

def serialize(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + '\n'

# Etiqueta del resum quan el mòdul arriba a l’estat indicat; altrament, «pendent/revisió».
SUMMARY_BY_STATE = {
    'M01': ('resolt', 'expedient_delimitat'), 'M02': ('resolt', 'fets_validats'),
    'M03': ('resolt', 'dimensions_reutilitzables'), 'M04': ('resolt', 'rols_revisats'),
    'M14': ('resolt', 'obligacions_compostes'), 'M15': ('resolt', 'evidencies_verificades'),
    'M16': ('proposta_preparada', 'proposta_preparada'), 'M17': ('registre_preparat', 'registre_preparat'),
}
# Camp booleà del resultat i etiquetes per a cert i fals; un valor nul és «pendent/revisió».
SUMMARY_BY_FLAG = {
    'M08': ('es_sistema_ia', 'sistema_ia', 'no_sistema_ia'),
    'M11': ('alt_risc_via_producte', 'alt_risc_via_producte', 'no_alt_risc_via_producte'),
    'M12': ('alt_risc_via_us', 'alt_risc_via_us', 'no_alt_risc_via_us'),
}

def summary(modul, result):
    """Conclusió i règim d’un resultat, tal com els mostra la CLI en una línia."""
    pending = 'pendent/revisió'
    if modul == 'M00':
        outcome = 'context_fixat'
    elif modul in SUMMARY_BY_STATE:
        state, label = SUMMARY_BY_STATE[modul]
        outcome = label if result['estat'] == state else pending
    elif modul in SUMMARY_BY_FLAG:
        field, yes, no = SUMMARY_BY_FLAG[modul]
        outcome = yes if result.get(field) is True else no if result.get(field) is False else pending
    elif modul == 'M07':
        outcome = result.get('via_producte') or 'pendent/no aplicable'
    elif modul == 'M09':
        outcome = result.get('ambit_ia') or pending
    elif modul == 'M10':
        outcome = result.get('estat_cribratge') or pending
    elif modul == 'M13':
        outcome = '; '.join(result.get('disparadors_transparencia', [])) or 'sense_disparador'
    elif modul == 'M18':
        outcome = 'reavaluacio_requerida' if result['necessitat_nova_avaluacio'] else 'seguiment_actiu'
    else:
        outcome = result.get('qualificacio', result.get('classe_proposada') or 'pendent/no aplicable')
    common = {'M00', 'M01', 'M02', 'M03', 'M04'}
    governance = {'M14', 'M15', 'M16', 'M17', 'M18'}
    regime = result.get('regim', 'base comuna' if modul in common else 'MDR + AI Act' if modul in governance else 'AI Act')
    return outcome, regime

def write_utf8(path, text):
    with open(path, 'w', encoding='utf-8', newline='\n') as handle:
        handle.write(text)

def main():
    parser = argparse.ArgumentParser(description='CEDIAL experimental: M00–M04 i M05–M18 amb fets revisats.')
    parser.add_argument('entrada', type=Path)
    parser.add_argument('--modul', choices=MODULES, default='M05', help='Mòdul de prova; M05 per defecte.')
    parser.add_argument('--sortida', type=Path, required=True, help='Carpeta nova per conservar entrada, resultat i informe.')
    args = parser.parse_args()
    try:
        data = json.loads(args.entrada.read_text(encoding='utf-8'), object_pairs_hook=no_duplicates)
        result, report_text = evaluate_module(args.modul, data)
        args.sortida.mkdir(parents=True, exist_ok=False)
        for filename, value in [('entrada.json', data), ('resultat.json', result)]:
            write_utf8(args.sortida / filename, serialize(value))
        write_utf8(args.sortida / 'informe.md', report_text)
        outcome, regime = summary(args.modul, result)
        print(f"{result['estat']}: {outcome} / {regime}. Prototip no aprovat.")
        # Els mòduls que incorporen aquest resultat com a antecedent n’han de declarar l’empremta.
        print('Empremta del resultat (sha256): ' + digest(result))
    except (InputError, PackageError, OSError, UnicodeError, json.JSONDecodeError) as exc:
        print('No s’ha completat l’avaluació: ' + str(exc), file=sys.stderr)
        return 2
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
