from copy import deepcopy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from motor_cedial import m05, m06, m07
from m06_fixtures import fixture, obs

ROOT = Path(__file__).resolve().parents[1]


def entry(regime='MDR', hypotheses=None, via='ordinaria'):
    upstream = fixture({'id':'M07-SINTETIC', 'nom':'Producte fictici M07',
                        'regim':regime, 'hipotesis':hypotheses or {}})
    data = {'schema_version':'M07-1.0', 'expedient':upstream['expedient'],
        'data_avaluacio':upstream['data_avaluacio'], 'unitat':deepcopy(upstream['unitat']),
        'entrada_m06':upstream, 'resultat_m06_sha256':m05.digest(m06.evaluate(upstream)),
        'evidencies':deepcopy(upstream['evidencies']), 'fets':{}}
    for field, value in [('mateixa_unitat',True),('rol_revisat',True),('via_solicitada',via),
                         ('via_especial',False),('esteril',False),('funcio_mesura',False),
                         ('quirurgic_reutilitzable',False),('extensio_documentacio_nacional',False)]:
        data['fets'][field]=obs(value)
    if via == 'in_house':
        for row in json.loads((ROOT/(m07.DESIGN+'taules-decisio.json')).read_text())['condicions_in_house']:
            data['fets'][row['camp']]=obs(True)
    return data


