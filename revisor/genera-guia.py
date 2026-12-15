"""Build reviewer help from versioned questionnaires/tables; print, never overwrite sources."""

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
# UI explanations, not new legal rules. Values remain those accepted by the engines.
M05 = {
    'Q01': (
        'unitat_delimitada',
        'Estan delimitades la solució, versió, funció, finalitat i context?',
        'Identifica els límits de la funció que es valora; separa funcions clíniques i administratives. Sí si el perímetre és inequívoc; No si els documents acrediten que no està delimitat.',
    ),
    'Q02': (
        'Q02',
        'Quines activitats acreditades atribueixen cada rol a cada actor?',
        'Extreu entitat jurídica, país, activitats, qui defineix la finalitat, nom o marca i autoritat sobre l’ús. Registra cada rol per actor i règim amb el seu criteri legal; desenvolupar o integrar no implica automàticament ser proveïdor. Es revisa a M04.',
    ),
    'Q03': (
        'finalitat_medica_propia',
        'La funció té una finalitat mèdica pròpia documentada?',
        'Extreu l’objectiu mèdic concret, població, context i canvi clínic que es pretén. Sí si la finalitat pròpia encaixa en la definició MDR; No si es limita a gestió administrativa o benestar general sense finalitat mèdica. «Prioritzar radiologia» és insuficient: distingeix triatge per urgència clínica d’ordenació administrativa. No confonguis ús en un hospital amb finalitat mèdica ni aquest fet amb la qualificació final de producte sanitari.',
    ),
    'Q04': (
        'es_software',
        'La funció és software que processa entrades i genera sortides?',
        'Extreu les instruccions, entrades, processament i sortides del component. Sí si és software; No si la unitat no és software. Aquesta resposta no acredita inferència IA ni finalitat mèdica. Valora separadament les operacions a Q08/Q09.',
    ),
    'Q05': (
        'benefici_individual',
        'El resultat s’utilitza en benefici d’una persona concreta?',
        'Identifica qui rep la sortida i quina actuació sobre una persona canvia. Sí per ús individual; No si només hi ha ús agregat/general. En ús mixt, delimita funcions; identifica la finalitat mèdica també a Q03/Q11.',
    ),
    'Q06': (
        'finalitat_coherent',
        'L’ús previst coincideix amb la finalitat documentada?',
        'Compara manual, claims, contracte i ús previst de l’Hospital. Sí si concorden; No si s’acredita una desviació. Si les fonts es contradiuen, marca estat contradictori i descriu el desacord; no resolguis canvi de finalitat només amb el desplegable.',
    ),
    'Q07': (
        'unitat_delimitada',
        'Es poden delimitar la funció i les dependències necessàries?',
        'Extreu mòduls actius, interfícies i dependències; relaciona-ho amb Q01. Sí si la unitat i les dependències són clares; No si els límits acreditats són inseparables o indeterminats. No estenguis la qualificació a tota la solució.',
    ),
    'Q08': (
        'accio_mes_enlla',
        'L’acció supera la gestió elemental de dades?',
        'Extreu si calcula, analitza, interpreta, prediu, recomana o administra teràpia. Sí si supera emmagatzematge, arxiu, comunicació, cerca simple o compressió sense pèrdua; No si es limita a aquests usos elementals. Les etiquetes «resum» o «cerca» no resolen el fet: examina el resultat a Q09.',
    ),
    'Q09': (
        'accio_mes_enlla',
        'La cerca o transformació supera la recuperació simple?',
        'Compara un exemple abans/després i la contribució clínica. Sí si interpreta o transforma per assolir la finalitat mèdica; No si només recupera o comunica sense transformació pertinent. Justifica-ho conjuntament amb Q08.',
    ),
    'Q10': (
        'benefici_individual',
        'El resultat s’aplica a pacients individuals?',
        'Sí quan una persona concreta és destinatària de l’actuació; No quan l’ús és exclusivament agregat/general. «Ambdues» requereix delimitar la funció individual, no convertir la barreja en una resposta negativa.',
    ),
    'Q11': (
        'finalitat_mdr',
        'La finalitat pròpia encaixa en la definició MDR?',
        'Extreu la funció de diagnòstic, prevenció, monitoratge, predicció/pronòstic, tractament o altra finalitat de la definició, i la relació amb malaltia, lesió o procés. Sí si aquest encaix està documentat; No si no hi encaixa.',
    ),
    'Q12': (
        'relacio_dispositiu',
        'La relació amb el dispositiu és de component o accessori?',
        'Identifica dispositiu, interfície i funció de control. Tria component si forma part del dispositiu, o accessori si compleix aquesta definició documentada. La manca de dispositiu no és una tercera categoria: deixa aquest valor buit i registra separadament control_dispositiu=false. Confirma el règim MDR per separat.',
    ),
    'Q13': (
        'accessori',
        'Està destinat específicament a permetre o assistir directament un dispositiu concret?',
        'Sí si el destí específic i l’assistència directa estan acreditats; No si només hi ha compatibilitat genèrica o ús independent. Identifica també règim i relació; no confonguis accessori amb software amb finalitat mèdica pròpia.',
    ),
    'Q14': (
        'regim_combinacio_clar',
        'S’ha resolt documentalment el règim de la combinació?',
        'Extreu components, límits de producte i règims aplicables. Sí si estan delimitats i el règim és clar; No si la combinació exigeix una anàlisi no resolta. Les combinacions complexes es deriven com a cas especial, no amb un percentatge de dades.',
    ),
    'Q19': (
        'Q19',
        'Quina fase i influència clínica té l’ús concret?',
        'Conserva fase, protocol, entorn i influència sobre decisions de persones. És context revisat, no un Sí/No de qualificació M05. Serveix per preparar M07 i la revisió d’àmbit M09; no concedeix una exclusió per dir «recerca».',
    ),
    'Q20': (
        'Q20',
        'Fabricació i ús queden dins una única entitat jurídica?',
        'Identifica entitats, desenvolupament, ús i transferències previstes. És context preparatori de M07: revisa separadament fabricacio_us_intern i sense_transferencia, i la resta de condicions in house. Aquesta descripció no acredita l’exempció.',
    ),
    'Q21': (
        'previ_comparable',
        'La qualificació prèvia és reutilitzable per a aquesta unitat?',
        'Compara emissor, règim, document, versió, finalitat i context amb el cas actual i Q22. Sí si la comparabilitat està revisada; No si hi ha diferències materials. No reutilitzis classe, via ni conformitat a partir d’una qualificació.',
    ),
    'Q22': (
        'previ_comparable',
        'Els canvis permeten conservar la comparabilitat prèvia?',
        'Extreu canvis de finalitat, versió, dades, integracions, població i ús. Sí si no alteren la comparabilitat documentada; No si la invaliden. Aquesta pregunta alimenta el mateix fet que Q21: una sola resposta ha de considerar totes dues.',
    ),
    'Q23': (
        'cas_especial',
        'Existeix una circumstància que requereix revisió fora de la via ordinària?',
        'Sí davant dubte material d’àmbit, combinació integral complexa, Annex XVI o altra circumstància acreditada que exigeix revisió experta; No si s’han descartat. Dir «recerca» no implica automàticament exclusió. Revisa separadament el possible conflicte RUO.',
    ),
    'Q24': (
        'finalitat_coherent',
        'Les evidències sustenten una finalitat coherent?',
        'Identifica ID, document, versió, data i pàgina/apartat; contrasta la finalitat amb Q03/Q06. Sí si concorda; No si la revisió acredita una desviació. Aportar documents no equival a verificar aquest fet: registra’ls també a Evidències.',
    ),
}

