// Executa el motor CEDIAL dins d’un intèrpret Pyodide: el mateix codi Python i la mateixa línia d’ordres
// que fora del navegador. Aquest mòdul no sap d’on venen els fitxers ni on es mostra el resultat: el fa
// servir el treballador de la pàgina (treballador.mjs) i el test que compara el resultat amb el de la
// línia d’ordres (tests/test_motor_navegador.py).

export const ARREL = '/cedial';
// M19 escriu un dictamen o una orientació en lloc de l’informe (motor_cedial/__main__.py, `artifact`).
export const SORTIDES = ['entrada.json', 'resultat.json', 'informe.md', 'dictamen.md', 'orientacio.md'];
// La firma interna d’un dictamen M19 (`--signar-m19`) afegeix el dictamen signat i el registre de firma.
export const FIRMA = ['dictamen-signat.md', 'signatura.json'];
// Qui signa: el que la línia d’ordres demana a la consola si no ho rep (motor_cedial/__main__.py, `SIGNER_PROMPTS`).
export const SIGNANT = { nom: '--nom-signant', carrec: '--carrec-signant', data_firma: '--data-firma', firma: '--firma' };
export const MODULS = Array.from({ length: 20 }, (_, n) => 'M' + String(n).padStart(2, '0'));
// Les entrades reals no arriben a 50 kB. El límit evita que un fitxer equivocat ocupi la memòria del navegador.
export const MIDA_MAXIMA = 5 * 1024 * 1024;

// Tot el Python propi del navegador: muntar, verificar i cridar `main`, la funció de la línia d’ordres.
const PYTHON = `
import contextlib, hashlib, io, json, pathlib, shutil, sys, traceback

if '${ARREL}' not in sys.path:
    sys.path.insert(0, '${ARREL}')

def cedial_verifica(manifest):
    """Rutes del manifest que no són al disc virtual amb l’empremta declarada."""
    dolents = []
    for item in json.loads(manifest):
        path = pathlib.Path('${ARREL}', item['ruta'])
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != item['sha256']:
            dolents.append(item['ruta'])
    return json.dumps(dolents)

def cedial_avalua(modul, entrada, sortida, depura):
    """Crida la línia d’ordres del motor i en recull el codi de sortida i el que escriu."""
    from motor_cedial.__main__ import main
    argv = [entrada, '--modul', modul, '--sortida', sortida] + (['--depura'] if depura else [])
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            codi = main(argv)
        except SystemExit as exc:
            codi = exc.code if isinstance(exc.code, int) else 2
        except BaseException:
            traceback.print_exc()
            codi = 1
    return json.dumps({'codi': codi, 'stdout': out.getvalue(), 'stderr': err.getvalue()})

def cedial_signa(argv):
    """Crida la línia d’ordres amb --signar-m19: la mateixa funció i els mateixos fitxers que fora del navegador."""
    from motor_cedial.__main__ import main
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            codi = main(json.loads(argv))
        except SystemExit as exc:
            codi = exc.code if isinstance(exc.code, int) else 2
        except BaseException:
            traceback.print_exc()
            codi = 1
    return json.dumps({'codi': codi, 'stdout': out.getvalue(), 'stderr': err.getvalue()})

def cedial_neteja(carpeta):
    shutil.rmtree(carpeta, ignore_errors=True)

def cedial_versio():
    return sys.version.split()[0]
`;

const funcions = new WeakMap();
let feines = 0;

function python(pyodide, nom) {
  if (!funcions.has(pyodide)) {
    pyodide.runPython(PYTHON);
    funcions.set(pyodide, {});
  }
  const cau = funcions.get(pyodide);
  if (!cau[nom]) cau[nom] = pyodide.globals.get(nom);
  return cau[nom];
}

// Una ruta del manifest s’escriu sota ARREL i enlloc més.
export function rutaSegura(ruta) {
  return typeof ruta === 'string' && ruta !== '' && !ruta.startsWith('/') && !ruta.includes('\\')
    && ruta.split('/').every(part => part !== '' && part !== '.' && part !== '..');
}

async function enParallel(elements, simultanis, tasca) {
  let seguent = 0;
  const fil = async () => {
    while (seguent < elements.length) await tasca(elements[seguent++]);
  };
  await Promise.all(Array.from({ length: Math.min(simultanis, elements.length) }, fil));
}

