/* Expedient de la sessió i client del motor. Només dades: no dibuixa res.

   El comparteixen la pàgina de l’expedient (motor/index.html) i el pont que el lloc construït amb el motor
   afegeix al formulari i al revisor (motor/pont.js).

   La sessió és l’expedient en curs: el formulari enviat al revisor, la revisió en curs i, de cada mòdul, l’entrada
   que s’hi ha desat i, si ja s’ha avaluat, el que el motor n’ha escrit. Es desa en un de dos llocs:

   - A les carpetes de l’expedient del servidor, quan el lloc el serveix portal/serveix.py. Cada part del
     circuit hi té la seva (formulari/, revisio/, M00/ … M18/). La pàgina les rep en carregar-se
     (window.CEDIAL_DADES, que escriu ../dades/expedient.js) i hi desa cada canvi, fitxer a fitxer. Les comparteix
     tothom qui obre l’aplicació.
   - A sessionStorage, si el lloc el serveix un altre servidor: no surt del navegador, no es comparteix amb
     altres pestanyes i dura mentre la pestanya és oberta.

   Cap resultat no s’accepta sense el motor: l’únic que escriu resultats a la sessió és una avaluació feta aquí,
   i el que hi ha a les carpetes només es dona per avaluat si el resultat correspon a l’entrada.
   Les empremtes i la correspondència entre entrada i resultat es calculen amb revisor/antecedents.js. */