DETAILS = {
    'unitat': 'Registra id, solucio, versio, funcio, finalitat i context_us de la unitat exacta; compara amb la unitat del resultat M05. Aquests identificadors són textos, no categories Sí/No.',
    'dispositiu_controlat': 'Identifica unitat (id, solucio, versio, funcio, finalitat, context_us), règim MDR, classe i revisio documentada de la relació. En el paquet M06 és un objecte propi, no un fet booleà. No dedueixis la classe del software només de la classe declarada del dispositiu.',
    'control_dispositiu_detall': 'Contrasta la descripció amb el dispositiu identificat i els documents: funció afectada; dades, ordres o paràmetres que el software envia o modifica; diferència entre mostrar/transmetre i iniciar, aturar, ajustar o determinar el funcionament; confirmació o intervenció humana; i conseqüències d’una sortida errònia, tardana o absent. Registra els ID i localitzadors dels diagrames funcionals/de control, especificacions d’interfície, instruccions d’ús i documentació del fabricant. Aquesta narració orienta l’anàlisi d’excepcions, però no és una dada classificatòria executable ni una verificació per si sola.',
    'decisions_context': 'Extreu i conserva la cadena sortida → usuari → decisió de diagnòstic/teràpia → població → conseqüència de l’error. Aquest text és suport documental: trasllada les conclusions als fets separats decisio_diagnostic_terapia i impactes, sense substituir-los per la narració.',
    'classe_previa': 'Identifica unitat, regim, classe, autor, data, regles i revisio documentada. En M06 és un objecte propi: compara versió, finalitat i context; la discrepància amb el càlcul actual exigeix revisió, no copiar la classe sense contrast.',
    'revisio': 'Registra per CADA fet estat, evidencies (IDs), revisor, data_revisio i justificacio. Completar aquesta nota general no verifica tots els fets; usa també els controls individuals i les files de cribratge.',
    'models': 'Construeix una llista per model amb id, nom, versio, procedencia, tipus, funcio i revisio pròpia. El paquet M08 la rep a models, fora de fets. Si models_integrats=false verificat, la llista ha de ser buida; una API no acredita per si sola GPAI.',
    'classificacio_previa': 'Conserva autor, data, document, versió, finalitat i justificació de comparabilitat. Aquest registre documental no és un fet executable M08 ni substitueix la revisió dels elements actuals de la definició d’IA.',
    'monitoratge_fisiologic': 'Extreu quin procés fisiològic es segueix, durant quin període i per a quina finalitat; diferencia monitoratge d’una mesura puntual o d’una alerta administrativa. Un No aquí només descarta aquesta branca, no totes les altres regles de classificació.',
    'cribratge_mdr': 'El revisor/motor genera les 22 regles MDR (24 claus internes amb 11a/b/c) a partir de l’abast software i dels fets revisats. Conserva l’origen i la derivació; qualsevol excepció manual necessita evidència i justificació i pot requerir revisió experta.',
    'monitoratge_vital_perill_immediat': 'Identifica paràmetre vital, variació rellevant i cadena causal fins al perill immediat. No n’hi ha prou amb dir «monitoratge» o «pacient greu».',
    'impacte_mort_irreversible': 'Reconstrueix informació incorrecta → decisió clínica → mort/deteriorament irreversible, amb ús previst i mesures humanes existents. Valora la conseqüència potencial, no només la freqüència de l’error.',
    'impacte_greu_cirurgia': 'Reconstrueix informació incorrecta → decisió → deteriorament greu/intervenció quirúrgica. Contrasta també el supòsit més greu de mort o deteriorament irreversible.',
    'decisio_diagnostic_terapia': 'Identifica la sortida i la decisió de diagnòstic o tractament que utilitza aquesta informació; conservar un professional al circuit no descarta el fet.',
    'autonomia': 'Identifica qui especifica la sortida de cada cas i què genera el sistema independentment. Supervisió humana no equival a absència d’autonomia.',
    'adaptabilitat': 'Diferencia autoaprenentatge després del desplegament de versions actualitzades manualment. L’adaptabilitat no és una condició necessària per ser IA.',
    'inferencia': 'Identifica el mecanisme que deriva sortides de les entrades: aprenentatge automàtic o lògica/coneixement. No confonguis qualsevol càlcul amb inferència ni un simple nom comercial amb prova d’IA.',
    'equivalent': 'El Sí significa que està justificada la manca d’un equivalent que cobreixi adequadament la necessitat; NO significa que existeix un equivalent. Revisa necessitat clínica, cerca de mercat i comparació documentada.',
    'sense_transferencia': 'El Sí significa absència acreditada de transferència a una altra entitat jurídica. Mateix grup, campus o col·laboració no equival necessàriament a mateixa entitat.',
    'marc_nacional': 'Extreu jurisdicció, exigències aplicables i conclusió de la revisió experta. Un país escrit al formulari no acredita el compliment nacional.',
    'cobert_annex_i': 'Identifica el producte i la legislació concreta enumerada a l’annex I de l’AI Act, no l’annex I de requisits MDR. Cita el producte i la correspondència.',
    'sistema_o_component_seguretat': 'Extreu si la IA és ella mateixa el producte regulat o si està destinada a ser-ne un component de seguretat; no basta utilitzar-la al costat d’un dispositiu.',
    'avaluacio_tercer_requerida': 'Contrasta règim, classe i via revisada de M07. Sí si aquesta posada al mercat/servei requereix tercer; No si la via aplicable no el requereix. Una classe IIb sola no acredita totes les condicions d’alt risc IA.',
    'filtre_art_6_3_documentat': 'Identifica condició concreta invocada, documentació anterior al mercat/servei i justificació de l’absència de risc significatiu i influència material. No és un simple certificat d’opinió. Revisa perfilat separadament.',
    'perfilat_persones_fisiques': 'Extreu si el sistema avalua automàticament aspectes personals de persones físiques; no equival només a identificar-les. Un Sí impedeix usar el filtre de l’article 6(3) en aquesta branca.',
    'recerca_cientifica_exclusiva': 'Revisa exclusivitat de la finalitat científica del sistema/model i de les sortides, protocol i controls efectius. Un pilot clínic no és automàticament recerca científica exclusiva.',
    'prova_condicions_reals': 'Identifica entorn, participants, ús de sortides i finalitat prevista. Diferencia laboratori/simulació de prova real; no concedeix per si mateixa cap exclusió de recerca.',
    'revisio_editorial_humana': 'Identifica control editorial efectiu i qui assumeix responsabilitat de publicació. Una lectura informal no acredita necessàriament el supòsit complet de transparència.',
    'model_gpai_integrat': 'Identifica model i versió de l’inventari M08, document que acredita les característiques d’ús general i base de la declaració. Integrar un model o una API no és prova suficient de GPAI.',
    'model_gpai_risc_sistemic_declarat': 'Identifica model, document, emissor i fonament de la declaració/designació de risc sistèmic. No ho dedueixis de la marca, d’una API o de la classificació d’alt risc del sistema.',
}