// Copia al disc virtual de l’intèrpret els fitxers que el motor llegeix i en comprova l’empremta amb el manifest.
// `llegeix(ruta)` retorna el contingut de cada fitxer (Uint8Array); `progres` rep {fets, total, bytes}.
export async function munta(pyodide, manifest, llegeix, progres = () => {}) {
  const fitxers = manifest.fitxers;
  const dolenta = fitxers.find(item => !rutaSegura(item.ruta));
  if (dolenta) throw new Error('El manifest del motor conté una ruta no admesa: ' + String(dolenta.ruta).slice(0, 80));
  let fets = 0, bytes = 0;
  await enParallel(fitxers, 6, async item => {
    const dades = await llegeix(item.ruta);
    const tall = item.ruta.lastIndexOf('/');
    if (tall > 0) pyodide.FS.mkdirTree(ARREL + '/' + item.ruta.slice(0, tall));
    pyodide.FS.writeFile(ARREL + '/' + item.ruta, dades);
    fets += 1;
    bytes += dades.length;
    progres({ fets, total: fitxers.length, bytes });
  });
  const dolents = JSON.parse(python(pyodide, 'cedial_verifica')(JSON.stringify(fitxers)));
  if (dolents.length) {
    const quants = dolents.length === 1 ? 'Un fitxer del motor no coincideix' : dolents.length + ' fitxers del motor no coincideixen';
    throw new Error(`${quants} amb l’empremta publicada (${dolents.slice(0, 3).join(', ')}).`);
  }
  return { fitxers: fitxers.length, bytes, python: python(pyodide, 'cedial_versio')() };
}

// Avalua una entrada amb la línia d’ordres del motor. `entrada` són els bytes del fitxer, tal com són.
// Retorna {codi, stdout, stderr, fitxers}: codi 0 i els tres fitxers escrits, o codi 2 i el motiu a stderr.
export function avalua(pyodide, modul, entrada, { depura = false } = {}) {
  if (!MODULS.includes(modul)) throw new Error('Mòdul desconegut: ' + String(modul).slice(0, 40));
  if (!(entrada instanceof Uint8Array)) throw new Error('L’entrada ha de ser el contingut del fitxer, en bytes.');
  if (entrada.length > MIDA_MAXIMA) {
    return { codi: 2, stdout: '', stderr: `No s’ha completat l’avaluació: l’entrada fa més de ${MIDA_MAXIMA / 1024 / 1024} MB.\n`, fitxers: {} };
  }
  const feina = '/feina/' + (++feines);
  pyodide.FS.mkdirTree(feina);
  try {
    pyodide.FS.writeFile(feina + '/entrada.json', entrada);
    const resposta = JSON.parse(python(pyodide, 'cedial_avalua')(modul, feina + '/entrada.json', feina + '/sortida', Boolean(depura)));
    const fitxers = {};
    for (const nom of SORTIDES) {
      try {
        fitxers[nom] = pyodide.FS.readFile(feina + '/sortida/' + nom);
      } catch (error) {
        // El motor no ha escrit res: l’entrada s’ha rebutjat.
      }
    }
    return { ...resposta, fitxers };
  } finally {
    try {
      python(pyodide, 'cedial_neteja')(feina);
    } catch (error) {
      // L’intèrpret ja no respon: l’error original és el que compta.
    }
  }
}

// Signa un dictamen M19 amb la línia d’ordres (`--signar-m19`). `resultat` i `dictamen` són els bytes del
// resultat.json i el dictamen.md que ha escrit el motor; `signant`, {nom, carrec, data_firma, firma}. Retorna
// {codi, stdout, stderr, fitxers}: codi 0 i el dictamen signat i el registre, o codi 2 i el motiu a stderr.
// Al navegador no hi ha consola on la línia d’ordres pugui demanar el que falti: sense totes les dades no se signa.
export function signa(pyodide, resultat, dictamen, signant) {
  if (!(resultat instanceof Uint8Array) || !(dictamen instanceof Uint8Array)) throw new Error('El resultat i el dictamen han de ser el contingut dels fitxers, en bytes.');
  const dades = signant && typeof signant === 'object' ? signant : {};
  if (Object.keys(SIGNANT).some(clau => typeof dades[clau] !== 'string' || !dades[clau].trim())) {
    return { codi: 2, stdout: '', stderr: 'No s’ha completat l’avaluació: M19: cal informar nom, càrrec, data de firma i confirmació interna.\n', fitxers: {} };
  }
  if (resultat.length > MIDA_MAXIMA || dictamen.length > MIDA_MAXIMA) {
    return { codi: 2, stdout: '', stderr: `No s’ha completat l’avaluació: el resultat o el dictamen fan més de ${MIDA_MAXIMA / 1024 / 1024} MB.\n`, fitxers: {} };
  }
  const feina = '/feina/' + (++feines);
  pyodide.FS.mkdirTree(feina + '/M19');
  try {
    pyodide.FS.writeFile(feina + '/M19/resultat.json', resultat);
    pyodide.FS.writeFile(feina + '/M19/dictamen.md', dictamen);
    // «--opcio=valor»: un valor que comença amb «-» no es llegeix com una altra opció.
    const argv = ['--signar-m19', feina + '/M19', ...Object.entries(SIGNANT).map(([clau, opcio]) => opcio + '=' + dades[clau])];
    const resposta = JSON.parse(python(pyodide, 'cedial_signa')(JSON.stringify(argv)));
    const fitxers = {};
    for (const nom of FIRMA) {
      try {
        fitxers[nom] = pyodide.FS.readFile(feina + '/M19/' + nom);
      } catch (error) {
        // No s’ha signat: el motiu és a stderr.
      }
    }
    return { ...resposta, fitxers };
  } finally {
    try {
      python(pyodide, 'cedial_neteja')(feina);
    } catch (error) {
      // L’intèrpret ja no respon: l’error original és el que compta.
    }
  }
}
