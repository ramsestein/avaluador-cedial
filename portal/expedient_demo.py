"""Expedient sintètic complet M00–M18 per a la demostració del portal.

Totes les dades són fictícies: no hi ha cap producte, document ni persona reals.

Cada entrada incorpora l’entrada de l’antecedent i l’empremta del resultat que el motor n’ha
calculat, igual que en un expedient real. Les entrades es construeixen en el moment d’executar,
de manera que les empremtes corresponen sempre al motor actual i no cal mantenir-les a mà.
"""

import json
import sys
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from motor_cedial import m06, m09, m10  # noqa: E402
from motor_cedial.__main__ import evaluate_module, summary  # noqa: E402
from motor_cedial.m05 import digest  # noqa: E402

EXPEDIENT = 'EXP-DEMO-2026-001'
DATA_AVALUACIO = '2026-12-05'
DATA_REVISIO = '2026-12-04'
UNITAT = {
    'id': 'DEMO-RETINA-1',
    'solucio': 'Solució sintètica de cribratge de retinopatia (cas fictici)',
    'versio': '1.0.0',
    'funcio': 'Detecció de retinopatia diabètica referible en retinografies',
    'finalitat': 'Indicar als professionals d’atenció primària quins pacients diabètics cal derivar a '
    'oftalmologia a partir de retinografies.',
    'context_us': 'Cribratge en atenció primària; un professional revisa cada resultat. Cas fictici sense '
    'pacients reals.',
}
ID_EVIDENCIA = 'E-SINTETICA'
EVIDENCIES = [
    {
        'id': ID_EVIDENCIA,
        'referencia': 'Memòria tècnica fictícia del cas de demostració',
        'localitzador': 'Hipòtesis del cas; no representa cap document real.',
    }
]

GRUPS = ['Base comuna', 'Producte sanitari (MDR)', 'Intel·ligència artificial (AI Act)', 'Governança']
PENDENT_PAQUET = (
    'Queda pendent expressament: aquesta versió del prototip no té cap paquet d’obligacions '
    'aprovat, i el motor no compon obligacions ni propostes sense aquest paquet.'
)
# Mòdul: (títol, grup, què fa, nota específica d’aquest exemple)
MODULS = {
    'M00': ('Context reproduïble', 0, 'Fixa la data, les versions i les empremtes dels paquets de regles.', ''),
    'M01': ('Admissió i delimitació', 0, 'Delimita l’expedient; l’admissió continua sent institucional.', ''),
    'M02': ('Fets i evidències', 0, 'Separa fets verificats, declarats, desconeguts i contradictoris.', ''),
    'M03': (
        'Classificacions prèvies',
        0,
        'Només reutilitza dimensions comparables i acreditades.',
        'L’exemple aporta una autoclassificació fictícia del fabricant com a classe IIa.',
    ),
    'M04': (
        'Actors i rols',
        0,
        'Valida els rols revisats; no els infereix automàticament.',
        'Fa servir els actors de l’exemple del repositori: un hospital i una empresa ficticis.',
    ),
    'M05': ('Qualificació de software MDR', 1, 'Decideix si la funció és un producte sanitari.', ''),
    'M06': ('Classificació MDR', 1, 'Proposa la classe i conserva la regla aplicada.', ''),
    'M07': ('Via reguladora', 1, 'Determina la via i si cal un organisme notificat.', ''),
    'M08': ('Sistema d’IA i models', 2, 'Comprova la definició de sistema d’IA i identifica els models.', ''),
    'M09': ('Àmbit de l’AI Act', 2, 'Comprova la connexió territorial i les exclusions.', ''),
    'M10': ('Pràctiques prohibides', 2, 'Cribra indicis de l’article 5; un indici deriva a revisió experta.', ''),
    'M11': ('Alt risc per producte', 2, 'Aplica la via vinculada a un producte regulat (article 6(1)).', ''),
    'M12': ('Alt risc per cas d’ús', 2, 'Revisa la via de l’annex III.', ''),
    'M13': ('Transparència i GPAI', 2, 'Genera disparadors de revisió, no obligacions finals.', ''),
    'M14': ('Obligacions', 3, 'Compon obligacions només amb un paquet normatiu aprovat.', PENDENT_PAQUET),
    'M15': ('Evidències', 3, 'Comprova la cobertura documental de les obligacions.', PENDENT_PAQUET),
    'M16': ('Proposta', 3, 'Prepara la proposta; no adopta cap conclusió institucional.', PENDENT_PAQUET),
    'M17': (
        'Validació institucional',
        3,
        'Registra la decisió, que pertany al CEDIAL.',
        'Queda pendent: en aquest exemple no hi ha cap decisió del CEDIAL.',
    ),
    'M18': (
        'Seguiment',
        3,
        'Obre una reavaluació si hi ha canvis, incidents o fonts noves.',
        'Per mostrar el seguiment, aquesta entrada SIMULA una decisió favorable. Aquesta decisió no existeix.',
    ),
}


