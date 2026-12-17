import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from motor_cedial.m19 import (
    SIGNATURE_MARKER,
    applicability_note,
    draft_document,
    evaluate,
    orientation_document,
    sign_document,
)


REVIEWER = 'Revisor/a de prova'
DATE = '2028-09-01'


def fact(**values):
    return {
        'versio': '1.0',
        'estat': 'complet',
        'revisor': REVIEWER,
        'data_revisio': DATE,
        **values,
    }


def document_fact(evidence_id, decision='si'):
    return fact(evidencia_id=evidence_id, evidencies=[evidence_id], document_correspon_producte=decision)


def high_risk_actors():
    return {
        'versio': '2.2',
        'actors': [
            {
                'nom': 'Fabricant Demo, SL',
                'identificador_agent_economic': 'ES-MF-000000001',
                'enllac': 'https://example.org/proveidor',
                'rol_declarat': 'proveidor',
            },
            {
                'nom': 'Consorci Hospital Clínic de Barcelona',
                'identificador_agent_economic': 'Q0802070C',
                'enllac': 'https://www.clinicbarcelona.org/',
                'rol_declarat': 'desplegador',
            },
        ],
    }


def commercial_base():
    return {
        'format': 'cedial-formulari-preparacio-1.0',
        'identitat': {
            'expedient': 'M19-DEMO-001',
            'data_avaluacio': '2028-09-01',
            'tipus_software': 'software_comercialitzat_codi_obert',
            'tipus_peticio_comercial': 'avaluacio_solucio_comercial_previa_compra_contractacio',
            'solucio': 'Software Demo IA',
            'versio': '2.0',
            'nom_fabricant': 'Fabricant Demo, SL',
        },
        'documents': {},
        'evidencies': [],
        'revisio_comercial': {'versio': '1.0', 'entrades': {}},
    }


def annex_i(risk_class='IIa', request=None, third_party_required=False, certificate_for_i_a=False):
    data = commercial_base()
    identity = data['identitat']
    identity.update(
        {
            'annex_i_ai_act': True,
            'annex_iii_ai_act': False,
            'udi_di_producte': 'UDI-DEMO-001',
        }
    )
    if request:
        identity['tipus_peticio_comercial'] = request
    data['documents'] = {
        'declaracio_conformitat': {'nom': 'declaracio.pdf'},
        'instruccions_us': {'nom': 'ifu.pdf'},
    }
    evidence = [{'id': 'E01'}, {'id': 'E02'}]
    entries = data['revisio_comercial']['entrades']
    if risk_class not in {'I', 'A'} or third_party_required or certificate_for_i_a:
        data['documents']['certificat_ce_organisme_notificat'] = {'nom': 'certificat.pdf'}
        evidence.append({'id': 'E03'})
        entries['validacio_certificat_ce_organisme_notificat'] = document_fact('E03')
    data['evidencies'] = evidence
    legislation = 'ivdr' if risk_class in {'A', 'B', 'C', 'D'} else 'mdr'
    classification = (
        'baix_risc_mdr_ivdr_classe_i_a' if risk_class in {'I', 'A'} and not third_party_required else 'alt_risc_annex_i'
    )
    entries.update(
        {
            'classificacio_via_reguladora_ia': fact(
                classificacio=classification, via='annex_i', via_declarada='annex_i'
            ),
            'validacio_declaracio_conformitat': document_fact('E01'),
            'validacio_instruccions_us': document_fact('E02'),
            'validacio_adequacio_us_hospitalari': fact(
                evidencia_id='E02', evidencies=['E02'], context_i_finalitat_alineats='si'
            ),
            'informacio_eudamed_producte': fact(
                udi_di='UDI-DEMO-001',
                legislacio_aplicable=legislation,
                classe_risc=risk_class,
                basic_udi_di='BASIC-UDI-DEMO-001',
                codi_emdn='V92 Software sanitari',
            ),
        }
    )
    data['revisio_comercial']['actors_ia'] = high_risk_actors()
    if risk_class in {'I', 'A'}:
        entries['validacio_classificacio_sense_organisme_notificat'] = fact(classificacio_correcta='si')
        entries['validacio_avaluacio_conformitat_tercer_annex_i'] = fact(
            avaluacio_conformitat_tercer_exigida=('si' if third_party_required else 'no')
        )
    return data