PURPOSE = {
    'M01': 'Admissió i triatge de l’expedient; no és una classificació reguladora.',
    'M03': 'Revisió de comparabilitat abans de reutilitzar una classificació anterior.',
    'M04': 'Registre d’actors i rols; prepara la revisió de via M07, àmbit M09 i obligacions M14.',
    'M05': 'Qualificació de software en l’àmbit MDR. El resultat prepara M06, no acredita classe ni conformitat.',
    'M06': 'Classificació de software sota MDR; les regles aplicables s’avaluen conjuntament i el resultat prepara la via M07.',
    'M07': 'Via reguladora i necessitat de tercer; aquest resultat és rellevant per a M11, però no classifica per si sol l’alt risc IA.',
    'M08': 'Definició de sistema d’IA i inventari de models; prepara M09 i M13, sense resoldre risc ni GPAI.',
    'M09': 'Àmbit territorial/personal i exclusions AI Act; prepara les anàlisis M10–M13, sense determinar alt risc.',
    'M10': 'Detecció de pràctiques prohibides i supòsits que requereixen revisió experta; no és una autorització d’ús.',
    'M11': 'Via de producte d’alt risc IA: calen les condicions acumulatives d’annex I, producte/component i tercer. M12 és una via separada.',
    'M12': 'Via de cas d’ús d’alt risc IA, annex III i filtre art. 6(3); es conserva separada de M11.',
    'M13': 'Disparadors de revisió de transparència i GPAI; no concedeix conformitat ni resol les obligacions per rol.',
    'M14': 'Preparació de la matriu d’obligacions. No hi ha paquet jurídic aprovat que permeti completar-la automàticament.',
    'M15': 'Revisió d’evidències per obligació, subordinada a un paquet aplicable de M14.',
    'M16': 'Preparació de proposta de dictamen, condicionada a resultats, política i plantilla aprovats.',
    'M17': 'Registre de deliberació i decisió institucional; mai s’infereix una aprovació del peticionari.',
    'M18': 'Seguiment de condicions, incidents i canvis; un canvi pot requerir nova revisió de mòduls anteriors.',
}


