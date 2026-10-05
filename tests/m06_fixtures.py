"""Synthetic fixtures ONLY. Defaults here must never be used for real submissions."""
from copy import deepcopy
import json
from pathlib import Path
from motor_cedial import m05

ROOT = Path(__file__).resolve().parents[1]
DESIGN = json.loads((ROOT/'disseny/M06-classificacio-mdr-ivdr/casos-validacio.json').read_text())['casos']


def obs(value):
    return {'valor': value, 'estat': 'verificat', 'evidencies': ['E-SINTETICA'],
            'revisor': 'REVISOR FICTICI — prova tècnica', 'data_revisio': '2026-09-17',
            'justificacio': 'Hipòtesi explícita de prova; no és evidència d’un producte real.'}


def refresh(data):
    data['resultat_m05_sha256'] = m05.digest(m05.evaluate(data['entrada_m05']))
    return data


def fixture(case):
    h = case['hipotesis']
    regime = 'IVDR' if case['regim'] == 'IVDR' else 'MDR'
    previous = deepcopy(json.loads((ROOT/'exemples/M05/diagnostic-sintetic.json').read_text()))
    relation = h.get('relacio', 'independent')
    previous['unitat'].update(id=case['id']+'-UNITAT', funcio=case['nom'],
        finalitat='Hipòtesi sintètica '+case['id']+': '+case['nom']+'. Règim de prova '+regime+'; relació '+relation+'.')
    def mf(name, value):
        previous['fets'][name] = obs(value)
    if regime == 'IVDR':
        mf('finalitat_ivd', True)
        mf('finalitat_mdr', False)
        mf('fonts_en_us', 'nomes_ivd')
    if relation in ['nomes_control', 'control_i_finalitat_propia']:
        mf('control_dispositiu', True)
        mf('regim_dispositiu', regime)
        mf('regim_combinacio_clar', True)
        mf('relacio_dispositiu', 'component')
        if relation == 'nomes_control':
            mf('finalitat_medica_propia', False)
            mf('finalitat_mdr', False)
            mf('finalitat_ivd', False)
    if relation == 'accessori':
        mf('finalitat_medica_propia', False)
        mf('finalitat_mdr', False)
        mf('finalitat_ivd', False)
        mf('accessori', True)
        mf('regim_dispositiu', regime)
        mf('relacio_dispositiu', 'accessori')
    if h.get('m05') == 'pendent':
        previous['fets'].pop('finalitat_coherent')
    if h.get('m05') == 'no_producte_sanitari':
        for key in ['finalitat_medica_propia', 'finalitat_mdr', 'finalitat_ivd', 'accio_mes_enlla']:
            mf(key, False)
    data = {'schema_version': 'M06-1.0', 'expedient': case['id']+'-SINTETIC',
            'data_avaluacio': '2026-09-17', 'unitat': deepcopy(previous['unitat']),
            'entrada_m05': previous, 'resultat_m05_sha256': '',
            'evidencies': deepcopy(previous['evidencies']), 'fets': {}, 'cribratge': {regime: {}}}
    f = data['fets']
    fields = ['decisio_diagnostic_terapia', 'impacte_mort_irreversible', 'impacte_greu_cirurgia',
              'monitoratge_fisiologic', 'monitoratge_vital_perill_immediat', 'contracepcio', 'bucle_tancat'] if regime == 'MDR' else [
              'ivd_r1_donacions', 'ivd_r1_propagacio', 'ivd_r1_carrega', 'ivd_r2_compatibilitat', 'ivd_r2_marcador_d'] + [
              'ivd_r3_' + c for c in 'abcdefghijklm'] + ['autodiagnostic', 'prop_pacient']
    for field in fields:
        value = h.get(field, False)
        f[field] = obs(value if isinstance(value, bool) else None)
        if value == 'desconegut':
            f[field] = {'valor': None, 'estat': 'desconegut'}
        elif value == 'declarat':
            f[field] = {'valor': True, 'estat': 'declarat'}
    same = h.get('mateixa_unitat', True)
    f['mateixa_unitat'] = obs(same) if isinstance(same, bool) else {'estat': 'desconegut', 'valor': None}
    f['relacio'] = obs(relation)
    if regime == 'IVDR':
        f['ivd_r5'] = obs(h.get('ivd_r5', 'descartada'))
        f['ivd_controls'] = obs(h.get('ivd_controls', 'descartats'))
        f['excepcio_autodiagnostic'] = obs(h.get('excepcio_autodiagnostic', 'cap'))
    rows = data['cribratge'][regime]
    if regime == 'MDR':
        for name in [str(i) for i in range(1,23) if i != 11] + ['11a','11b','11c']:
            rows[name] = obs('no_aplicable')
        dec = h.get('decisio_diagnostic_terapia', False) is True
        mon = h.get('monitoratge_fisiologic', False) is True
        applicable = {'11a': dec, '11b': mon, '11c': not dec and not mon and relation != 'nomes_control',
                      '15': h.get('contracepcio', False) is True, '22': h.get('bucle_tancat', False) is True}
        applicable['13'] = applicable['11c'] and not applicable['15'] and not applicable['22']
        if 'altra_regla' in h:
            applicable[h['altra_regla']] = True
        for key, value in applicable.items():
            rows[key] = obs('aplicable' if value else 'no_aplicable')
        if h.get('decisio_diagnostic_terapia') in ['desconegut','declarat']:
            for key in ['11a','11c','13']:
                rows[key] = {'valor': None, 'estat': 'desconegut'}
    else:
        mapping = dict(zip(['1.1','1.2','1.3','2','2D'],fields[:5]))
        mapping.update({'3'+c:'ivd_r3_'+c for c in 'abcdefghijklm'})
        mapping.update({'4a':'autodiagnostic','4b':'prop_pacient'})
        for key, field in mapping.items():
            rows[key] = obs('aplicable' if h.get(field, False) is True else 'no_aplicable')
        rows['5'] = obs('aplicable' if h.get('ivd_r5') == 'allegada' else 'no_aplicable')
        rows['7'] = obs('aplicable' if h.get('ivd_controls') == 'allegat' else 'no_aplicable')
        covered = any(rows[key]['valor'] == 'aplicable' for key in mapping if key != '4b') or rows['5']['valor'] == 'aplicable'
        rows['6'] = obs('aplicable' if not covered and relation != 'nomes_control' else 'no_aplicable')
        for i in range(1,11):
            rows['IR1.'+str(i)] = obs('no_aplicable' if i in [5,6] else 'aplicable')
    if h.get('cribratge_complet') is False:
        rows.pop(next(iter(rows)))
    if 'classe_dispositiu' in h:
        device = deepcopy(data['unitat']); device['id'] = 'DISPOSITIU-FICTICI'; device['solucio'] = 'Dispositiu controlat fictici'
        data['dispositiu_controlat'] = {'unitat':device,'regim':regime,'classe':h['classe_dispositiu'],'revisio':obs(True)}
    if 'classe_previa' in h:
        data['classe_previa'] = {'unitat':deepcopy(data['unitat']),'regim':regime,'classe':h['classe_previa'],
                                'revisio':obs(True),'autor':'Autor fictici','data':'2026-09-17','regles':['Annex VIII, hipòtesi de prova']}
    return refresh(data)
