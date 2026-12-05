"""M14: guarded obligation composition; no rules are approved in this prototype."""
import hashlib, json
from pathlib import Path
from .m05 import InputError, PackageError, digest, nonempty, require, valid_date

ROOT=Path(__file__).resolve().parents[1]; VERSION='0.2.0'; DESIGN='disseny/M14-obligacions/'

def load_package(root=ROOT):
    try:
        lock=json.loads((root/'motor_cedial/paquet-m14.lock.json').read_text(encoding='utf-8'))
        require(lock['modul']=='M14' and lock['versio']==VERSION,'Paquet M14 incompatible.')
        required={DESIGN+'formulari.json',DESIGN+'taules-decisio.json','motor_cedial/contracte-m14.md'}
        paths=[x['ruta'] for x in lock['fitxers']]; require(set(paths)==required and len(paths)==len(required),'Inventari M14 incomplet.')
        for item in lock['fitxers']:
            path=(root/item['ruta']).resolve(); require(root.resolve() in path.parents and path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest()==item['sha256'],'Paquet M14 modificat: '+item['ruta'])
        table=json.loads((root/(DESIGN+'taules-decisio.json')).read_text(encoding='utf-8'))
        # Only packages registered in this locked table count as approved; the input cannot self-certify.
        require(isinstance(table['regles'],list) and isinstance(table['paquets_aprovats'],list) and
                all(isinstance(p,dict) and nonempty(p['id']) and nonempty(p['versio']) for p in table['paquets_aprovats']),'Taula M14 invàlida.')
        return lock, table
    except (OSError,KeyError,TypeError,InputError,json.JSONDecodeError) as exc: raise PackageError('No es pot llegir M14: '+str(exc)) from exc

def validate(data):
    required={'schema_version','expedient','data_avaluacio','unitat','resultats_parcials','fase','rols_revisats','paquet_obligacions','dates_rellevants'}
    require(isinstance(data,dict) and set(data)==required,'M14: camps arrel invàlids.'); require(data['schema_version']=='M14-1.0' and nonempty(data['expedient']) and valid_date(data['data_avaluacio']),'M14: capçalera invàlida.')
    keys={'id','solucio','versio','funcio','finalitat','context_us'}; require(isinstance(data['unitat'],dict) and set(data['unitat'])==keys and all(nonempty(v) for v in data['unitat'].values()),'M14: unitat invàlida.')
    require(isinstance(data['resultats_parcials'],dict) and isinstance(data['rols_revisats'],list) and isinstance(data['dates_rellevants'],dict),'M14: antecedents invàlids.')
    require(isinstance(data['fase'],str) and nonempty(data['fase']) and isinstance(data['paquet_obligacions'],dict),'M14: fase o paquet invàlid.')

def evaluate(data):
    lock, table = load_package(); validate(data); package=data['paquet_obligacions']
    registered=any(package.get('id')==row['id'] and package.get('versio')==row['versio'] for row in table['paquets_aprovats'])
    # No executable obligation rules exist in this version, so the matrix is always empty.
    matrix=[]
    if not registered:
        pending=['paquet_obligacions_aprovat','fonts_i_regles_versionades','politica_rols_i_dates']
        if package.get('estat')=='aprovat': pending.append('paquet_declarat_aprovat_no_registrat')
    elif not matrix:
        pending=['regles_obligacions_executables']
    else:
        pending=[]
    # An empty matrix never means "no obligations": M14 only resolves with composed rows.
    status='resolt' if registered and matrix else 'pendent_informacio'
    return {'modul':'M14','versio_motor':VERSION,'mode':'prototip_no_aprovat','habilitat_per_dictamens':False,'expedient':data['expedient'],'data_avaluacio':data['data_avaluacio'],'unitat':data['unitat'],'estat':status,'paquet_registrat':registered,'matriu_obligacions':matrix,'obligacions_pendents_aplicabilitat':sorted(pending),'bloqueig_resolutiu':status!='resolt','reproduccio':{'entrada_sha256':digest(data),'paquet_sha256':digest(lock),'motor_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},'limits':['No hi ha regles normatives aprovades al paquet M14.','Una matriu buida no significa absència d’obligacions.','Un paquet declarat aprovat a l’entrada no compta si no figura al paquet M14 bloquejat.','Prototip no aprovat: no emet dictàmens.']}

def report(result): return '# Composició d’obligacions — M14\n\n**PROTOTIP NO APROVAT.**\n\n- Expedient: '+result['expedient']+'\n- Estat: **'+result['estat']+'**\n- Paquet registrat: **'+('sí' if result['paquet_registrat'] else 'no')+'**\n- Obligacions compostes: **'+str(len(result['matriu_obligacions']))+'**\n'
