"""M10: deterministic screening of Article 5 indicators, never a finding of infringement."""
from copy import deepcopy
import hashlib, json
from pathlib import Path
from . import m09
from .m05 import InputError, PackageError, require, nonempty, valid_date, digest

ROOT=Path(__file__).resolve().parents[1]; VERSION='0.1.0'; DESIGN='disseny/M10-prohibicions-ai-act/'; SOURCES='referencies/04_notes/verificacio-m09-2026-09-19/fonts-verificades.json'
FACTS={'mateixa_unitat','manipulacio_o_engany_danyificatiu','explotacio_vulnerabilitats_danyificativa','puntuacio_social_perjudicial','prediccio_delicte_només_perfilat','raspallat_facial_no_dirigit','inferència_emocio_feina_educacio','emocio_finalitat_medica_o_seguretat','categoritzacio_biometrica_atributs_sensibles','biometria_etiquetatge_filtratge_licit','rbi_temps_real_espai_public_aplicacio_llei','rbi_excepcio_i_autoritzacio_revisades'}

def load_package(root=ROOT):
 try:
  lock=json.loads((root/'motor_cedial/paquet-m10.lock.json').read_text(encoding='utf-8')); require(lock['modul']=='M10' and lock['versio']==VERSION,'Paquet M10 incompatible.')
  src=json.loads((root/SOURCES).read_text(encoding='utf-8')); required={DESIGN+'taules-decisio.json',DESIGN+'formulari.json',SOURCES,'motor_cedial/contracte-m10.md','motor_cedial/paquet-m09.lock.json'}|{'referencies/'+v['fitxer'] for v in src.values() if 'fitxer' in v}
  paths=[x['ruta'] for x in lock['fitxers']]; require(set(paths)==required and len(paths)==len(required),'Inventari M10 incomplet.')
  for x in lock['fitxers']:
   p=(root/x['ruta']).resolve(); require(root.resolve() in p.parents and p.is_file(),'Fitxer M10 absent.'); require(hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256'],'Paquet M10 modificat: '+x['ruta'])
  table=json.loads((root/(DESIGN+'taules-decisio.json')).read_text(encoding='utf-8')); return lock,{x['id']:x for x in table['regles']},src
 except (OSError,KeyError,TypeError,InputError,json.JSONDecodeError) as e: raise PackageError('No es pot llegir M10: '+str(e)) from e

def validate(data):
 keys={'schema_version','expedient','data_avaluacio','unitat','entrada_m09','resultat_m09_sha256','evidencies','fets'}; require(isinstance(data,dict) and set(data)==keys,'M10: camps arrel invàlids.'); require(data['schema_version']=='M10-1.0' and nonempty(data['expedient']) and valid_date(data['data_avaluacio']),'M10: capçalera invàlida.')
 m09.validate(data['entrada_m09']); require(data['data_avaluacio']>=data['entrada_m09']['data_avaluacio'],'M10 no pot precedir M09.'); require(data['unitat']==data['entrada_m09']['unitat'],'M10: unitat diferent de M09.')
 require(isinstance(data['resultat_m09_sha256'],str) and len(data['resultat_m09_sha256'])==64,'M10: empremta M09 invàlida.'); require(isinstance(data['evidencies'],list),'M10: evidències invàlides.'); ids=set()
 for e in data['evidencies']: require(isinstance(e,dict) and set(e)=={'id','referencia','localitzador'} and all(nonempty(v) for v in e.values()) and e['id'] not in ids,'M10: evidència invàlida o duplicada.'); ids.add(e['id'])
 require(isinstance(data['fets'],dict) and set(data['fets'])<=FACTS,'M10: fet desconegut.')
 for n,o in data['fets'].items():
  require(isinstance(o,dict) and set(o)<=m09.m08.OBS_KEYS and o.get('estat') in ['verificat','declarat','desconegut','contradictori'],'M10: observació invàlida.'); v=o.get('valor'); require(v is None or type(v) is bool,'M10: valor invàlid.'); require(o['estat']!='desconegut' or v is None,'M10: desconegut requereix null.'); links=o.get('evidencies',[]); require(isinstance(links,list) and all(isinstance(x,str) and x in ids for x in links),'M10: evidència inexistent.')
  # El mateix contracte d’observació que M09: en qualsevol estat, revisor i justificació no poden ser buits ni la data invàlida.
  for k in ['revisor','justificacio']:
   if k in o: require(nonempty(o[k]),'M10: '+n+': metadada invàlida.')
  if 'data_revisio' in o: require(valid_date(o['data_revisio']) and o['data_revisio']<=data['data_avaluacio'],'M10: '+n+': data de revisió invàlida.')
  if o['estat']=='verificat': require(v is not None and bool(links) and all(k in o for k in ['revisor','data_revisio','justificacio']),'M10: verificació incompleta.')

def evaluate(data):
 lock,rules,src=load_package(); validate(data); up=m09.evaluate(data['entrada_m09']); require(digest(up)==data['resultat_m09_sha256'],'M10: empremta M09 diferent.'); data=deepcopy(data); missing=set(); conflicts=set(); used={}; trace=[]; indicators=[]
 def fire(i,m): r=rules['M10-'+i]; trace.append({'regla':r['id'],'motiu':m,'font':r['font'],'localitzador':r['localitzador'],'naturalesa':r['naturalesa']})
 def read(n,material=True):
  o=data['fets'].get(n,{'estat':'desconegut','valor':None}); used[n]=o
  if o['estat']=='contradictori': conflicts.add(n)
  elif o['estat']!='verificat' and material: missing.add(n)
  return o['valor'] if o['estat']=='verificat' else None
 if up['estat']=='revisio_experta': conflicts.add('M09')
 elif up['estat']=='pendent_informacio': missing.add('M09')
 elif up['ambit_ia']!='dins_ambit': fire('G01','M09 no ha resolt la unitat dins l’àmbit de l’AI Act.'); return result(data,up,'no_aplicable',None,False,[],trace,used,missing,conflicts,src,lock)
 if data['expedient']!=up['expedient'] or read('mateixa_unitat') is not True: conflicts.add('mateixa_unitat')
 direct=['manipulacio_o_engany_danyificatiu','explotacio_vulnerabilitats_danyificativa','puntuacio_social_perjudicial','prediccio_delicte_només_perfilat','raspallat_facial_no_dirigit']
 vals={n:read(n) for n in direct}; emo=read('inferència_emocio_feina_educacio'); emoexc=read('emocio_finalitat_medica_o_seguretat',emo is True); bio=read('categoritzacio_biometrica_atributs_sensibles'); bioexc=read('biometria_etiquetatge_filtratge_licit',bio is True); rbi=read('rbi_temps_real_espai_public_aplicacio_llei'); rbirev=read('rbi_excepcio_i_autoritzacio_revisades',rbi is True)
 for n,v in vals.items():
  if v: indicators.append(n)
 if emo and emoexc is not True: indicators.append('inferència_emocio_feina_educacio')
 if bio and bioexc is not True: indicators.append('categoritzacio_biometrica_atributs_sensibles')
 if rbi: indicators.append('rbi_temps_real_espai_public_aplicacio_llei')
 if conflicts: state='revisio_experta'; status='indici_prohibicio' if indicators else None; block=True; fire('I04','Contradicció o identitat no resolta; cal revisió experta.')
 elif missing: state='pendent_informacio'; status=None; block=True; fire('G02','Falta informació revisada; no es pot descartar un indici.')
 elif indicators: state='revisio_experta'; status='indici_prohibicio'; block=True; fire('I01','Indicadors identificats: '+', '.join(indicators)+'.')
 else: state='resolt'; status='sense_indici_identificat'; block=False; fire('R01','Tots els indicadors dins la cobertura han estat descartats o delimitats.')
 return result(data,up,state,status,block,indicators,trace,used,missing,conflicts,src,lock)

def result(data,up,state,status,block,indicators,trace,used,missing,conflicts,src,lock):
 return {'modul':'M10','versio_motor':VERSION,'mode':'prototip_no_aprovat','habilitat_per_dictamens':False,'expedient':data['expedient'],'data_avaluacio':data['data_avaluacio'],'unitat':data['unitat'],'estat':state,'estat_cribratge':status,'bloqueig_resolutiu':block,'indicis':indicators,'traca':trace,'fets_utilitzats':used,'preguntes_pendents':sorted(missing|conflicts),'resultat_m09':up,'resultat_m09_sha256':digest(up),'fonts':src,'reproduccio':{'entrada_sha256':digest(data),'paquet_sha256':digest(lock),'motor_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'politica':'P-M10-001'},'limits':['Un indici no és una infracció confirmada ni un dictamen CEDIAL.','No resol les excepcions RBI, prohibicions, risc, rols ni obligacions fora de la cobertura.']}

def report(r): return '# Resultat de prova — M10\n\n**PROTOTIP NO APROVAT.**\n\n- Estat: **'+r['estat']+'**\n- Cribratge: **'+str(r['estat_cribratge'] or 'pendent')+'**\n- Bloqueig: **'+('sí' if r['bloqueig_resolutiu'] else 'no')+'**\n'