class M07Tests(unittest.TestCase):
    def test_real_chain_ordinary_classes(self):
        cases=[('MDR',{},'I',False),('MDR',{'decisio_diagnostic_terapia':True},'IIa',True),
            ('MDR',{'decisio_diagnostic_terapia':True,'impacte_greu_cirurgia':True},'IIb',True),
            ('MDR',{'decisio_diagnostic_terapia':True,'impacte_mort_irreversible':True},'III',True),
            ('IVDR',{},'B',True),('IVDR',{'ivd_r3_i':True},'C',True),
            ('IVDR',{'ivd_r1_donacions':True},'D',True),
            ('IVDR',{'relacio':'nomes_control','classe_dispositiu':'A'},'A',False)]
        for regime,h,cl,third in cases:
            with self.subTest(regime=regime,cl=cl):
                r=m07.evaluate(entry(regime,h))
                self.assertEqual((r['estat'],r['classe_proposada'],r['avaluacio_tercers_requerida']),('resolt',cl,third))

    def test_special_low_class_features(self):
        for regime,h,fields in [('MDR',{},['esteril','funcio_mesura','quirurgic_reutilitzable']),
                ('IVDR',{'relacio':'nomes_control','classe_dispositiu':'A'},['esteril'])]:
            for field in fields:
                with self.subTest(regime=regime,field=field):
                    data=entry(regime,h); data['fets'][field]=obs(True)
                    self.assertTrue(m07.evaluate(data)['avaluacio_tercers_requerida'])
                    del data['fets'][field]
                    self.assertIsNone(m07.evaluate(data)['avaluacio_tercers_requerida'])

    def test_inhouse_fully_reviewed_both_regimes(self):
        for regime in ['MDR','IVDR']:
            r=m07.evaluate(entry(regime,via='in_house'))
            self.assertEqual(r['estat'],'resolt')
            self.assertEqual(r['via_producte'],'in_house_art_5_5')
            self.assertIs(r['avaluacio_tercers_requerida'],False)

    def test_each_required_inhouse_fact_missing_declared_false_conflicting(self):
        base=entry(via='in_house')
        fields=[r['fet'] for r in m07.evaluate(base)['condicions_via'] if r['estat']=='verificada']
        for field in fields:
            for mode,expected in [('missing','pendent_informacio'),('declarat','pendent_informacio'),('false','revisio_experta'),('contradictori','revisio_experta')]:
                with self.subTest(field=field,mode=mode):
                    data=deepcopy(base)
                    if mode=='missing': del data['fets'][field]
                    elif mode=='false': data['fets'][field]=obs(False)
                    else: data['fets'][field]['estat']=mode
                    r=m07.evaluate(data)
                    self.assertEqual(r['estat'],expected)
                    self.assertIsNone(r['via_producte'])
                    self.assertIsNone(r['avaluacio_tercers_requerida'])

    def test_ivdr_equivalence_date_boundary(self):
        data=entry('IVDR',via='in_house'); del data['fets']['equivalent']
        data['data_avaluacio']='2030-12-30'
        r=m07.evaluate(data)
        self.assertEqual(r['estat'],'resolt')
        self.assertEqual(next(c for c in r['condicions_via'] if c['fet']=='equivalent')['estat'],'futura')
        data['data_avaluacio']='2030-12-31'
        self.assertEqual(m07.evaluate(data)['estat'],'pendent_informacio')
        data['fets']['equivalent']=obs(True)
        self.assertEqual(m07.evaluate(data)['estat'],'resolt')

    def test_ivdr_national_documentation_and_class_d(self):
        data=entry('IVDR',via='in_house'); del data['fets']['documentacio']
        self.assertEqual(m07.evaluate(data)['estat'],'resolt')
        data['fets']['extensio_documentacio_nacional']=obs(True)
        self.assertEqual(m07.evaluate(data)['estat'],'pendent_informacio')
        del data['fets']['extensio_documentacio_nacional']
        self.assertEqual(m07.evaluate(data)['estat'],'pendent_informacio')
        data=entry('IVDR',{'ivd_r1_donacions':True},via='in_house'); del data['fets']['documentacio']
        self.assertEqual(m07.evaluate(data)['estat'],'pendent_informacio')
        data=entry('IVDR',via='in_house'); del data['fets']['laboratori']
        self.assertEqual(m07.evaluate(data)['estat'],'pendent_informacio')

    def test_special_routes_never_imply_exemption(self):
        for via in ['recerca','altra','ordinaria','in_house']:
            data=entry(via=via)
            if via in ['ordinaria','in_house']: data['fets']['via_especial']=obs(True)
            r=m07.evaluate(data)
            self.assertEqual(r['estat'],'revisio_experta')
            self.assertIsNone(r['avaluacio_tercers_requerida'])

    def test_upstream_pending_conflict_noapp(self):
        for h,expected in [({'m05':'pendent'},'pendent_informacio'),
                ({'bucle_tancat':True},'revisio_experta'),
                ({'m05':'no_producte_sanitari'},'no_aplicable')]:
            r=m07.evaluate(entry(hypotheses=h))
            self.assertEqual(r['estat'],expected)
            self.assertIsNone(r['avaluacio_tercers_requerida'])

    def test_identity_roles_and_gates(self):
        for field in ['mateixa_unitat','rol_revisat','via_solicitada','via_especial']:
            data=entry(); del data['fets'][field]
            self.assertEqual(m07.evaluate(data)['estat'],'pendent_informacio')
        for field in ['mateixa_unitat','rol_revisat']:
            data=entry(); data['fets'][field]=obs(False)
            self.assertEqual(m07.evaluate(data)['estat'],'revisio_experta')
        data=entry(); data['unitat']['versio']='changed'
        self.assertEqual(m07.evaluate(data)['estat'],'revisio_experta')
        data=entry(); data['expedient']='another'
        self.assertEqual(m07.evaluate(data)['estat'],'revisio_experta')

    def test_forged_and_stale_upstream(self):
        data=entry(); data['resultat_m06_sha256']='0'*64
        with self.assertRaises(m07.InputError): m07.evaluate(data)
        data=entry(); data['entrada_m06']['fets']['bucle_tancat']=obs(True)
        with self.assertRaises(m07.InputError): m07.evaluate(data)

    def test_historical_date_outside_coverage(self):
        data=entry()
        def historical(obj):
            if isinstance(obj,dict):
                for key,value in obj.items():
                    if key in ['data_avaluacio','data_revisio']: obj[key]='2024-05-25'
                    else: historical(value)
            elif isinstance(obj,list):
                for item in obj: historical(item)
        historical(data)
        upstream=data['entrada_m06']
        upstream['resultat_m05_sha256']=m05.digest(m05.evaluate(upstream['entrada_m05']))
        data['resultat_m06_sha256']=m05.digest(m06.evaluate(upstream))
        r=m07.evaluate(data)
        self.assertEqual(r['estat'],'revisio_experta')
        self.assertIn('M07-G04',[t['regla'] for t in r['traca']])

    def test_invalid_input_rejected(self):
        for change in [lambda d:d.update(extra=True),lambda d:d['fets'].update(unknown=obs(True)),
                lambda d:d['fets']['rol_revisat'].update(valor=1),
                lambda d:d['fets']['rol_revisat'].update(evidencies=['missing']),
                lambda d:d['fets']['rol_revisat'].update(data_revisio='2099-01-01'),
                lambda d:d['fets']['rol_revisat'].pop('revisor'),
                lambda d:d['evidencies'].append(deepcopy(d['evidencies'][0])),
                lambda d:d.update(data_avaluacio='2026-09-16')]:
            data=entry(); change(data)
            with self.assertRaises(m07.InputError): m07.evaluate(data)

    def test_deterministic_no_network_no_mutation(self):
        data=entry(via='in_house'); original=deepcopy(data)
        with patch('socket.socket',side_effect=AssertionError('network')):
            a=m07.evaluate(data); b=m07.evaluate(data)
        self.assertEqual(a,b); self.assertEqual(data,original)
        self.assertFalse(a['habilitat_per_dictamens'])

    def test_tampering_does_not_repair_lock(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            lock=json.loads((ROOT/'motor_cedial/paquet-m07.lock.json').read_text())
            paths=[e['ruta'] for e in lock['fitxers']]+['motor_cedial/paquet-m07.lock.json']
            for path in paths:
                dest=root/path; dest.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(ROOT/path,dest)
            before=(root/'motor_cedial/paquet-m07.lock.json').read_bytes()
            with (root/(m07.DESIGN+'taules-decisio.json')).open('a') as f: f.write(' ')
            with self.assertRaises(m07.PackageError): m07.load_package(root)
            self.assertEqual((root/'motor_cedial/paquet-m07.lock.json').read_bytes(),before)

    def test_cli_creates_report_and_preserves_existing_output(self):
        with tempfile.TemporaryDirectory() as directory:
            folder=Path(directory); source=folder/'input.json'; out=folder/'out'
            source.write_text(json.dumps(entry()))
            cmd=[sys.executable,'-m','motor_cedial',str(source),'--modul','M07','--sortida',str(out)]
            result=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn('Organisme notificat',(out/'informe.md').read_text())
            self.assertEqual(subprocess.run(cmd,cwd=ROOT,capture_output=True).returncode,2)


if __name__=='__main__': unittest.main()