def obs(valor):
    """Observació verificada del cas sintètic."""
    return {
        'valor': valor,
        'estat': 'verificat',
        'evidencies': [ID_EVIDENCIA],
        'revisor': 'REVISOR FICTICI',
        'data_revisio': DATA_REVISIO,
        'justificacio': 'Hipòtesi del cas sintètic de demostració.',
    }


def fets(valors):
    return {nom: obs(valor) for nom, valor in valors.items()}


def base(schema):
    return {
        'schema_version': schema,
        'expedient': EXPEDIENT,
        'data_avaluacio': DATA_AVALUACIO,
        'unitat': deepcopy(UNITAT),
    }


FETS_M05 = {
    'unitat_delimitada': True,
    'finalitat_coherent': True,
    'es_software': True,
    'cas_especial': False,
    'finalitat_medica_propia': True,
    'control_dispositiu': False,
    'accessori': False,
    'accio_mes_enlla': True,
    'benefici_individual': True,
    'finalitat_mdr': True,
}


def cribratge_m06():
    """Matriu de regles de l’annex VIII: només la 11a és aplicable en aquest cas."""
    files = {}
    for regla in [str(n) for n in range(1, 23) if n != 11] + ['11a', '11b', '11c']:
        if regla in m06.AUTO_SCOPE_RULES:
            files[regla] = {
                'valor': 'no_aplicable',
                'estat': 'derivat',
                'origen': 'abast_software',
                'derivacio': 'M06-G12',
                'evidencies': [],
                'justificacio': 'Exclusió derivada de l’abast software del cas sintètic.',
            }
        else:
            files[regla] = obs('aplicable' if regla == '11a' else 'no_aplicable')
    return files


