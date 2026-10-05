import argparse
import json
from pathlib import Path
import sys
from .m05 import evaluate, report, InputError, PackageError

def no_duplicates(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise InputError('Clau JSON duplicada: ' + k)
        result[k] = v
    return result

def main():
    parser = argparse.ArgumentParser(description='CEDIAL experimental: M00–M04 i M05–M18 amb fets revisats.')
    parser.add_argument('entrada', type=Path)
    parser.add_argument('--modul', choices=['M00', 'M01', 'M02', 'M03', 'M04', 'M05', 'M06', 'M07', 'M08', 'M09', 'M10', 'M11', 'M12', 'M13', 'M14', 'M15', 'M16', 'M17', 'M18'], default='M05', help='Mòdul de prova; M05 per defecte.')
    parser.add_argument('--sortida', type=Path, required=True, help='Carpeta nova per conservar entrada, resultat i informe.')
    args = parser.parse_args()
    try:
        data = json.loads(args.entrada.read_text(), object_pairs_hook=no_duplicates)
        if args.modul == 'M01':
            from .m01 import evaluate as evaluate_m01, report as report_m01
            result = evaluate_m01(data)
            report_text = report_m01(result)
        elif args.modul == 'M04':
            from .m04 import evaluate as evaluate_m04, report as report_m04
            result = evaluate_m04(data)
            report_text = report_m04(result)
        elif args.modul == 'M03':
            from .m03 import evaluate as evaluate_m03, report as report_m03
            result = evaluate_m03(data)
            report_text = report_m03(result)
        elif args.modul == 'M02':
            from .m02 import evaluate as evaluate_m02, report as report_m02
            result = evaluate_m02(data)
            report_text = report_m02(result)
        elif args.modul == 'M00':
            from .m00 import evaluate as evaluate_m00, report as report_m00
            result = evaluate_m00(data)
            report_text = report_m00(result)
        elif args.modul == 'M13':
            from .m13 import evaluate as evaluate_m13, report as report_m13
            result = evaluate_m13(data)
            report_text = report_m13(result)
        elif args.modul == 'M14':
            from .m14 import evaluate as evaluate_m14, report as report_m14
            result = evaluate_m14(data)
            report_text = report_m14(result)
        elif args.modul == 'M15':
            from .m15 import evaluate as evaluate_m15, report as report_m15
            result = evaluate_m15(data)
            report_text = report_m15(result)
        elif args.modul == 'M16':
            from .m16 import evaluate as evaluate_m16, report as report_m16
            result = evaluate_m16(data)
            report_text = report_m16(result)
        elif args.modul == 'M17':
            from .m17 import evaluate as evaluate_m17, report as report_m17
            result = evaluate_m17(data)
            report_text = report_m17(result)
        elif args.modul == 'M18':
            from .m18 import evaluate as evaluate_m18, report as report_m18
            result = evaluate_m18(data)
            report_text = report_m18(result)
        elif args.modul == 'M12':
            from .m12 import evaluate as evaluate_m12, report as report_m12
            result = evaluate_m12(data)
            report_text = report_m12(result)
        elif args.modul == 'M11':
            from .m11 import evaluate as evaluate_m11, report as report_m11
            result = evaluate_m11(data)
            report_text = report_m11(result)
        elif args.modul == 'M10':
            from .m10 import evaluate as evaluate_m10, report as report_m10
            result = evaluate_m10(data)
            report_text = report_m10(result)
        elif args.modul == 'M09':
            from .m09 import evaluate as evaluate_m09, report as report_m09
            result = evaluate_m09(data)
            report_text = report_m09(result)
        elif args.modul == 'M08':
            from .m08 import evaluate as evaluate_m08, report as report_m08
            result = evaluate_m08(data)
            report_text = report_m08(result)
        elif args.modul == 'M07':
            from .m07 import evaluate as evaluate_m07, report as report_m07
            result = evaluate_m07(data)
            report_text = report_m07(result)
        elif args.modul == 'M06':
            from .m06 import evaluate as evaluate_m06, report as report_m06
            result = evaluate_m06(data)
            report_text = report_m06(result)
        else:
            result = evaluate(data)
            report_text = report(result)
        args.sortida.mkdir(parents=True, exist_ok=False)
        for filename, value in [('entrada.json', data), ('resultat.json', result)]:
            (args.sortida / filename).write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
        (args.sortida / 'informe.md').write_text(report_text)
        outcome = ('context_fixat') if args.modul == 'M00' else ('expedient_delimitat' if args.modul == 'M01' and result['estat'] == 'resolt' else 'pendent/revisió') if args.modul == 'M01' else ('rols_revisats' if args.modul == 'M04' and result['estat'] == 'resolt' else 'pendent/revisió') if args.modul == 'M04' else ('dimensions_reutilitzables' if args.modul == 'M03' and result['estat'] == 'resolt' else 'pendent/revisió') if args.modul == 'M03' else ('fets_validats' if args.modul == 'M02' and result['estat'] == 'resolt' else 'pendent/revisió') if args.modul == 'M02' else ('obligacions_compostes' if args.modul == 'M14' and result['estat'] == 'resolt' else 'pendent/revisió') if args.modul == 'M14' else ('evidencies_verificades' if args.modul == 'M15' and result['estat'] == 'resolt' else 'pendent/revisió') if args.modul == 'M15' else ('proposta_preparada' if args.modul == 'M16' and result['estat'] == 'proposta_preparada' else 'pendent/revisió') if args.modul == 'M16' else ('registre_preparat' if args.modul == 'M17' and result['estat'] == 'registre_preparat' else 'pendent/revisió') if args.modul == 'M17' else ('reavaluacio_requerida' if args.modul == 'M18' and result['necessitat_nova_avaluacio'] else 'seguiment_actiu') if args.modul == 'M18' else (result.get('via_producte') or 'pendent/no aplicable') if args.modul == 'M07' else ('alt_risc_via_producte' if result.get('alt_risc_via_producte') is True else 'no_alt_risc_via_producte' if result.get('alt_risc_via_producte') is False else 'pendent/revisió') if args.modul == 'M11' else ('alt_risc_via_us' if result.get('alt_risc_via_us') is True else 'no_alt_risc_via_us' if result.get('alt_risc_via_us') is False else 'pendent/revisió') if args.modul == 'M12' else ('; '.join(result.get('disparadors_transparencia', [])) or 'sense_disparador') if args.modul == 'M13' else (result.get('estat_cribratge') or 'pendent/revisió') if args.modul == 'M10' else (result.get('ambit_ia') or 'pendent/revisió') if args.modul == 'M09' else ('sistema_ia' if result.get('es_sistema_ia') is True else 'no_sistema_ia' if result.get('es_sistema_ia') is False else 'pendent/revisió') if args.modul == 'M08' else result.get('qualificacio', result.get('classe_proposada') or 'pendent/no aplicable')
        regime = result.get('regim', 'MDR/IVDR + AI Act' if args.modul in {'M14', 'M15', 'M16', 'M17', 'M18'} else 'AI Act')
        print(f"{result['estat']}: {outcome} / {regime}. Prototip no aprovat.")
    except (InputError, PackageError, OSError, json.JSONDecodeError) as exc:
        print('No s’ha completat l’avaluació: ' + str(exc), file=sys.stderr)
        return 2
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
