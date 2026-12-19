"""Catàleg de les regles per a la pàgina de regles (P-005): regles/cataleg-regles.js.

Uneix, sense canviar-ne res, el que ja hi ha al repositori:

- les taules de decisió (`disseny/M*/taules-decisio.json`) i les preguntes de cada mòdul (`disseny/M*/formulari.json`);
- el mapa del motor (`disseny/mapa-motor.json`): els mòduls, en ordre, i de quins depèn cadascun; una carpeta de
  disseny amb taula de decisió que no és al mapa és una ruta pròpia (M19, el software comercial) i va al final;
- les decisions internes (`disseny/decisions/P-*.md`), que són la font de les regles de criteri intern;
- els apartats del formulari (`formulari/index.html`) i els títols de les fonts (`referencies/`);
- les explicacions per a juristes de cada regla i de cada mòdul (`regles/explicacions.json`); les de M19 porten la
  fitxa de la pàgina de revisió de l’equip (límit, branca i com s’aplica) i les fonts i els límits de la revisió;
- les condicions prospectives de la taula de M19, que es revisen com les regles (P-007).

No aprova ni canvia cap regla. Si una regla no té explicació, una explicació no té regla, una pregunta o un mòdul
citats no existeixen, una font no es reconeix, una fitxa o una condició estan incompletes o un grup de condicions no es
reconeix, s’atura i ho diu.

    python regles/genera-cataleg.py            # escriu el catàleg a la sortida
    python regles/genera-cataleg.py --escriu   # el desa a regles/cataleg-regles.js
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DESTI = ROOT / 'regles' / 'cataleg-regles.js'
FORMAT = 'cedial-cataleg-regles-1.0'
VARIABLE = 'window.CEDIAL_CATALEG_REGLES'
# D’on ve cada regla, dit per a juristes. Les taules ho diuen a `naturalesa` (M06–M13, M19) o a `tipus` (M05, M16).
ORIGENS = {
    'normativa': 'Norma',
    'normativa_i_guia': 'Norma i guia interpretativa',
    'guia_interpretativa': 'Guia interpretativa',
    'orientacio': 'Orientació',
    'politica_interna': 'Criteri intern de l’eina',
    'politica_operativa': 'Criteri intern de l’eina',
    'criteri_intern': 'Criteri intern de l’eina',
    'clausula_interna': 'Clàusula interna de l’eina',
    'condicio_registre_annex_iii': 'Condició interna de l’eina',
}
# Quan una regla té un efecte per a cada cas (M16), la redacció els posa tots, cadascun amb el seu cas.
CASOS = {
    'efecte': 'Si es compleix',
    'efecte_si': 'Si es compleix',
    'efecte_no_desconegut': 'Si no es compleix o no se sap',
    'efecte_si_registre_no_coincident': 'Si el registre no correspon al producte',
    'efecte_si_registre_pendent': 'Si no s’ha pogut comprovar el registre',
}
# Els grups de condicions de la taula de M19: la classificació que les activa i quan s’incorporen al dictamen, tal com
# ho diu la pàgina de revisió de M19 de la branca de l’equip (revisor/regles.html, `conditionScope`; P-007).
GRUPS_CONDICIONS = {
    'condicions_transversals': ('Totes les classificacions', 'Dictamen favorable (condició transversal)'),
    'condicions_alt_risc': ('Alt risc (Annex I i Annex III)', 'Sortida favorable d’alt risc'),
    'condicions_annex_iii': ('Alt risc (Annex III)', 'Sortida favorable de la branca Annex III'),
    'condicions_internes': ('Totes les classificacions', 'Sol·licituds de prova pilot, desplegament o recerca'),
}
# Les condicions amb article són del Reglament d’IA (referencies/cataleg-fonts.json).
FONT_CONDICIONS = 'REF-DOC-007'
# La fitxa d’una regla de M19 (P-007): què ha de tenir «Com s’aplica».
CAMPS_FITXA = ('contrasta', 'activa', 'branca_risc')
DECISIO = re.compile(r'# (P-[A-Z0-9]+-\d{3}) — (.+)')
CAMPS_MODUL = ('funcio', 'control', 'decideix', 'dades', 'revisio', 'despres')
APARTAT = re.compile(r'<summary>(\d+)\. (M\d\d) · ([^<]+)</summary>')


class ErrorCataleg(Exception):
    """Les fonts del catàleg no lliguen entre elles."""


def llegeix(ruta):
    return json.loads((ROOT / ruta).read_text(encoding='utf-8'))


def carpetes_de_disseny():
    """Mòdul → carpeta de disseny (M05 → disseny/M05-qualificacio-mdr-ivdr)."""
    return {
        carpeta.name[:3]: carpeta for carpeta in sorted((ROOT / 'disseny').glob('M[0-9][0-9]-*')) if carpeta.is_dir()
    }


def apartats_del_formulari():
    """Mòdul → apartat del formulari on la persona sol·licitant en respon les preguntes."""
    html = (ROOT / 'formulari' / 'index.html').read_text(encoding='utf-8')
    return {modul: f'{numero}. {modul} · {titol}' for numero, modul, titol in APARTAT.findall(html)}


def titols_de_fonts():
    """Referència (S01, REF-DOC-007…, P-M19-001…) → títol de la font."""
    titols = {font['id']: font['titol_aportat'] for font in llegeix('referencies/cataleg-fonts.json')['fonts']}
    verificades = llegeix('referencies/04_notes/verificacio-m05-2026-09-17/fonts-verificades.json')
    for clau, font in verificades.items():
        titols[clau] = titols[font['ref']]
    # Les decisions internes es diuen pel seu encapçalament: «P-M19-001 — Revisió de software comercial amb IA».
    for decisio in sorted((ROOT / 'disseny' / 'decisions').glob('P-*.md')):
        encapcalament = DECISIO.fullmatch(decisio.read_text(encoding='utf-8').splitlines()[0].strip())
        if encapcalament:
            titols[encapcalament.group(1)] = encapcalament.group(1) + ' — ' + encapcalament.group(2)
    return titols


def fonts_de(regla, titols):
    """Les fonts d’una regla com a títol i lloc. M05 les dona en una llista de text; la resta, en `font` i `localitzador`."""
    if 'fonts' in regla:
        fonts = []
        for text in regla['fonts']:
            clau, _, lloc = text.partition(' ')
            if clau not in titols:
                raise ErrorCataleg(f'{regla["id"]}: no es reconeix la font «{text}».')
            fonts.append({'titol': titols[clau], 'lloc': lloc})
        return fonts
    clau, lloc = regla.get('font'), regla.get('localitzador', '')
    if clau is None:
        return [{'titol': None, 'lloc': lloc}] if lloc else []
    if clau not in titols:
        raise ErrorCataleg(f'{regla["id"]}: no es reconeix la font «{clau}».')
    return [{'titol': titols[clau], 'lloc': lloc}]


def preguntes_de(carpeta):
    """Les preguntes d’un mòdul, en ordre: id → text, evidència, qui la respon i les regles que cita (M06)."""
    formulari = carpeta / 'formulari.json'
    if not formulari.exists():
        return {}
    preguntes = {}
    for pregunta in json.loads(formulari.read_text(encoding='utf-8')).get('preguntes') or []:
        preguntes[pregunta['id']] = {
            'text': pregunta['pregunta'],
            'evidencia': pregunta.get('evidencia', ''),
            'qui': 'revisor' if pregunta.get('responsable') == 'revisor' else 'sollicitant',
            'regles': pregunta.get('regles', []),
        }
    return preguntes


def preguntes_de_la_regla(regla, explicacio, preguntes):
    """Les preguntes que alimenten una regla: les de la taula (M05), les que la citen (M06) i les de l’explicació."""
    citades = list(regla.get('preguntes', []))
    citades += [id_ for id_, pregunta in preguntes.items() if regla['id'] in pregunta['regles']]
    citades += explicacio.get('dades', [])
    vistes = []
    for id_ in citades:
        if id_ not in preguntes:
            raise ErrorCataleg(f'{regla["id"]}: la pregunta {id_} no és del mòdul.')
        if id_ not in vistes:
            vistes.append(id_)
    return vistes


def literal_de(regla):
    """La redacció de la taula tal com és. Una regla que la taula només anomena (M19) la té buida."""
    efectes = [clau for clau in regla if clau.startswith('efecte')]
    if 'resultat' in regla or efectes == ['efecte']:
        resultat = regla.get('resultat') or regla['efecte']
    else:
        desconeguts = [clau for clau in efectes if clau not in CASOS]
        if desconeguts:
            raise ErrorCataleg(f'{regla["id"]}: no es reconeix l’efecte «{desconeguts[0]}».')
        resultat = ' '.join(CASOS[clau] + ': ' + regla[clau] + '.' for clau in efectes)
    return {'condicio': regla.get('condicio', ''), 'resultat': resultat, 'text': regla.get('text', '')}


def text_ple(valor):
    return isinstance(valor, str) and bool(valor.strip())


def entrada_completa(entrada):
    return isinstance(entrada, dict) and text_ple(entrada.get('dada')) and text_ple(entrada.get('camp'))


def entrades_de(fitxa):
    """Les dades d’entrada de la fitxa d’una regla, o res si no en té o n’hi ha alguna d’incompleta."""
    entrades = fitxa.get('entrades') if isinstance(fitxa, dict) else None
    if not isinstance(entrades, list) or not entrades or not all(entrada_completa(una) for una in entrades):
        return None
    return [{'dada': una['dada'], 'camp': una['camp']} for una in entrades]


def fitxa_de(regla, explicacio):
    """El límit, la branca i com s’aplica una regla (M19), o res si l’explicació no en porta."""
    if not {'limit', 'branca', 'com_s_aplica'} & set(explicacio):
        return {'limit': '', 'branca': '', 'com_s_aplica': None}
    fitxa = explicacio.get('com_s_aplica')
    entrades = entrades_de(fitxa)
    textos = [explicacio.get('limit'), explicacio.get('branca')]
    if entrades is None or not all(text_ple(text) for text in textos + [fitxa.get(camp) for camp in CAMPS_FITXA]):
        raise ErrorCataleg(f'{regla["id"]}: la fitxa (límit, branca i com s’aplica) està incompleta.')
    return {
        'limit': explicacio['limit'],
        'branca': explicacio['branca'],
        'com_s_aplica': {'entrades': entrades, **{camp: fitxa[camp] for camp in CAMPS_FITXA}},
    }


def condicions_de(modul, taula, titols):
    """Les condicions prospectives de la taula (M19), en el seu ordre: es revisen com les regles (P-007).

    Una taula en té si porta algun dels grups de `GRUPS_CONDICIONS`; llavors qualsevol altre grup `condicions_…` és
    un error. Les altres taules poden tenir camps amb aquest prefix que no són condicions del dictamen (M07,
    `condicions_in_house`).
    """
    condicions = []
    grups = [clau for clau in (taula or {}) if clau.startswith('condicions_')]
    if not set(grups) & set(GRUPS_CONDICIONS):
        return condicions
    for grup in grups:
        if grup not in GRUPS_CONDICIONS or not isinstance(taula[grup], list):
            raise ErrorCataleg(f'{modul}: no es reconeix el grup de condicions «{grup}».')
        condicions += [condicio_de(modul, condicio, grup, titols) for condicio in taula[grup]]
    return condicions


def condicio_de(modul, condicio, grup, titols):
    """Una condició de la taula, amb la classificació que l’activa, quan s’incorpora i la font."""
    article = condicio.get('article')
    if not (text_ple(condicio.get('id')) and text_ple(condicio.get('text')) and (article is None or text_ple(article))):
        raise ErrorCataleg(f'{modul}: la condició {condicio.get("id")} està incompleta.')
    classificacio, quan = GRUPS_CONDICIONS[grup]
    return {
        'id': condicio['id'],
        'titol': 'Article ' + article if article else 'Criteri intern',
        'article': article,
        'text': condicio['text'],
        'classificacio': classificacio,
        'quan': quan,
        'origen': ORIGENS['normativa'] if article else ORIGENS['criteri_intern'],
        'fonts': [{'titol': titols[FONT_CONDICIONS], 'lloc': 'article ' + article}] if article else [],
    }


def font_completa(font):
    return isinstance(font, dict) and text_ple(font.get('titol')) and text_ple(font.get('text'))


def fonts_i_limits_de(modul, textos):
    """Les fonts i els límits de la revisió d’un mòdul (M19): un títol i un text cadascun."""
    fonts = textos.get('fonts_i_limits', [])
    if not isinstance(fonts, list) or not all(font_completa(una) for una in fonts):
        raise ErrorCataleg(f'{modul}: les fonts_i_limits del mòdul estan incompletes.')
    return [{'titol': una['titol'], 'text': una['text']} for una in fonts]


def regla_de(regla, explicacio, preguntes, dependencies, titols):
    antecedents = explicacio.get('antecedents', [])
    for modul in antecedents:
        if modul not in dependencies:
            raise ErrorCataleg(f'{regla["id"]}: {modul} no és un antecedent del mòdul.')
    origen = regla.get('naturalesa') or regla.get('tipus')
    if origen not in ORIGENS:
        raise ErrorCataleg(f'{regla["id"]}: no es reconeix l’origen «{origen}».')
    return {
        'id': regla['id'],
        'titol': explicacio['titol'],
        'explicacio': explicacio['explicacio'],
        'origen': ORIGENS[origen],
        'fonts': fonts_de(regla, titols),
        'preguntes': preguntes_de_la_regla(regla, explicacio, preguntes),
        'antecedents': antecedents,
        'si_falta': regla.get('si_desconegut', ''),
        **fitxa_de(regla, explicacio),
        # El text de la taula tal com és: el que s’aprova és la regla, no l’explicació.
        'literal': literal_de(regla),
    }


def modul_de(entrada, carpeta, explicacions, apartats, titols):
    modul = entrada['id']
    textos = explicacions['moduls'].get(modul)
    if textos is None or any(not textos.get(camp) for camp in CAMPS_MODUL):
        raise ErrorCataleg(f'{modul}: falten textos del mòdul a regles/explicacions.json.')
    taula_json = carpeta / 'taules-decisio.json' if carpeta else None
    taula = llegeix(taula_json.relative_to(ROOT).as_posix()) if taula_json and taula_json.exists() else None
    preguntes = preguntes_de(carpeta) if carpeta else {}
    regles = []
    for regla in (taula or {}).get('regles', []):
        explicacio = explicacions['regles'].get(regla['id'])
        if explicacio is None:
            raise ErrorCataleg(f'{regla["id"]}: no té explicació a regles/explicacions.json.')
        regles.append(regla_de(regla, explicacio, preguntes, entrada['dependencies'], titols))
    return {
        'id': modul,
        **{camp: textos[camp] for camp in CAMPS_MODUL},
        'antecedents': entrada['dependencies'],
        'apartat': apartats.get(modul),
        'taula': {'versio': taula['versio'], 'estat': taula['estat']} if taula else None,
        'preguntes': {id_: {k: v for k, v in pregunta.items() if k != 'regles'} for id_, pregunta in preguntes.items()},
        'regles': regles,
        'condicions': condicions_de(modul, taula, titols),
        'fonts_i_limits': fonts_i_limits_de(modul, textos),
    }


def construeix():
    """El catàleg sencer, o `ErrorCataleg` si les fonts no lliguen."""
    explicacions = llegeix('regles/explicacions.json')
    carpetes, apartats, titols = carpetes_de_disseny(), apartats_del_formulari(), titols_de_fonts()
    mapa = llegeix('disseny/mapa-motor.json')['moduls']
    # Una ruta pròpia (M19): té carpeta i taula de decisió però no és a la cadena del mapa. Va al final, sense antecedents.
    al_mapa = {entrada['id'] for entrada in mapa}
    propies = [
        {'id': modul, 'dependencies': []}
        for modul, carpeta in sorted(carpetes.items())
        if modul not in al_mapa and (carpeta / 'taules-decisio.json').exists()
    ]
    moduls = [
        modul_de(entrada, carpetes.get(entrada['id']), explicacions, apartats, titols) for entrada in mapa + propies
    ]
    amb_regla = {regla['id'] for modul in moduls for regla in modul['regles']}
    sobreres = sorted(set(explicacions['regles']) - amb_regla)
    if sobreres:
        raise ErrorCataleg('Explicacions sense regla a cap taula: ' + ', '.join(sobreres) + '.')
    agrupats = [modul for grup in explicacions['grups'] for modul in grup['moduls']]
    if agrupats != [modul['id'] for modul in moduls]:
        raise ErrorCataleg('Els grups de regles/explicacions.json han de tenir cada mòdul una vegada i en ordre.')
    return {'format': FORMAT, 'cadena': explicacions['cadena'], 'grups': explicacions['grups'], 'moduls': moduls}


def javascript(cataleg):
    # ensure_ascii: el catàleg no pot tancar un script ni canviar-ne el sentit, sigui on sigui que es carregui.
    return VARIABLE + ' = ' + json.dumps(cataleg, ensure_ascii=True, separators=(',', ':')) + ';\n'


def main(arguments):
    try:
        text = javascript(construeix())
    except ErrorCataleg as exc:
        print(f'No es pot generar el catàleg: {exc}', file=sys.stderr)
        return 1
    if '--escriu' in arguments:
        # Path.write_text no admet newline fins a Python 3.10, i el projecte funciona amb 3.9.
        with DESTI.open('w', encoding='utf-8', newline='\n') as fitxer:
            fitxer.write(text)
    else:
        sys.stdout.reconfigure(encoding='utf-8', newline='\n')
        sys.stdout.write(text)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