def annex_iii(request=None):
    data = commercial_base()
    identity = data['identitat']
    identity.update({'annex_i_ai_act': False, 'annex_iii_ai_act': True})
    if request:
        identity['tipus_peticio_comercial'] = request
    data['annex_iii'] = {
        'identificador_producte': 'IA-ALT-RISC-001',
        'documents': {
            'declaracio_conformitat': {'nom': 'declaracio.pdf'},
            'instruccions_us': {'nom': 'ifu.pdf'},
        },
    }
    data['evidencies'] = [{'id': 'E01'}, {'id': 'E02'}]
    data['revisio_comercial']['entrades'] = {
        'classificacio_via_reguladora_ia': fact(
            classificacio='alt_risc_annex_iii', via='annex_iii', via_declarada='annex_iii'
        ),
        'validacio_declaracio_conformitat': document_fact('E01'),
        'validacio_instruccions_us': document_fact('E02'),
        'validacio_adequacio_us_hospitalari': fact(
            evidencia_id='E02', evidencies=['E02'], context_i_finalitat_alineats='si'
        ),
        'validacio_registre_ia_alt_risc': fact(registre_correspon_producte='si'),
        'validacio_exclusio_mdr_ivdr': fact(exclusio_justificada='si'),
    }
    data['revisio_comercial']['actors_ia'] = high_risk_actors()
    return data


def low_risk(request=None, formal_scope='no', provider_high_risk=''):
    data = commercial_base()
    identity = data['identitat']
    identity.update({'annex_i_ai_act': False, 'annex_iii_ai_act': False})
    if request:
        identity['tipus_peticio_comercial'] = request
    data['revisio_comercial']['entrades'] = {
        'classificacio_via_reguladora_ia': fact(
            classificacio=(
                'baix_risc_annex_iii_exclos_proveidor'
                if formal_scope == 'si' and provider_high_risk == 'no'
                else 'baix_risc'
            ),
            via='baix_risc',
            via_declarada='baix_risc',
        ),
        'validacio_exclusio_mdr_ivdr': fact(exclusio_justificada='si'),
        'validacio_exclusio_annex_iii': fact(
            versio='1.2',
            encaixa_formalment_annex_iii=formal_scope,
            proveidor_comercialitza_alt_risc=provider_high_risk,
            dades_declarades=None,
        ),
    }
    return data