# Fets de M05 que es responen amb Sí o No encara que el formulari no en declari el tipus booleà.
SI_NO_M05 = tuple(
    x[0]
    for x in M05.values()
    if x[0] not in ('Q02', 'Q19', 'Q20', 'relacio_dispositiu', 'fonts_en_us', 'predomini_qualitatiu')
)
# Fets de M05 que no tenen pregunta pròpia: camp, pregunta del revisor, què se n’extreu i de quines preguntes surten.
ADDICIONALS = [
    (
        'control_dispositiu',
        'Controla o influeix el funcionament d’un dispositiu?',
        'Extreu equip, interfície i acció de control de Q12. Sí si l’acció està documentada; No si s’ha descartat. Registra també règim i component/accessori; aquest fet no acredita una finalitat mèdica pròpia.',
        ['Q12'],
    ),
    (
        'regim_dispositiu',
        'Quin règim té el dispositiu controlat o assistit?',
        'Confirma que el dispositiu identificat a Q12/Q13 està sota MDR. Si no es pot confirmar, registra fora_abast; no imposis MDR per defecte.',
        ['Q12', 'Q13'],
    ),
]


def traca_de(rules, associated):
    """Quines regles llegeixen la pregunta; si el disseny no ho diu, la taula sencera del mòdul."""
    if not rules:
        return 'Sense taula de decisió executable vinculada: dada documental/preparatòria, no conclusió automàtica.'
    if not associated:
        # Explicit module-wide context, not a claim that every rule reads this field.
        return (
            'Taula del mòdul (no dependència individual): '
            + ', '.join(r['id'] for r in rules)
            + '. La destinació descriu la funció global; falta l’enllaç pregunta–regla explícit al disseny.'
        )
    return 'Regles vinculades a la pregunta: ' + '; '.join(r['id'] + ': ' + r.get('resultat', '') for r in associated)


