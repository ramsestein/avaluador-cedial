// Fil de treball de la pàgina del motor: carrega Pyodide i els fitxers del motor des d’aquest mateix lloc
// i avalua les entrades que li envia la pàgina, o hi signa un dictamen M19. No demana res a cap altre servidor.
import { loadPyodide } from './pyodide/pyodide.mjs';
import { avalua, munta, signa } from './executor.mjs';

const BASE = new URL('./', import.meta.url);
let motor = null;

// Totes les peticions són a fitxers d’aquest lloc, sota la carpeta d’aquesta pàgina.
async function demana(ruta, refresca = false) {
  const adreca = new URL(ruta.split('/').map(encodeURIComponent).join('/'), BASE);
  if (adreca.origin !== BASE.origin || !adreca.pathname.startsWith(BASE.pathname)) throw new Error('Adreça fora del lloc: ' + ruta);
  // Després d’un error es torna a demanar tot al servidor, sense la memòria cau del navegador. Amb la credencial
  // que ja té la pàgina: si el servei demana usuari i contrasenya, sense credencial respon 401.
  const resposta = await fetch(adreca, { credentials: 'same-origin', cache: refresca ? 'reload' : 'default' });
  if (!resposta.ok) throw new Error(`No s’ha pogut llegir ${ruta} (${resposta.status}).`);
  return resposta;
}

async function prepara(refresca) {
  const manifest = await (await demana('paquet.json', refresca)).json();
  postMessage({ tipus: 'progres', fase: 'interpret', versio: manifest.pyodide.versio });
  const pyodide = await loadPyodide({ indexURL: new URL('pyodide/', BASE).href, stdout: () => {}, stderr: () => {} });
  const llegeix = async ruta => new Uint8Array(await (await demana('paquet/' + ruta, refresca)).arrayBuffer());
  const resum = await munta(pyodide, manifest, llegeix, progres => postMessage({ tipus: 'progres', fase: 'paquet', ...progres }));
  return { pyodide, resum: { ...resum, pyodide: manifest.pyodide.versio, versio: manifest.versio } };
}

self.onmessage = async event => {
  const missatge = event.data || {};
  try {
    if (!motor) motor = prepara(Boolean(missatge.refresca));
    const { pyodide, resum } = await motor;
    if (missatge.tipus === 'prepara') {
      postMessage({ tipus: 'a_punt', ...resum });
    } else if (missatge.tipus === 'avalua') {
      const resultat = avalua(pyodide, missatge.modul, new Uint8Array(missatge.entrada), { depura: missatge.depura });
      postMessage({ tipus: 'resultat', id: missatge.id, ...resultat });
    } else if (missatge.tipus === 'signa') {
      const resultat = signa(pyodide, new Uint8Array(missatge.resultat), new Uint8Array(missatge.dictamen), missatge.signant);
      postMessage({ tipus: 'resultat', id: missatge.id, ...resultat });
    }
  } catch (error) {
    // Un error aquí no és un rebuig de l’entrada: la pàgina descarta aquest fil i en crea un de nou.
    postMessage({ tipus: 'error', id: missatge.id, missatge: String(error && error.message || error).slice(0, 500) });
  }
};