class M19Tests(unittest.TestCase):
    def test_annex_i_mdr_iia_es_alt_risc_i_prepara_dictamen_condicionat(self):
        result = evaluate(annex_i())
        self.assertEqual(result['estat'], 'dictamen_favorable_condicionado')
        self.assertEqual(result['via_revisada'], 'annex_i')
        self.assertEqual(result['qualificacio_risc_ia'], 'alt_risc')
        self.assertEqual(result['classificacio_reguladora_ia'], 'alt_risc_annex_i')
        self.assertTrue(result['signatura_habilitada'])
        self.assertIn('26(1)', [row['article'] for row in result['condicions_implementacio']])
        self.assertIn('4', [row['article'] for row in result['condicions_implementacio']])
        self.assertTrue(result['hospital_es_organisme_public'])
        self.assertEqual(result['rol_hospital'], 'desplegador')
        self.assertEqual([actor['rol_declarat'] for actor in result['actors_llei_ia']], ['proveidor', 'desplegador'])
        draft = draft_document(result)
        self.assertIn('# Dictamen CEDIAL — software comercial', draft)
        self.assertIn('Classe IIa', draft)
        self.assertIn('## Actors de la Llei d’IA', draft)
        self.assertIn('| Fabricant Demo, SL | ES-MF-000000001 | proveidor |', draft)
        self.assertIn('| Consorci Hospital Clínic de Barcelona | Q0802070C | desplegador |', draft)
        self.assertIn(SIGNATURE_MARKER, draft)

    def test_annex_i_mdr_i_es_baix_risc_i_prepara_dictamen_sense_condicions(self):
        result = evaluate(annex_i('I'))
        self.assertEqual(result['estat'], 'dictamen_favorable_condicionado')
        self.assertEqual(result['qualificacio_risc_ia'], 'baix_risc')
        self.assertIn('4', [row['article'] for row in result['condicions_implementacio']])
        self.assertIn('article 6(1)', draft_document(result))
        self.assertIn('article 4', draft_document(result))

    def test_annex_i_mdr_i_registra_baix_risc_de_classe_i_a(self):
        data = annex_i('I')
        result = evaluate(data)
        self.assertEqual(result['estat'], 'dictamen_favorable_condicionado')
        self.assertEqual(result['via_revisada'], 'annex_i')
        self.assertEqual(result['qualificacio_risc_ia'], 'baix_risc')
        self.assertEqual(result['classificacio_reguladora_ia'], 'baix_risc_mdr_ivdr_classe_i_a')

    def test_annex_i_ivdr_a_registra_baix_risc_de_classe_i_a(self):
        data = annex_i('A')
        result = evaluate(data)
        self.assertEqual(result['estat'], 'dictamen_favorable_condicionado')
        self.assertEqual(result['qualificacio_risc_ia'], 'baix_risc')
        self.assertEqual(result['classificacio_reguladora_ia'], 'baix_risc_mdr_ivdr_classe_i_a')

    def test_annex_i_mdr_i_amb_tercer_i_certificat_es_alt_risc(self):
        result = evaluate(annex_i('I', third_party_required=True))
        self.assertEqual(result['estat'], 'dictamen_favorable_condicionado')
        self.assertEqual(result['qualificacio_risc_ia'], 'alt_risc')
        self.assertEqual(result['classificacio_reguladora_ia'], 'alt_risc_annex_i')
        self.assertIn('26(1)', [row['article'] for row in result['condicions_implementacio']])

    def test_annex_i_mdr_i_amb_tercer_no_admet_baix_risc(self):
        data = annex_i('I', third_party_required=True)
        data['revisio_comercial']['entrades']['classificacio_via_reguladora_ia']['classificacio'] = (
            'baix_risc_mdr_ivdr_classe_i_a'
        )
        result = evaluate(data)
        self.assertEqual(result['estat'], 'revision_manual')
        self.assertIn('classificacio_via_reguladora_ia', result['revisio_manual'])

    def test_annex_i_mdr_i_requereix_fet_sobre_intervencio_de_tercer(self):
        data = annex_i('I')
        data['revisio_comercial']['entrades'].pop('validacio_avaluacio_conformitat_tercer_annex_i')
        result = evaluate(data)
        self.assertEqual(result['estat'], 'revision_manual')
        self.assertIn('validacio_avaluacio_conformitat_tercer_annex_i', result['revisio_manual'])

    def test_annex_i_mdr_iia_no_admet_classificacio_revisada_de_baix_risc(self):
        data = annex_i('IIa')
        data['revisio_comercial']['entrades']['classificacio_via_reguladora_ia']['classificacio'] = (
            'baix_risc_mdr_ivdr_classe_i_a'
        )
        result = evaluate(data)
        self.assertEqual(result['estat'], 'revision_manual')
        self.assertIn('classificacio_via_reguladora_ia', result['revisio_manual'])

    def test_classificacio_i_no_es_subsanacio(self):
        data = annex_i('I')
        data['revisio_comercial']['entrades']['validacio_classificacio_sense_organisme_notificat'][
            'classificacio_correcta'
        ] = 'no'
        result = evaluate(data)
        self.assertEqual(result['estat'], 'pendiente_subsanacion')

    def test_classificacio_i_tambe_es_exigida_si_el_certificat_aportat_no_es_valid(self):
        data = annex_i('I')
        data['documents']['certificat_ce_organisme_notificat'] = {'nom': 'certificat.pdf'}
        data['evidencies'].append({'id': 'E03'})
        data['revisio_comercial']['entrades']['validacio_certificat_ce_organisme_notificat'] = document_fact(
            'E03', 'no'
        )
        data['revisio_comercial']['entrades'].pop('validacio_classificacio_sense_organisme_notificat')
        result = evaluate(data)
        self.assertEqual(result['estat'], 'revision_manual')
        self.assertIn('validacio_classificacio_sense_organisme_notificat', result['revisio_manual'])

    def test_classificacio_i_tambe_es_exigida_si_el_certificat_aportat_es_valid(self):
        data = annex_i('I')
        data['documents']['certificat_ce_organisme_notificat'] = {'nom': 'certificat.pdf'}
        data['evidencies'].append({'id': 'E03'})
        data['revisio_comercial']['entrades']['validacio_certificat_ce_organisme_notificat'] = document_fact(
            'E03', 'si'
        )
        data['revisio_comercial']['entrades'].pop('validacio_classificacio_sense_organisme_notificat')
        result = evaluate(data)
        self.assertEqual(result['estat'], 'revision_manual')
        self.assertIn('validacio_classificacio_sense_organisme_notificat', result['revisio_manual'])

    def test_annex_iii_es_alt_risc_i_requereix_condicions_26_27_i_49(self):
        result = evaluate(annex_iii())
        self.assertEqual(result['estat'], 'dictamen_favorable_condicionado')
        self.assertEqual(result['via_revisada'], 'annex_iii')
        self.assertEqual(result['qualificacio_risc_ia'], 'alt_risc')
        self.assertEqual(result['classificacio_reguladora_ia'], 'alt_risc_annex_iii')
        articles = [row['article'] for row in result['condicions_implementacio']]
        self.assertIn('26(5)', articles)
        self.assertIn('27', articles)
        self.assertIn('49(3)', articles)

    def test_us_hospitalari_fora_de_la_indicacio_requereix_revisio_manual(self):
        key = 'validacio_adequacio_us_hospitalari'
        for case in (annex_i, annex_iii):
            with self.subTest(case=case.__name__):
                data = case()
                data['revisio_comercial']['entrades'][key]['context_i_finalitat_alineats'] = 'no'
                result = evaluate(data)
                self.assertEqual(result['estat'], 'revision_manual')
                self.assertEqual(result['revisio_manual'], [key])
                self.assertNotIn(key, result['pendents'])
                self.assertFalse(result['signatura_habilitada'])

    def test_alt_risc_sense_actors_requereix_subsanacio(self):
        data = annex_iii()
        data['revisio_comercial'].pop('actors_ia')
        result = evaluate(data)
        self.assertEqual(result['estat'], 'pendiente_subsanacion')
        self.assertIn('actors_llei_ia', result['pendents'])
        self.assertFalse(result['dictamen_emissible'])

    def test_exclusio_mdr_ivdr_desfavorable_requereix_subsanacio(self):
        key = 'validacio_exclusio_mdr_ivdr'
        for case in (annex_iii, low_risk):
            with self.subTest(case=case.__name__):
                data = case()
                data['revisio_comercial']['entrades'][key]['exclusio_justificada'] = 'no'
                result = evaluate(data)
                self.assertEqual(result['estat'], 'pendiente_subsanacion')
                self.assertEqual(result['pendents'], [key])

    def test_exclusio_mdr_ivdr_absent_requereix_revisio_manual(self):
        key = 'validacio_exclusio_mdr_ivdr'
        for case in (annex_iii, low_risk):
            with self.subTest(case=case.__name__):
                data = case()
                entries = data['revisio_comercial']['entrades']
                del entries[key]
                result = evaluate(data)
                self.assertEqual(result['estat'], 'revision_manual')
                self.assertEqual(result['revisio_manual'], [key])

    def test_consulta_inicial_alt_risc_sense_actors_requereix_subsanacio(self):
        data = annex_iii('consulta_inicial')
        data['revisio_comercial'].pop('actors_ia')
        result = evaluate(data)
        self.assertEqual(result['estat'], 'pendiente_subsanacion')
        self.assertIn('actors_llei_ia', result['pendents'])

    def test_alt_risc_amb_camp_d_actor_buit_requereix_subsanacio(self):
        data = annex_i()
        data['revisio_comercial']['actors_ia']['actors'][0]['nom'] = ''
        result = evaluate(data)
        self.assertEqual(result['estat'], 'pendiente_subsanacion')
        self.assertIn('actors_llei_ia', result['pendents'])

    def test_alt_risc_amb_enllac_d_actor_invalid_requereix_subsanacio(self):
        data = annex_i()
        data['revisio_comercial']['actors_ia']['actors'][0]['enllac'] = 'no-es-url'
        result = evaluate(data)
        self.assertEqual(result['estat'], 'pendiente_subsanacion')
        self.assertIn('actors_llei_ia', result['pendents'])

    def test_alt_risc_amb_desplegador_que_no_es_l_hospital_requereix_revisio_manual(self):
        data = annex_iii()
        data['revisio_comercial']['actors_ia']['actors'][1]['identificador_agent_economic'] = 'ALTRE-NIF'
        result = evaluate(data)
        self.assertEqual(result['estat'], 'revision_manual')
        self.assertIn('actors_llei_ia', result['revisio_manual'])

    def test_alt_risc_amb_esquema_historic_d_actors_requereix_revisio_manual(self):
        data = annex_iii()
        data['revisio_comercial']['actors_ia']['versio'] = '2.1'
        result = evaluate(data)
        self.assertEqual(result['estat'], 'revision_manual')
        self.assertIn('actors_llei_ia', result['revisio_manual'])

    def test_alt_risc_admet_representant_autoritzat_addicional(self):
        data = annex_iii()
        data['revisio_comercial']['actors_ia']['actors'].append(
            {
                'nom': 'Representant Demo, SL',
                'identificador_agent_economic': 'ES-AR-000000001',
                'enllac': 'https://example.org/representant',
                'rol_declarat': 'representant_autoritzat',
            }
        )
        result = evaluate(data)
        self.assertEqual(result['estat'], 'dictamen_favorable_condicionado')
        self.assertEqual(
            [actor['rol_declarat'] for actor in result['actors_llei_ia']],
            ['proveidor', 'desplegador', 'representant_autoritzat'],
        )
        self.assertIn('| Representant Demo, SL | ES-AR-000000001 | representant_autoritzat |', draft_document(result))

    def test_alt_risc_amb_dos_proveidors_requereix_revisio_manual(self):
        data = annex_i()
        data['revisio_comercial']['actors_ia']['actors'].append(
            {
                'nom': 'Segon proveïdor, SL',
                'identificador_agent_economic': 'ES-MF-000000002',
                'enllac': 'https://example.org/segon-proveidor',
                'rol_declarat': 'proveidor',
            }
        )
        result = evaluate(data)
        self.assertEqual(result['estat'], 'revision_manual')
        self.assertIn('actors_llei_ia', result['revisio_manual'])

    def test_baix_risc_fora_dels_annexos_prepara_dictamen_sense_udi(self):
        result = evaluate(low_risk())
        self.assertEqual(result['estat'], 'dictamen_favorable_condicionado')
        self.assertEqual(result['via_revisada'], 'baix_risc')
        self.assertEqual(result['qualificacio_risc_ia'], 'baix_risc')
        self.assertEqual(result['classificacio_reguladora_ia'], 'baix_risc')
        self.assertNotIn('udi_di', result['capcalera'])

    def test_baix_risc_annex_iii_formalment_inclos_i_declarat_no_alt_risc_prepara_dictamen(self):
        data = low_risk(formal_scope='si', provider_high_risk='no')
        data['revisio_comercial']['entrades']['validacio_exclusio_annex_iii']['dades_declarades'] = {
            'identificador_producte': 'AI-BAIX-001',
            'enllac_plataforma_ia_alt_risc': 'https://example.org/registre',
            'agents_economics': [
                {
                    'identificador_agent_economic': 'ES-MF-001',
                    'enllac': 'https://example.org/registre',
                    'rol': 'proveidor',
                }
            ],
        }
        result = evaluate(data)
        self.assertEqual(result['estat'], 'dictamen_favorable_condicionado')
        self.assertEqual(result['classificacio_reguladora_ia'], 'baix_risc_annex_iii_exclos_proveidor')
        self.assertIn('4', [row['article'] for row in result['condicions_implementacio']])
        self.assertTrue(result['dictamen_emissible'])
        self.assertTrue(result['signatura_habilitada'])

    def test_baix_risc_annex_iii_formalment_inclos_i_no_declarat_es_subsanable(self):
        result = evaluate(low_risk(formal_scope='si', provider_high_risk='si'))
        self.assertEqual(result['estat'], 'pendiente_subsanacion')
        self.assertIn('validacio_exclusio_annex_iii', result['pendents'])

    def test_baix_risc_annex_iii_indeterminat_requereix_revisio_manual(self):
        result = evaluate(low_risk(formal_scope='no_es_pot_determinar'))
        self.assertEqual(result['estat'], 'revision_manual')
        self.assertIn('validacio_exclusio_annex_iii', result['revisio_manual'])

    def test_camp_invers_retirat_deixa_annex_iii_en_revisio_manual(self):
        data = low_risk(formal_scope='si', provider_high_risk='no')
        exclusion = data['revisio_comercial']['entrades']['validacio_exclusio_annex_iii']
        exclusion['proveidor_comercialitza_no_alt_risc'] = 'si'
        exclusion.pop('proveidor_comercialitza_alt_risc')
        result = evaluate(data)
        self.assertEqual(result['estat'], 'revision_manual')
        self.assertIn('validacio_exclusio_annex_iii', result['revisio_manual'])

    def test_exclusio_annex_iii_sense_encaix_formal_deixa_revisio_manual(self):
        data = low_risk()
        data['revisio_comercial']['entrades']['validacio_exclusio_annex_iii'] = fact(exclusio_justificada='si')
        result = evaluate(data)
        self.assertEqual(result['estat'], 'revision_manual')
        self.assertIn('validacio_exclusio_annex_iii', result['revisio_manual'])

    def test_classificacio_sense_camp_explicito_deixa_revisio_manual(self):
        data = annex_i('I')
        data['revisio_comercial']['entrades']['classificacio_via_reguladora_ia'].pop('classificacio')
        result = evaluate(data)
        self.assertEqual(result['estat'], 'revision_manual')
        self.assertIn('classificacio_via_reguladora_ia', result['revisio_manual'])

    def test_annex_i_requereix_el_camp_d_identitat_vigent(self):
        data = annex_i()
        identity = data['identitat']
        identity['producte_marc_ce'] = identity.pop('annex_i_ai_act')
        result = evaluate(data)
        self.assertEqual(result['estat'], 'revision_manual')
        self.assertIn('classificacio_via_reguladora_ia', result['revisio_manual'])

    def test_consulta_inicial_favorable_genera_orientacio(self):
        result = evaluate(annex_iii('consulta_inicial'))
        self.assertEqual(result['estat'], 'orientacion_favorable')
        self.assertFalse(result['dictamen_emissible'])
        self.assertIn('no és un dictamen CEDIAL', orientation_document(result))

    def test_indeterminacio_preval_sobre_subsanacio(self):
        data = annex_i()
        entries = data['revisio_comercial']['entrades']
        entries['validacio_declaracio_conformitat']['document_correspon_producte'] = 'no'
        entries['validacio_instruccions_us']['document_correspon_producte'] = 'no_es_pot_determinar'
        result = evaluate(data)
        self.assertEqual(result['estat'], 'revision_manual')

    def test_codi_obert_queda_fora_abast(self):
        data = annex_i()
        data['identitat']['tipus_peticio_comercial'] = 'avaluacio_solucio_codi_obert_open_source'
        result = evaluate(data)
        self.assertEqual(result['estat'], 'fuera_de_ambito')

    def test_firma_interna_conserva_empremtes_i_resol_la_nota_temporal(self):
        result = evaluate(annex_iii())
        draft = draft_document(result)
        signed, record = sign_document(
            result,
            draft,
            {
                'nom': 'Persona signant',
                'carrec': 'Responsable CEDIAL',
                'data_firma': '2028-01-10',
                'firma': 'CONFIRMACIO-001',
            },
            {
                'resultat_sha256': hashlib.sha256(b'resultat').hexdigest(),
                'dictamen_esborrany_sha256': hashlib.sha256(draft.encode('utf-8')).hexdigest(),
            },
        )
        self.assertNotIn(SIGNATURE_MARKER, signed)
        self.assertIn('Persona signant', signed)
        self.assertIn('és aplicable des del **2027-12-02**', signed)
        self.assertEqual(record['tipus_firma'], 'confirmacio_interna_no_qualificada')
        self.assertIn('2028-08-02', applicability_note(evaluate(annex_i()), '2028-09-01'))

    def test_comandament_firma_interactiva(self):
        result = evaluate(annex_iii())
        with tempfile.TemporaryDirectory() as temp_dir:
            folder = Path(temp_dir)
            (folder / 'resultat.json').write_text(json.dumps(result, ensure_ascii=False), encoding='utf-8')
            (folder / 'dictamen.md').write_text(draft_document(result), encoding='utf-8')
            process = subprocess.run(
                [sys.executable, '-m', 'motor_cedial', '--signar-m19', str(folder)],
                input='Persona signant\nResponsable CEDIAL\n2028-09-02\nCONFIRMACIO-002\n',
                text=True,
                capture_output=True,
                cwd=Path(__file__).resolve().parents[1],
                check=False,
            )
            self.assertEqual(process.returncode, 0, process.stderr)
            self.assertIn('Nom i cognoms de la persona signant:', process.stdout)
            self.assertIn('Firma M19 registrada:', process.stdout)
            self.assertIn('Persona signant', (folder / 'dictamen-signat.md').read_text(encoding='utf-8'))
            signature = json.loads((folder / 'signatura.json').read_text(encoding='utf-8'))
            self.assertEqual(signature['signant']['firma'], 'CONFIRMACIO-002')
            self.assertEqual(
                signature['dictamen_signat_sha256'],
                hashlib.sha256((folder / 'dictamen-signat.md').read_bytes()).hexdigest(),
            )

    def test_capcalera_absent_es_subsanacio(self):
        data = low_risk()
        data['identitat']['versio'] = ''
        result = evaluate(data)
        self.assertEqual(result['estat'], 'pendiente_subsanacion')
        self.assertIn('capcalera_versio', result['pendents'])

    def test_codi_emdn_demana_descriptor_en_el_mateix_camp(self):
        data = annex_i()
        data['revisio_comercial']['entrades']['informacio_eudamed_producte']['codi_emdn'] = 'V92'
        result = evaluate(data)
        self.assertEqual(result['estat'], 'pendiente_subsanacion')
        self.assertIn('eudamed_codi_emdn_descriptor', result['pendents'])


if __name__ == '__main__':
    unittest.main()