def fonts_de(associated):
    """Les fonts de les regles vinculades a la pregunta, en l’ordre en què surten i sense repetir-ne cap."""
    fonts = []
    for r in associated:
        fonts.extend(r.get('fonts', []))
        if r.get('font'):
            fonts.append(
                r['font'] + ' ' + r.get('localitzador', '') + ' [' + r.get('naturalesa', 'criteri del paquet') + ']'
            )
    return list(dict.fromkeys(fonts))


def valor_de(id, field, type, options, detail):
    """Com s’ha de triar el valor del fet: segons el tipus de la pregunta, tret de dos casos propis de M05."""
    boolean = type in ('boolea', 'fet_boolea') if isinstance(type, str) else False
    if boolean or field in SI_NO_M05:
        choose = 'Sí = la condició concreta està acreditada; No = està acreditat que no es compleix. Desconegut = manca informació per resoldre-la. Contradictori és un estat de revisió, no un valor booleà. No converteixis silenci o manca de documents en No.'
    elif type == 'matriu_regles':
        choose = 'Revisa cada regla per separat: aplicable, no aplicable, pendent o contradictòria, amb evidència i justificació pròpies. No ometre una regla no equival a descartar-la.'
    elif type == 'cribratge_derivat':
        choose = 'No és una declaració del peticionari ni una verificació humana. El sistema calcula les files; si la documentació mostra una excepció, registra’n el valor, les evidències i la justificació i deriva-la a revisió experta quan no estigui coberta.'
    elif options:
        choose = (
            'Selecciona la categoria que descriu el cas documentat: '
            + ', '.join(options)
            + '. Si no pots decidir, deixa el valor desconegut; no triïs la primera opció per defecte.'
        )
    else:
        choose = 'Conserva el detall necessari (identificadors, versions, activitats o registres) en la forma exigida pel contracte. Aquest camp documental no és una categoria Sí/No; els fets de decisió es revisen separadament. El text no es transforma automàticament en una conclusió.'
    if field == 'relacio_dispositiu':
        choose = detail
    if id == 'Q02':
        choose = 'Afegeix actors i rols a les files estructurades; cada rol exigeix actor, règim, valor discret, evidència, estat i justificació propis.'
    return choose