(() => {
  const MODULS = ['M00', 'M01', 'M02', 'M03', 'M04', 'M05', 'M06', 'M07', 'M08', 'M09', 'M10', 'M11', 'M12', 'M13',
    'M14', 'M15', 'M16', 'M17', 'M18'];
  const FORMAT = 'cedial-expedient-sessio-1.0';
  const DESAT = 'cedial-expedient-desat-1.0';
  const CLAU = 'cedial-expedient-sessio';
  const ESPERA_MAXIMA = 120000;
  const MIDA_DESAT = 20 * 1024 * 1024;
  const CAMPS = ['entrada', 'resultat', 'informe', 'resum'];
  // Les carpetes de l’expedient al servidor (portal/serveix.py): fitxer de cada camp d’un mòdul i dels altres.
  const CARPETES = 'cedial-carpetes-1.0';
  const DADES = '../dades/';
  const FITXERS = { entrada: 'entrada.json', resultat: 'resultat.json', informe: 'informe.md', resum: 'resum.txt' };
  const FORMULARI = 'formulari/formulari.json', REVISIO = 'revisio/revisio.json', NOU = 'formulari/pendent-de-revisio.txt';
  const AVIS_NOU = 'El formulari s’ha enviat i la revisió encara no n’ha incorporat les respostes.\n';
  // Una petició que ha de sortir encara que es tanqui la pàgina (keepalive) no pot passar de 64 kB, comptant
  // totes les que hi hagi en curs: només es demana en sortir de la pàgina, i per a fitxers petits.
  const MIDA_COMIAT = 20000;

  const plain = x => Boolean(x) && typeof x === 'object' && !Array.isArray(x);
  const own = (object, key) => Object.prototype.hasOwnProperty.call(object, key) ? object[key] : undefined;
  const llista = noms => noms.length < 2 ? noms.join('') : noms.slice(0, -1).join(', ') + ' i ' + noms[noms.length - 1];
  function eina() {
    if (!window.CEDIAL_ANTECEDENTS) throw Error('Falta revisor/antecedents.js: sense ell no es poden calcular les empremtes.');
    return window.CEDIAL_ANTECEDENTS;
  }
  // Mòduls dels quals l’entrada de «modul» incorpora l’entrada executada i l’empremta del resultat.
  const necessita = modul => Object.keys(own(eina().table, modul) || {});

  // --- Sessió -------------------------------------------------------------------------------------------------
  // «moduls»: els avaluats, amb l’entrada que ha rebut el motor i el que n’ha escrit. «pendents»: l’entrada
  // desada dels que encara no s’han avaluat amb aquesta entrada. Un mòdul és en un dels dos, o en cap.
  const buit = () => ({ format: FORMAT, formulari: null, formulari_nou: false, revisio: null, moduls: {}, pendents: {} });
  // Del que hi ha desat només se’n conserva el que té la forma esperada: ho pot haver escrit una altra versió.
  function neteja(valor) {
    const estat = buit();
    if (!plain(valor) || valor.format !== FORMAT) return estat;
    if (typeof valor.formulari === 'string') estat.formulari = valor.formulari;
    estat.formulari_nou = valor.formulari_nou === true && estat.formulari !== null;
    if (typeof valor.revisio === 'string') estat.revisio = valor.revisio;
    for (const modul of MODULS) {
      const pas = plain(valor.moduls) ? own(valor.moduls, modul) : undefined;
      if (plain(pas) && CAMPS.every(camp => typeof pas[camp] === 'string')) {
        estat.moduls[modul] = Object.fromEntries(CAMPS.map(camp => [camp, pas[camp]]));
        continue;
      }
      const pendent = plain(valor.pendents) ? own(valor.pendents, modul) : undefined;
      if (typeof pendent === 'string') estat.pendents[modul] = pendent;
    }
    return estat;
  }
  // El resultat ha de ser el que el motor ha escrit per a aquesta entrada i aquest mòdul.
  function comprova(modul, pas) {
    if (!MODULS.includes(modul)) throw Error('Mòdul desconegut: ' + modul + '.');
    if (!plain(pas) || !CAMPS.every(camp => typeof pas[camp] === 'string')) throw Error('Falten l’entrada, el resultat o l’informe de ' + modul + '.');
    let resultat, empremta;
    try {
      resultat = JSON.parse(pas.resultat);
      empremta = eina().digest(pas.entrada);
    } catch (error) {
      throw Error('L’entrada o el resultat de ' + modul + ' no es poden llegir: ' + error.message);
    }
    if (!plain(resultat) || resultat.modul !== modul || !plain(resultat.reproduccio) || resultat.reproduccio.entrada_sha256 !== empremta) {
      throw Error('El resultat no correspon a l’entrada de ' + modul + ' que s’ha avaluat.');
    }
  }
  function obre(magatzem) {
    const llegeix = () => {
      try {
        return neteja(JSON.parse(magatzem.getItem(CLAU)));
      } catch (error) {
        return buit();
      }
    };
    const desa = estat => {
      try {
        magatzem.setItem(CLAU, JSON.stringify(estat));
      } catch (error) {
        throw Error('El navegador no ha pogut desar la sessió: pot ser que no hi quedi espai o que tingui l’emmagatzematge desactivat.');
      }
      return estat;
    };
    const canvia = canvi => {
      const estat = llegeix();
      canvi(estat);
      return desa(estat);
    };
    return {
      estat: llegeix,
      // El formulari que la persona sol·licitant envia al revisor, tal com el descarregaria.
      posaFormulari: text => canvia(estat => { estat.formulari = String(text); estat.formulari_nou = true; }),
      formulariCarregat: () => canvia(estat => { estat.formulari_nou = false; }),
      // La revisió en curs, tal com la desa «Desa supervisió». «null» la treu.
      posaRevisio: text => canvia(estat => { estat.revisio = text === null ? null : String(text); }),
      // L’entrada d’un mòdul, desada per avaluar-la. Substitueix el que el mòdul tingués: el resultat que hi
      // hagués era d’una altra entrada.
      posaEntrada(modul, text) {
        if (!MODULS.includes(modul)) throw Error('Mòdul desconegut: ' + modul + '.');
        return canvia(estat => { delete estat.moduls[modul]; estat.pendents[modul] = String(text); });
      },
      anota(modul, pas) {
        comprova(modul, pas);
        return canvia(estat => {
          delete estat.pendents[modul];
          estat.moduls[modul] = Object.fromEntries(CAMPS.map(camp => [camp, pas[camp]]));
        });
      },
      treu: modul => canvia(estat => { delete estat.moduls[modul]; delete estat.pendents[modul]; }),
      buida: () => desa(buit()),
    };
  }

  // --- Carpetes de l’expedient al servidor -------------------------------------------------------------------------
  // Fitxers que corresponen a un estat: ruta dins de les carpetes → text.
  function aCarpetes(estat) {
    const fitxers = {};
    if (estat.formulari !== null) fitxers[FORMULARI] = estat.formulari;
    if (estat.formulari_nou) fitxers[NOU] = AVIS_NOU;
    if (estat.revisio !== null) fitxers[REVISIO] = estat.revisio;
    for (const modul of MODULS) {
      const pas = own(estat.moduls, modul), pendent = own(estat.pendents, modul);
      if (pas) for (const camp of CAMPS) fitxers[modul + '/' + FITXERS[camp]] = pas[camp];
      else if (pendent !== undefined) fitxers[modul + '/' + FITXERS.entrada] = pendent;
    }
    return fitxers;
  }
  // L’estat que corresponen a unes carpetes. Un mòdul hi és avaluat si té tots els fitxers i el resultat és el
  // de la seva entrada; si no, la carpeta només hi aporta l’entrada, per avaluar. La pàgina del formulari no
  // carrega les empremtes i no fa servir cap resultat: allà n’hi ha prou que hi siguin.
  function deCarpetes(carpetes) {
    const estat = buit();
    const de = (carpeta, nom) => {
      const valor = plain(own(carpetes, carpeta)) ? own(carpetes[carpeta], nom) : undefined;
      return typeof valor === 'string' ? valor : null;
    };
    estat.formulari = de('formulari', 'formulari.json');
    estat.formulari_nou = estat.formulari !== null && de('formulari', 'pendent-de-revisio.txt') !== null;
    estat.revisio = de('revisio', 'revisio.json');
    for (const modul of MODULS) {
      const pas = Object.fromEntries(CAMPS.map(camp => [camp, de(modul, FITXERS[camp])]));
      if (pas.entrada === null) continue;
      let avaluat = CAMPS.every(camp => pas[camp] !== null);
      if (avaluat && window.CEDIAL_ANTECEDENTS) {
        try {
          comprova(modul, pas);
        } catch (error) {
          avaluat = false;
        }
      }
      if (avaluat) estat.moduls[modul] = pas;
      else estat.pendents[modul] = pas.entrada;
    }
    return estat;
  }
  // Desa un fitxer a la seva carpeta, o el treu si «text» és null. La ruta buida són totes les carpetes.
  // «comiat»: la pàgina s’està tancant.
  async function enviaAlServidor(ruta, text, comiat) {
    const keepalive = comiat === true && (text === null || text.length < MIDA_COMIAT);
    const no = (text !== null ? 'No s’ha pogut desar ' + ruta + ' a les carpetes'
      : ruta ? 'No s’ha pogut treure ' + ruta + ' de les carpetes' : 'No s’han pogut buidar les carpetes') + ' de l’expedient: ';
    let resposta;
    try {
      resposta = await window.fetch(DADES + ruta, text === null ? { method: 'DELETE', credentials: 'same-origin', keepalive }
        : { method: 'PUT', body: text, credentials: 'same-origin', keepalive });
    } catch (error) {
      throw Error(no + 'el servidor no respon.');
    }
    if (!resposta.ok) {
      let motiu = '';
      try {
        motiu = (await resposta.text()).trim();
      } catch (error) {
        // Sense el motiu, queda el codi de la resposta.
      }
      throw Error(no + (motiu || 'el servidor ha respost ' + resposta.status + '.'));
    }
  }
  // Fitxers que hi ha en unes carpetes, dels que hi pot haver: «carpeta/fitxer».
  function rutesDe(carpetes) {
    const noms = { formulari: ['formulari.json', 'pendent-de-revisio.txt'], revisio: ['revisio.json'] };
    for (const modul of MODULS) noms[modul] = Object.values(FITXERS);
    return Object.entries(noms).flatMap(([carpeta, fitxers]) => fitxers
      .filter(nom => plain(own(carpetes, carpeta)) && typeof own(carpetes[carpeta], nom) === 'string').map(nom => carpeta + '/' + nom));
  }
  // El magatzem de les carpetes. «dades» és el que la pàgina ha rebut en carregar-se. Cada canvi de la sessió
  // s’envia fitxer a fitxer, per ordre i només el que canvia: el que no és d’aquesta pàgina no es toca. Si un
  // fitxer no es pot desar, la sessió de la pàgina continua i «escolta» i «desat» ho diuen.
  // Retorna { magatzem, buida, desat, escolta }.
  function compartit(dades, envia) {
    let estat = deCarpetes(dades.carpetes), desats = aCarpetes(estat), cua = Promise.resolve(), fallada = null;
    const oients = new Set();
    // El que hi ha a les carpetes i l’estat no recull: un resultat que no és el de l’entrada, per exemple. No es
    // toca fins que la pàgina canvia alguna cosa de la mateixa carpeta; llavors es treu.
    const sobrers = new Set(rutesDe(dades.carpetes).filter(ruta => own(desats, ruta) === undefined));
    const posa = (ruta, text) => {
      cua = cua.then(() => envia(ruta, text)).catch(error => {
        fallada = error;
        oients.forEach(oient => oient(error));
      });
    };
    return {
      magatzem: {
        getItem: clau => clau === CLAU ? JSON.stringify(estat) : null,
        setItem(clau, valor) {
          if (clau !== CLAU) return;
          const nou = neteja(JSON.parse(valor)), fitxers = aCarpetes(nou);
          const sobren = Object.keys(desats).filter(ruta => own(fitxers, ruta) === undefined);
          const canvien = Object.keys(fitxers).filter(ruta => own(desats, ruta) !== fitxers[ruta]);
          const tocades = new Set([...sobren, ...canvien].map(ruta => ruta.split('/')[0]));
          for (const ruta of [...sobrers].filter(ruta => tocades.has(ruta.split('/')[0]))) {
            sobrers.delete(ruta);
            if (own(fitxers, ruta) === undefined) sobren.push(ruta);
          }
          for (const ruta of sobren) posa(ruta, null);
          for (const ruta of canvien) posa(ruta, fitxers[ruta]);
          estat = nou;
          desats = fitxers;
        },
      },
      // Buida totes les carpetes d’un sol cop: també el que hi hagi desat una altra pàgina des que aquesta es va
      // carregar. Treure l’últim que té aquesta pàgina no ho fa: només en treu els seus fitxers.
      buida() {
        estat = buit();
        desats = {};
        sobrers.clear();
        posa('', null);
      },
      // Es compleix quan tot el que s’ha canviat fins ara és al servidor; si algun fitxer no s’hi ha pogut desar,
      // falla amb el motiu (un sol cop).
      desat: () => cua.then(() => {
        const error = fallada;
        fallada = null;
        if (error) throw error;
      }),
      escolta: oient => { oients.add(oient); return () => oients.delete(oient); },
    };
  }

  // La sessió de la pàgina. «lloc» diu on es desa: «servidor» (les carpetes de l’expedient), «pestanya»
  // (sessionStorage) o «memoria» (el navegador no deixa desar res: serveix mentre no se surt de la pàgina, i
  // «persistent» ho diu). «desat» i «escolta» només tenen feina amb les carpetes: desar-hi no és immediat.
  function sessio() {
    const dades = window.CEDIAL_DADES, local = { desat: () => Promise.resolve(), escolta: () => () => {} };
    if (plain(dades) && dades.format === CARPETES && plain(dades.carpetes) && typeof window.fetch === 'function') {
      let comiat = false;
      if (typeof window.addEventListener === 'function') {
        window.addEventListener('pagehide', () => { comiat = true; });
        window.addEventListener('pageshow', () => { comiat = false; });
      }
      const carpetes = compartit(dades, (ruta, text) => enviaAlServidor(ruta, text, comiat)), oberta = obre(carpetes.magatzem);
      return { ...oberta, buida: () => { carpetes.buida(); return oberta.estat(); }, persistent: true, lloc: 'servidor',
        desat: carpetes.desat, escolta: carpetes.escolta, limit: typeof dades.limit === 'number' ? dades.limit : null };
    }
    try {
      const magatzem = window.sessionStorage;
      magatzem.setItem(CLAU + '-prova', '1');
      magatzem.removeItem(CLAU + '-prova');
      return { ...obre(magatzem), ...local, persistent: true, lloc: 'pestanya', limit: null };
    } catch (error) {
      const memoria = new Map();
      return { ...obre({ getItem: clau => memoria.has(clau) ? memoria.get(clau) : null,
        setItem: (clau, valor) => { memoria.set(clau, String(valor)); } }), ...local, persistent: false, lloc: 'memoria', limit: null };
    }
  }
  // Adreça d’un fitxer de les carpetes, per obrir-lo: només n’hi ha quan l’expedient és al servidor.
  const adreca = (modul, camp) => DADES + modul + '/' + FITXERS[camp];

  // --- Vigència: cada mòdul avaluat, davant dels antecedents que ara hi ha a la sessió ---------------------------
  // «avaluat»  : és a la sessió i incorpora exactament els antecedents que hi ha ara, tots vigents.
  // «desfasat» : és a la sessió, però es va avaluar amb un antecedent que ha canviat o que ja no hi és.
  // «a_punt»   : no s’ha avaluat (potser ja té l’entrada desada) i no li falta cap antecedent.
  // «falten»   : no s’ha avaluat i li falten antecedents, o els té desfasats.
  function vigencia(estat) {
    const A = eina(), vist = {}, empremtes = {};
    const empremta = modul => empremtes[modul] || (empremtes[modul] = {
      entrada: A.digest(estat.moduls[modul].entrada), resultat: A.digest(estat.moduls[modul].resultat) });
    function mira(modul) {
      if (vist[modul]) return vist[modul];
      const pas = own(estat.moduls, modul), camps = own(A.table, modul) || {}, anteriors = Object.keys(camps);
      if (!pas) {
        const falten = anteriors.filter(anterior => mira(anterior).estat !== 'avaluat');
        return vist[modul] = falten.length ? { estat: 'falten', antecedents: falten } : { estat: 'a_punt' };
      }
      let entrada = null;
      try {
        entrada = JSON.parse(pas.entrada);
      } catch (error) {
        // Una entrada il·legible no incorpora res: queda desfasada si li calen antecedents.
      }
      const motius = [];
      for (const anterior of anteriors) {
        if (!own(estat.moduls, anterior)) {
          motius.push(anterior + ' no és a l’expedient');
          continue;
        }
        let igual = false;
        try {
          igual = plain(entrada) && A.digestValue(own(entrada, 'entrada_' + anterior.toLowerCase())) === empremta(anterior).entrada
            && own(entrada, camps[anterior]) === empremta(anterior).resultat;
        } catch (error) {
          // Sense empremta comparable no es pot afirmar que sigui el mateix antecedent.
        }
        if (!igual) motius.push('es va avaluar amb un ' + anterior + ' diferent del que hi ha ara a l’expedient');
        else if (mira(anterior).estat !== 'avaluat') motius.push(anterior + ' està desfasat');
      }
      return vist[modul] = motius.length ? { estat: 'desfasat', motius } : { estat: 'avaluat' };
    }
    return Object.fromEntries(MODULS.map(modul => [modul, mira(modul)]));
  }

  // Expedients i unitats que declaren les entrades avaluades. Més d’un vol dir que s’hi han barrejat casos: el
  // motor avalua cada entrada per separat i no ho impedeix.
  function identitats(estat) {
    const expedients = new Set(), unitats = new Set();
    for (const modul of MODULS) {
      const pas = own(estat.moduls, modul);
      if (!pas) continue;
      try {
        const entrada = JSON.parse(pas.entrada);
        if (typeof entrada.expedient === 'string' && entrada.expedient) expedients.add(entrada.expedient);
        if (plain(entrada.unitat) && typeof entrada.unitat.id === 'string' && entrada.unitat.id) unitats.add(entrada.unitat.id);
      } catch (error) {
        // Una entrada il·legible no declara res.
      }
    }
    return { expedients: [...expedients], unitats: [...unitats] };
  }

  // --- Antecedents: l’entrada d’un mòdul amb els antecedents que hi ha a la sessió --------------------------------
  // Retorna el text que rebrà el motor. Si el mòdul no incorpora antecedents, el text no es toca.
  function incorpora(modul, text, estat) {
    const A = eina(), anteriors = necessita(modul);
    if (!anteriors.length) return { text, incorporats: [] };
    const falten = anteriors.filter(anterior => !own(estat.moduls, anterior));
    if (falten.length) throw Error('A l’expedient de la sessió hi falta ' + llista(falten) + ': cal avaluar-lo abans que ' + modul + '.');
    let exacte, entrada;
    try {
      exacte = A.canonical(text);
      entrada = JSON.parse(text);
    } catch (error) {
      throw Error('L’entrada de ' + modul + ' ' + error.message);
    }
    if (!plain(entrada)) throw Error('L’entrada de ' + modul + ' no conté un objecte JSON.');
    if (A.canonical(JSON.stringify(entrada)) !== exacte) {
      throw Error('L’entrada de ' + modul + ' conté nombres que el navegador no pot tornar a escriure igual que el motor (decimals com 1.0 o enters molt grans); no s’hi poden incorporar els antecedents sense alterar-la.');
    }
    const { camps } = A.fields(modul, Object.fromEntries(anteriors.map(anterior => [anterior,
      { entrada: estat.moduls[anterior].entrada, resultat: estat.moduls[anterior].resultat }])));
    for (const [camp, valor] of Object.entries(camps)) entrada[camp] = valor;
    return { text: JSON.stringify(entrada, null, 2), incorporats: anteriors };
  }

  // --- Expedient desat en un fitxer -------------------------------------------------------------------------------
  // Hi van les entrades tal com les ha rebut el motor i, per comparar en tornar-lo a carregar, els resultats.
  function exporta(estat) {
    const moduls = {};
    for (const modul of MODULS) {
      const pas = own(estat.moduls, modul);
      if (pas) moduls[modul] = { entrada: pas.entrada, resultat: pas.resultat };
    }
    return JSON.stringify({ format: DESAT,
      avis: 'Entrades avaluades amb el motor de l’Avaluador CEDIAL al navegador. Les regles estan pendents d’aprovació: cap resultat és un dictamen. En carregar aquest fitxer, el motor torna a avaluar cada entrada: els resultats que conté només serveixen per comparar.',
      moduls }, null, 1) + '\n';
  }
  // Passos d’un fitxer desat, en l’ordre en què s’han d’avaluar. Els resultats no s’accepten: es tornen a calcular.
  function llegeixDesat(text) {
    if (typeof text !== 'string' || text.length > MIDA_DESAT) throw Error('El fitxer és massa gran per ser un expedient desat.');
    let valor;
    try {
      valor = JSON.parse(text);
    } catch (error) {
      throw Error('El fitxer no és un JSON llegible.');
    }
    if (!plain(valor) || valor.format !== DESAT || !plain(valor.moduls)) throw Error('El fitxer no és un expedient desat des d’aquesta pàgina.');
    const passos = [];
    for (const modul of MODULS) {
      const pas = own(valor.moduls, modul);
      if (pas === undefined) continue;
      if (!plain(pas) || typeof pas.entrada !== 'string') throw Error('Al fitxer, ' + modul + ' no porta l’entrada que es va avaluar.');
      passos.push({ modul, entrada: pas.entrada, resultat: typeof pas.resultat === 'string' ? pas.resultat : null });
    }
    if (!passos.length) throw Error('El fitxer no conté cap mòdul avaluat.');
    return passos;
  }

  // --- Client del motor: el fil que té l’intèrpret ----------------------------------------------------------------
  // Un error del fil no és un rebuig de l’entrada: el fil es descarta i el següent «prepara» en crea un de nou.
  // Obert amb doble clic (file://), el navegador no deixa carregar el fil ni l’intèrpret: cal dir-ho clar.
  const SENSE_SERVIDOR = 'Aquesta pàgina s’ha obert com a fitxer, i el navegador no deixa carregar el motor des d’un fitxer local. '
    + 'Cal servir el lloc (per exemple, amb «python -m http.server --directory _site») i obrir-lo des de l’adreça del servidor (localhost).';
  function obertComAFitxer() {
    try { return window.location.protocol === 'file:'; } catch (error) { return false; }
  }

  function client(adreca, crea) {
    const nouFil = crea || (url => new Worker(url, { type: 'module' }));
    const oients = new Set();
    let fil = null, preparat = null, dades = null, enCurs = null, peticions = 0;
    const avisa = missatge => oients.forEach(oient => oient(missatge));
    function atura(missatge) {
      if (fil) fil.terminate();
      const pendent = preparat, tasca = enCurs;
      fil = null; preparat = null; dades = null; enCurs = null;
      if (tasca) {
        clearTimeout(tasca.rellotge);
        tasca.rebutja(Error(missatge));
      }
      if (pendent) pendent.rebutja(Error(missatge));
      avisa({ tipus: 'aturat', missatge });
    }
    function rep(missatge) {
      if (missatge.tipus === 'progres') {
        avisa(missatge);
      } else if (missatge.tipus === 'a_punt' && preparat) {
        dades = missatge;
        preparat.resol(missatge);
        avisa(missatge);
      } else if (missatge.tipus === 'resultat' && enCurs && missatge.id === enCurs.id) {
        const tasca = enCurs;
        enCurs = null;
        clearTimeout(tasca.rellotge);
        tasca.resol(missatge);
      } else if (missatge.tipus === 'error') {
        atura('El motor s’ha aturat: ' + missatge.missatge);
      }
    }
    function prepara(refresca) {
      if (preparat && !refresca) return preparat.promesa;
      if (fil) atura('El motor es torna a carregar.');
      const nou = {};
      nou.promesa = new Promise((resol, rebutja) => { nou.resol = resol; nou.rebutja = rebutja; });
      nou.promesa.catch(() => {});  // qui no l’espera se n’assabenta per «escolta»
      preparat = nou;
      avisa({ tipus: 'iniciant' });
      try {
        fil = nouFil(adreca);
      } catch (error) {
        atura(obertComAFitxer() ? SENSE_SERVIDOR : 'Aquest navegador no pot executar el motor: ' + error.message);
        return nou.promesa;
      }
      fil.onmessage = event => rep(event.data || {});
      fil.onerror = event => atura(obertComAFitxer() ? SENSE_SERVIDOR
        : 'El motor no s’ha pogut carregar' + (event && event.message ? ': ' + event.message : '.'));
      fil.postMessage({ tipus: 'prepara', refresca: refresca === true });
      return nou.promesa;
    }
    // «entrada»: ArrayBuffer amb els bytes del fitxer d’entrada. Retorna el que retorna la línia d’ordres.
    async function avalua(modul, entrada, opcions) {
      await prepara(false);
      if (enCurs) throw Error('Ja hi ha una avaluació en curs.');
      return new Promise((resol, rebutja) => {
        const id = ++peticions;
        enCurs = { id, resol, rebutja, rellotge: setTimeout(() => atura('L’avaluació ha trigat massa i s’ha aturat.'), ESPERA_MAXIMA) };
        fil.postMessage({ tipus: 'avalua', id, modul, entrada, depura: Boolean(opcions && opcions.depura) });
      });
    }
    return { prepara, avalua, dades: () => dades, ocupat: () => Boolean(enCurs),
      escolta: oient => { oients.add(oient); return () => oients.delete(oient); } };
  }

  // Avalua els bytes d’una entrada i en prepara el pas per a la sessió. El motor rep els bytes tal com són; el
  // text que es desa és la seva lectura estricta com a UTF-8 (sense la marca d’ordre de bytes, si en porta).
  async function avalua(motor, modul, bytes, opcions) {
    const resposta = await motor.avalua(modul, bytes.slice(0), opcions);
    const fitxers = resposta.fitxers || {};
    const linies = String(resposta.stdout || '').trim().split('\n');
    let pas = null;
    if (resposta.codi === 0 && fitxers['resultat.json'] && fitxers['informe.md']) {
      const llegeix = dades => new TextDecoder('utf-8', { fatal: true }).decode(dades);
      pas = { entrada: llegeix(bytes), resultat: llegeix(fitxers['resultat.json']), informe: llegeix(fitxers['informe.md']), resum: linies[0] };
    }
    return { acceptat: Boolean(pas), codi: resposta.codi, pas, fitxers, empremta: pas ? (linies[1] || '').split(': ').pop() : '',
      missatge: pas ? '' : String(resposta.stderr || '').trim() || 'El motor no ha completat l’avaluació.' };
  }
  const bytes = text => new TextEncoder().encode(text).buffer;

  // --- Entrades del revisor: les mateixes comprovacions i el mateix fitxer que els seus botons d’exportació -----
  // «contracte» és window.CEDIAL_REVISOR_CONTRACT; «actors», window.CEDIAL_ACTORS. Llancen el missatge si hi falta res.
  function entradaM05(contracte) {
    const falten = contracte.missingM05ExportFields();
    if (falten.length) throw Error('Falta completar: ' + falten.join(' · '));
    const revisat = contracte.build(), entrada = contracte.buildM05();
    const errors = contracte.validateReviewed({ ...revisat,
      fets: Object.fromEntries(Object.entries(revisat.fets).filter(([clau]) => own(entrada.fets, clau) !== undefined)) });
    if (errors.length) throw Error(errors.join(' · '));
    return entrada;
  }
  function entradaM04(contracte, actors) {
    const entrada = actors.buildM04(contracte.build());
    const errors = [...contracte.validateReviewed({ evidencies: entrada.evidencies, fets: {} }),
      ...actors.validate({ actors: entrada.actors, rols: entrada.rols }, entrada.evidencies, entrada.data_avaluacio)];
    if (!entrada.expedient || !entrada.data_avaluacio || Object.values(entrada.unitat).some(valor => !valor.trim())) {
      errors.push('Completa expedient, data de revisió i identitat de la unitat.');
    }
    if (errors.length) throw Error(errors.join(' · '));
    return entrada;
  }
  // El text del fitxer que la pàgina descarregaria per a una entrada.
  const fitxer = entrada => JSON.stringify(entrada, null, 2);

  window.CEDIAL_EXPEDIENT = { MODULS, CLAU, obre, sessio, compartit, adreca, vigencia, identitats, necessita, incorpora, exporta,
    llegeixDesat, client, avalua, bytes, llista, entradaM05, entradaM04, fitxer };
})();
