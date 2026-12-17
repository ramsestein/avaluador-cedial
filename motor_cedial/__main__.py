import argparse
import hashlib
import importlib
import json
import math
from pathlib import Path
import re
import sys
from .m05 import InputError, PackageError, digest

MODULES = ['M%02d' % n for n in range(20)]
# Estats de M19 que preparen un document en lloc d’un informe (branca de l’equip, contracte M19).
DICTAMEN = {'dictamen_favorable', 'dictamen_favorable_condicionado'}
ORIENTACIO = 'orientacion_favorable'
# Cap contracte no passa de vuit nivells d’objectes i llistes niats. El límit és explícit perquè el rebuig no
# depengui de la pila de cada intèrpret: dins del navegador, un JSON molt niat atura Python en lloc de produir
# un RecursionError.
MAX_NESTING = 100
STRUCTURAL = re.compile(r'["\\\[\]{}]')

def no_duplicates(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise InputError('Clau JSON duplicada: ' + k)
        result[k] = v
    return result

def finite_number(text):
    value = float(text)
    if not math.isfinite(value):
        raise InputError('Nombre fora de rang: ' + text[:40])
    return value

def not_json(name):
    raise InputError('Valor que no és JSON vàlid: ' + name)

def check_nesting(text):
    """Rebutja el text amb més de MAX_NESTING nivells niats, abans de desxifrar-lo.

    Només mira les cometes, les barres inverses i els claudàtors: un claudàtor dins d’una cadena no compta.
    """
    depth, in_string, escaped_at = 0, False, -1
    for match in STRUCTURAL.finditer(text):
        position, char = match.start(), match.group()
        if position == escaped_at:
            continue
        if in_string:
            if char == '\\':
                escaped_at = position + 1
            elif char == '"':
                in_string = False
        elif char == '"':
            in_string = True
        elif char in '[{':
            depth += 1
            if depth > MAX_NESTING:
                raise InputError('L’entrada té massa nivells niats.')
        elif char in ']}':
            depth -= 1

def read_input(path):
    """Llegeix l’entrada i rebutja el que el motor no pot conservar: claus repetides, nombres no finits i
    massa nivells niats."""
    text = path.read_text(encoding='utf-8')
    check_nesting(text)
    try:
        return json.loads(text, object_pairs_hook=no_duplicates, parse_float=finite_number, parse_constant=not_json)
    except RecursionError as exc:
        raise InputError('L’entrada té massa nivells niats.') from exc
    except ValueError as exc:
        if isinstance(exc, (InputError, json.JSONDecodeError)):
            raise
        raise InputError('L’entrada conté un valor que no es pot llegir: ' + str(exc)) from exc

def evaluate_module(modul, data):
    """Executa un mòdul i en retorna el resultat i l’informe, sense escriure fitxers."""
    module = importlib.import_module('.' + modul.lower(), __package__ or 'motor_cedial')
    result = module.evaluate(data)
    return result, module.report(result)

def evaluate_input(modul, data):
    """Com `evaluate_module`, però cap entrada no acaba en una excepció no prevista.

    Els validadors donen per fet el tipus de cada camp que fixa el contracte. Un valor d’un altre tipus (una
    llista on s’espera un text, per exemple) no sempre arriba a una comprovació i el mòdul falla amb un error
    de Python. Aquí es converteix en un rebuig de l’entrada, que conserva l’error original com a causa.
    """
    try:
        return evaluate_module(modul, data)
    except (InputError, PackageError, OSError, UnicodeError, json.JSONDecodeError):
        raise
    except Exception as exc:
        raise InputError(
            f'l’entrada no té el format que demana el contracte de {modul}: algun camp té un tipus de valor '
            f'inesperat ({type(exc).__name__}: {str(exc)[:200]}). Si l’entrada compleix el contracte, és un error '
            'del motor: repeteix l’ordre amb --depura per veure’n la traça i comunica’l.') from exc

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
    elif modul == 'M19':
        outcome = result['estat']
    else:
        outcome = result.get('qualificacio', result.get('classe_proposada') or 'pendent/no aplicable')
    common = {'M00', 'M01', 'M02', 'M03', 'M04'}
    governance = {'M14', 'M15', 'M16', 'M17', 'M18', 'M19'}
    regime = result.get('regim', 'base comuna' if modul in common else 'MDR + AI Act' if modul in governance else 'AI Act')
    return outcome, regime

def write_utf8(path, text):
    with open(path, 'w', encoding='utf-8', newline='\n') as handle:
        handle.write(text)

def artifact(result):
    """Nom del document de sortida: M19 prepara un dictamen o una orientació; la resta, un informe."""
    if result.get('estat') in DICTAMEN:
        return 'dictamen.md'
    return 'orientacio.md' if result.get('estat') == ORIENTACIO else 'informe.md'

SIGNER_PROMPTS = {
    'nom': 'Nom i cognoms de la persona signant: ',
    'carrec': 'Càrrec de la persona signant: ',
    'data_firma': 'Data de firma (AAAA-MM-DD): ',
    'firma': 'Confirmació o identificador intern de firma: ',
}

def sign_m19(folder, signer):
    """Firma interna d’un dictamen M19 ja preparat, sense modificar-ne el borrador (branca de l’equip)."""
    from .m19 import sign_document
    result_path, draft_path = folder / 'resultat.json', folder / 'dictamen.md'
    signed_path, signature_path = folder / 'dictamen-signat.md', folder / 'signatura.json'
    if not result_path.is_file() or not draft_path.is_file():
        raise InputError('La carpeta no conté resultat.json i dictamen.md de M19.')
    if signed_path.exists() or signature_path.exists():
        raise InputError('La carpeta ja conté una firma M19; no se sobreescriu.')
    result = json.loads(result_path.read_text(encoding='utf-8'), object_pairs_hook=no_duplicates)
    draft = draft_path.read_text(encoding='utf-8')
    try:
        for key, prompt in SIGNER_PROMPTS.items():
            if not signer[key]:
                signer[key] = input(prompt).strip()
    except (EOFError, KeyboardInterrupt) as exc:
        raise InputError('Firma M19 cancel·lada o sense dades a la consola.') from exc
    signed, signature = sign_document(result, draft, signer, {
        'resultat_sha256': hashlib.sha256(result_path.read_bytes()).hexdigest(),
        'dictamen_esborrany_sha256': hashlib.sha256(draft_path.read_bytes()).hexdigest(),
    })
    signed_path.write_bytes(signed.encode('utf-8'))
    write_utf8(signature_path, serialize(signature))
    return signed_path

def main(argv=None):
    parser = argparse.ArgumentParser(description='CEDIAL experimental: M00–M19 amb fets revisats.')
    parser.add_argument('entrada', type=Path, nargs='?')
    parser.add_argument('--modul', choices=MODULES, default='M05', help='Mòdul de prova; M05 per defecte.')
    parser.add_argument('--sortida', type=Path, help='Carpeta nova per conservar entrada, resultat i artefactes.')
    parser.add_argument('--depura', action='store_true', help='Si l’avaluació falla per un error no previst, en mostra la traça de Python.')
    parser.add_argument('--signar-m19', type=Path, metavar='CARPETA', help='Firma interna d’un dictamen M19 ja preparat.')
    parser.add_argument('--nom-signant', help='Nom de la persona signant M19.')
    parser.add_argument('--carrec-signant', help='Càrrec de la persona signant M19.')
    parser.add_argument('--data-firma', help='Data ISO de la firma M19.')
    parser.add_argument('--firma', help='Confirmació o identificador intern de firma M19.')
    args = parser.parse_args(argv)
    try:
        if args.signar_m19:
            if args.entrada or args.sortida:
                raise InputError('La firma M19 no rep entrada ni carpeta de sortida noves.')
            signer = {'nom': args.nom_signant, 'carrec': args.carrec_signant, 'data_firma': args.data_firma, 'firma': args.firma}
            print('Firma M19 registrada: ' + str(sign_m19(args.signar_m19, signer)))
            return 0
        if args.entrada is None or args.sortida is None:
            raise InputError('Cal informar una entrada i --sortida, o bé --signar-m19.')
        data = read_input(args.entrada)
        result, report_text = (evaluate_module if args.depura else evaluate_input)(args.modul, data)
        args.sortida.mkdir(parents=True, exist_ok=False)
        for filename, value in [('entrada.json', data), ('resultat.json', result)]:
            write_utf8(args.sortida / filename, serialize(value))
        write_utf8(args.sortida / artifact(result), report_text)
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
