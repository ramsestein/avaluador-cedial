import argparse
import importlib
import json
from pathlib import Path
import sys
from .m05 import InputError, PackageError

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
        outcome = ('context_fixat') if args.modul == 'M00' else ('expedient_delimitat' if args.modul == 'M01' and result['estat'] == 'resolt' else 'pendent/revisió') if args.modul == 'M01' else ('rols_revisats' if args.modul == 'M04' and result['estat'] == 'resolt' else 'pendent/revisió') if args.modul == 'M04' else ('dimensions_reutilitzables' if args.modul == 'M03' and result['estat'] == 'resolt' else 'pendent/revisió') if args.modul == 'M03' else ('fets_validats' if args.modul == 'M02' and result['estat'] == 'resolt' else 'pendent/revisió') if args.modul == 'M02' else ('obligacions_compostes' if args.modul == 'M14' and result['estat'] == 'resolt' else 'pendent/revisió') if args.modul == 'M14' else ('evidencies_verificades' if args.modul == 'M15' and result['estat'] == 'resolt' else 'pendent/revisió') if args.modul == 'M15' else ('proposta_preparada' if args.modul == 'M16' and result['estat'] == 'proposta_preparada' else 'pendent/revisió') if args.modul == 'M16' else ('registre_preparat' if args.modul == 'M17' and result['estat'] == 'registre_preparat' else 'pendent/revisió') if args.modul == 'M17' else ('reavaluacio_requerida' if args.modul == 'M18' and result['necessitat_nova_avaluacio'] else 'seguiment_actiu') if args.modul == 'M18' else (result.get('via_producte') or 'pendent/no aplicable') if args.modul == 'M07' else ('alt_risc_via_producte' if result.get('alt_risc_via_producte') is True else 'no_alt_risc_via_producte' if result.get('alt_risc_via_producte') is False else 'pendent/revisió') if args.modul == 'M11' else ('alt_risc_via_us' if result.get('alt_risc_via_us') is True else 'no_alt_risc_via_us' if result.get('alt_risc_via_us') is False else 'pendent/revisió') if args.modul == 'M12' else ('; '.join(result.get('disparadors_transparencia', [])) or 'sense_disparador') if args.modul == 'M13' else (result.get('estat_cribratge') or 'pendent/revisió') if args.modul == 'M10' else (result.get('ambit_ia') or 'pendent/revisió') if args.modul == 'M09' else ('sistema_ia' if result.get('es_sistema_ia') is True else 'no_sistema_ia' if result.get('es_sistema_ia') is False else 'pendent/revisió') if args.modul == 'M08' else result.get('qualificacio', result.get('classe_proposada') or 'pendent/no aplicable')
        regime = result.get('regim', 'base comuna' if args.modul in {'M00', 'M01', 'M02', 'M03', 'M04'} else 'MDR + AI Act' if args.modul in {'M14', 'M15', 'M16', 'M17', 'M18'} else 'AI Act')
        print(f"{result['estat']}: {outcome} / {regime}. Prototip no aprovat.")
    except (InputError, PackageError, OSError, UnicodeError, json.JSONDecodeError) as exc:
        print('No s’ha completat l’avaluació: ' + str(exc), file=sys.stderr)
        return 2
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