def executa():
    """Executa els 19 mòduls en ordre i retorna, per a cadascun, l’entrada, el resultat i l’informe."""
    passos, resultats = [], {}

    def run(modul, entrada):
        resultat, informe = evaluate_module(modul, entrada)
        conclusio, regim = summary(modul, resultat)
        titol, grup, descripcio, nota = MODULS[modul]
        passos.append(
            {
                'modul': modul,
                'titol': titol,
                'grup': GRUPS[grup],
                'descripcio': descripcio,
                'nota': nota,
                'estat': resultat['estat'],
                'conclusio': conclusio,
                'regim': regim,
                'entrada': entrada,
                'resultat': resultat,
                'informe': informe,
            }
        )
        resultats[modul] = resultat
        return entrada

    def empremta(modul):
        return digest(resultats[modul])

    # Base comuna: context, admissió, fets, classificacions prèvies i actors.
    run('M00', {'schema_version': 'M00-1.0', 'expedient': EXPEDIENT, 'data_avaluacio': DATA_AVALUACIO})
    run(
        'M01',
        dict(
            base('M01-1.0'),
            fase='pilot',
            sollicitant='Servei fictici d’oftalmologia',
            responsables=['Responsable funcional fictici', 'Responsable tècnic fictici'],
            conflictes_interes=['Cap conflicte declarat'],
            derivacions_inicials=['privacitat', 'seguretat'],
            evidencies=deepcopy(EVIDENCIES),
        ),
    )
    run('M02', dict(base('M02-1.0'), evidencies=deepcopy(EVIDENCIES), fets=fets(FETS_M05)))
    previa = {
        'id': 'AUTOCLASSIFICACIO-FABRICANT',
        'regim': 'MDR',
        'categoria': 'IIa',
        'emissor': 'Fabricant fictici',
        'data': '2026-11-15',
        'document': 'Documentació tècnica fictícia',
        'versio': '1.0.0',
        'unitat': deepcopy(UNITAT),
        'justificacio': 'Regla 11 de l’annex VIII declarada pel fabricant fictici.',
    }
    run(
        'M03',
        dict(
            base('M03-1.0'),
            classificacio_previa=previa,
            evidencies=deepcopy(EVIDENCIES),
            fets=fets(
                {
                    'mateixa_unitat': True,
                    'mateix_context': True,
                    'mateix_regim': True,
                    'emissor_identificat': True,
                    'canvis_materials': False,
                }
            ),
        ),
    )
    m04 = json.loads((ROOT / 'exemples/M04/entrada-actors-rols.json').read_text(encoding='utf-8'))
    m04.update(expedient=EXPEDIENT, data_avaluacio=DATA_AVALUACIO, unitat=deepcopy(UNITAT))
    run('M04', m04)

    # Branca MDR: qualificació, classificació i via.
    m05 = dict(base('2.0'), evidencies=deepcopy(EVIDENCIES), context={'fase': 'consulta'}, fets=fets(FETS_M05))
    del m05['expedient']  # el contracte M05 no té aquest camp
    run('M05', m05)
    fets_m06: dict[str, object] = {
        nom: False
        for nom in [
            'impacte_mort_irreversible',
            'impacte_greu_cirurgia',
            'monitoratge_fisiologic',
            'monitoratge_vital_perill_immediat',
            'contracepcio',
            'bucle_tancat',
        ]
    }
    fets_m06.update(decisio_diagnostic_terapia=True, mateixa_unitat=True, relacio='independent')
    m06_entrada = run(
        'M06',
        dict(
            base('M06-2.0'),
            entrada_m05=m05,
            resultat_m05_sha256=empremta('M05'),
            evidencies=deepcopy(EVIDENCIES),
            fets=fets(fets_m06),
            cribratge={'MDR': cribratge_m06()},
        ),
    )
    m07 = run(
        'M07',
        dict(
            base('M07-2.0'),
            entrada_m06=m06_entrada,
            resultat_m06_sha256=empremta('M06'),
            evidencies=deepcopy(EVIDENCIES),
            fets=fets(
                {
                    'mateixa_unitat': True,
                    'rol_revisat': True,
                    'via_solicitada': 'ordinaria',
                    'via_especial': False,
                    'esteril': False,
                    'funcio_mesura': False,
                    'quirurgic_reutilitzable': False,
                }
            ),
        ),
    )

    # Branca AI Act: sistema, àmbit, prohibicions, alt risc i transparència.
    model = {
        'id': 'MODEL-RETINA-1',
        'nom': 'Xarxa convolucional fictícia',
        'versio': 'v1',
        'procedencia': 'propi',
        'tipus': 'aprenentatge_automatic',
        'funcio': 'Classificar retinografies com a referibles o no.',
        'revisio': obs(True),
    }
    m08 = run(
        'M08',
        dict(
            base('M08-1.0'),
            evidencies=deepcopy(EVIDENCIES),
            models=[model],
            fets=fets(
                {
                    'unitat_delimitada': True,
                    'arquitectura_descrita': True,
                    'sistema_maquina': True,
                    'autonomia': True,
                    'adaptabilitat': False,
                    'objectius': True,
                    'inferencia': True,
                    'tecnica': 'aprenentatge_automatic',
                    'sortida': True,
                    'influencia_entorn': True,
                    'models_integrats': True,
                }
            ),
        ),
    )
    fets_m09 = {nom: False for nom in sorted(m09.FACTS)}
    fets_m09.update(
        mateixa_unitat=True,
        actors_i_territori_revisats=True,
        desplegador_ue=True,
        proveidor_o_posada_mercat_ue=True,
        persones_afectades_ue=True,
        sortida_uses_ue=True,
    )
    m09_entrada = run(
        'M09',
        dict(
            base('M09-1.0'),
            entrada_m08=m08,
            resultat_m08_sha256=empremta('M08'),
            evidencies=deepcopy(EVIDENCIES),
            fets=fets(fets_m09),
        ),
    )
    fets_m10 = {nom: False for nom in sorted(m10.FACTS)}
    fets_m10['mateixa_unitat'] = True
    m10_entrada = run(
        'M10',
        dict(
            base('M10-1.0'),
            entrada_m09=m09_entrada,
            resultat_m09_sha256=empremta('M09'),
            evidencies=deepcopy(EVIDENCIES),
            fets=fets(fets_m10),
        ),
    )
    cadena = {
        'entrada_m09': m09_entrada,
        'sha_m09': empremta('M09'),
        'entrada_m10': m10_entrada,
        'sha_m10': empremta('M10'),
    }
    run(
        'M11',
        dict(
            base('M11-1.0'),
            entrada_m07=m07,
            sha_m07=empremta('M07'),
            **cadena,
            evidencies=deepcopy(EVIDENCIES),
            fets=fets(
                {
                    'mateixa_unitat': True,
                    'cobert_annex_i': True,
                    'sistema_o_component_seguretat': True,
                    'avaluacio_tercer_requerida': resultats['M07']['avaluacio_tercers_requerida'],
                }
            ),
        ),
    )
    run(
        'M12',
        dict(
            base('M12-1.0'),
            **cadena,
            evidencies=deepcopy(EVIDENCIES),
            fets=fets(
                {
                    'mateixa_unitat': True,
                    'cas_annex_iii': 'cap',
                    'filtre_art_6_3_documentat': False,
                    'perfilat_persones_fisiques': False,
                }
            ),
        ),
    )
    fets_m13 = {
        nom: False
        for nom in [
            'interaccio_directa_persona',
            'origen_artificial_obvi',
            'sortida_sintetica',
            'edicio_estandard_sense_canvi_semantic',
            'deteccio_emocio_o_categoritzacio_biometrica',
            'contingut_deepfake',
            'text_interes_public_generat',
            'revisio_editorial_humana',
            'model_gpai_integrat',
            'model_gpai_risc_sistemic_declarat',
        ]
    }
    fets_m13['mateixa_unitat'] = True
    run(
        'M13',
        dict(
            base('M13-1.0'),
            entrada_m08=m08,
            sha_m08=empremta('M08'),
            **cadena,
            evidencies=deepcopy(EVIDENCIES),
            fets=fets(fets_m13),
        ),
    )

    # Governança: obligacions, evidències, proposta, validació i seguiment.
    m14 = run(
        'M14',
        dict(
            base('M14-1.0'),
            resultats_parcials={},
            fase='pre-implantacio',
            rols_revisats=[],
            paquet_obligacions={'estat': 'pendent'},
            dates_rellevants={},
        ),
    )
    m15 = run(
        'M15',
        dict(
            base('M15-2.0'),
            entrada_m14=m14,
            resultat_m14_sha256=empremta('M14'),
            evidencies=[],
            revisions=[],
            derivacions=[],
        ),
    )
    run(
        'M16',
        dict(
            base('M16-2.0'),
            entrada_m15=m15,
            resultat_m15_sha256=empremta('M15'),
            resultats={},
            bloquejos=[],
            politica_conclusio={'id': 'P-CONCLUSIO', 'versio': '0.1', 'estat': 'pendent'},
            plantilla_versionada={'id': 'T-DICTAMEN', 'versio': '0.1', 'estat': 'pendent'},
            seguiment=[],
        ),
    )
    proposta = 'PROP-' + EXPEDIENT
    run(
        'M17',
        {
            'schema_version': 'M17-1.0',
            'expedient': EXPEDIENT,
            'data_avaluacio': DATA_AVALUACIO,
            'proposta_id': proposta,
            'deliberacio': {},
            'participants': ['Comitè fictici'],
            'abstencions': [],
            'decisio_institucional': {
                'estat': 'pendent',
                'data': None,
                'responsable': None,
                'justificacio': None,
                'signatura': None,
            },
            'condicions': [],
        },
    )
    # M18 només té sentit després d’una decisió del CEDIAL: aquí se’n simula una, com fa l’exemple del repositori.
    run(
        'M18',
        {
            'schema_version': 'M18-1.0',
            'expedient': EXPEDIENT,
            'data_avaluacio': DATA_AVALUACIO,
            'decisio_m17': {'estat': 'favorable', 'proposta_id': proposta, 'versio': '0.1'},
            'condicions': [],
            'incidents': [],
            'canvis': [],
            'fonts_noves': [],
        },
    )
    return passos


if __name__ == '__main__':
    for pas in executa():
        print(f"{pas['modul']}: {pas['estat']}: {pas['conclusio']} / {pas['regim']}")