def ajuda_de(q, module, rules):
    """L’ajuda d’una pregunta del formulari: què se n’extreu, com es tria el valor i quines regles la llegeixen."""
    id = q['id']
    field = q.get('camp', id)
    predicate = q['pregunta']
    detail = DETAILS.get(field, '')
    if id in M05:
        field, predicate, detail = M05[id]
    type = q.get('tipus', 'text')
    options = q.get('opcions', []) or (type if isinstance(type, list) else [])
    associated = [r for r in rules if id in r.get('preguntes', []) or r['id'] in q.get('regles', [])]
    if not detail:
        detail = (
            'Comprova específicament aquesta condició: '
            + predicate
            + ' Contrasta el text amb '
            + q.get(
                'evidencia',
                'la descripció funcional, els escenaris d’ús i els documents identificats amb versió i localitzador',
            )
            + '.'
        )
    return {
        'modul': module,
        'camp': field,
        'tipus': type,
        'opcions': options,
        'pregunta_peticionari': q['pregunta'],
        'pregunta_revisor': predicate,
        'extreu': detail,
        'valor': valor_de(id, field, type, options, detail),
        'destinacio': PURPOSE.get(module, 'Context de l’expedient; manca especificació de consum executable.'),
        'traça': traca_de(rules, associated),
        'fonts': fonts_de(associated),
    }


def fets_addicionals():
    """L’ajuda dels fets de M05 que es revisen a part de les preguntes de què surten."""
    extra = {}
    for field, predicate, detail, qs in ADDICIONALS:
        extra[field] = {
            'modul': 'M05',
            'camp': field,
            'pregunta_revisor': predicate,
            'pregunta_peticionari': 'Informació conjunta de ' + ', '.join(qs),
            'extreu': detail,
            'valor': detail,
            'destinacio': PURPOSE['M05'],
            'traça': 'Revisa conjuntament ' + ', '.join(qs) + '; fet separat del contracte M05.',
            'fonts': [],
        }
    return extra


def build():
    result = {}
    for path in sorted((ROOT / 'disseny').glob('M*/formulari.json')):
        form = json.loads(path.read_text(encoding='utf-8'))
        module = form.get('modul', path.parent.name[:3])
        table = path.with_name('taules-decisio.json')
        rules = json.loads(table.read_text(encoding='utf-8')).get('regles', []) if table.exists() else []
        for q in form.get('preguntes', []):
            result[q['id']] = ajuda_de(q, module, rules)
    return {
        'versio': '2.0.0',
        'estat': 'ajuda_operativa_no_aprovacio_juridica',
        'preguntes': result,
        'fets_addicionals': fets_addicionals(),
    }


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', newline='\n')
    payload = json.dumps(build(), ensure_ascii=False, separators=(',', ':'))
    if '--javascript' in sys.argv[1:]:
        print('window.CEDIAL_REVIEW_GUIDE = ' + payload + ';')
    else:
        print(payload)
