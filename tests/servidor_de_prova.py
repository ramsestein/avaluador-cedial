"""Un servidor de veritat per a les proves: un lloc mínim, les carpetes de l’expedient i peticions HTTP.

Les proves del servidor no en simulen cap part: l’engeguen en un port lliure i li fan peticions. Aquí hi ha el
que comparteixen. No és un fitxer de proves: la bateria no hi busca casos.
"""

import http.client
import socket
import threading
from base64 import b64encode

from portal import construeix, serveix

USUARI, CONTRASENYA = 'validadora', 'frase de prova'
# El que envia un navegador que ha entrat amb l’usuari i la contrasenya de prova.
CLAU = {'Authorization': 'Basic ' + b64encode((USUARI + ':' + CONTRASENYA).encode('utf-8')).decode('ascii')}


def lloc_de_prova(carpeta):
    """Un lloc construït mínim: la portada i el fitxer que les pàgines reben quan no hi ha carpetes."""
    (carpeta / 'dades').mkdir(parents=True)
    (carpeta / 'index.html').write_bytes(b'<!doctype html><title>Portada</title>')
    (carpeta / construeix.CARPETES).write_bytes(construeix.SENSE_CARPETES.encode('utf-8'))
    return serveix.carrega(carpeta)


def credencial_de_prova():
    return serveix.credencial({serveix.USUARI: USUARI, serveix.CONTRASENYA: CONTRASENYA})


def engega(neteja, lloc, **opcions):
    """Engega un servidor en un port lliure i el deixa a punt d’aturar. `neteja` és addCleanup o addClassCleanup."""
    servidor = serveix.Servidor(('127.0.0.1', 0), lloc, **opcions)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    neteja(servidor.server_close)
    neteja(servidor.shutdown)
    return servidor


def demana(servidor, metode, ruta, cos=None, capcaleres=None):
    """Fa una petició i en torna l’estat, les capçaleres i el cos."""
    connexio = http.client.HTTPConnection('127.0.0.1', servidor.server_address[1], timeout=10)
    try:
        connexio.request(metode, ruta, body=cos, headers=capcaleres or {})
        resposta = connexio.getresponse()
        return resposta.status, resposta.headers, resposta.read()
    finally:
        connexio.close()


def envia_tal_qual(servidor, octets, temps=10):
    """Envia aquests octets per una connexió i torna tot el que el servidor hi respon fins que la tanca."""
    with socket.create_connection(('127.0.0.1', servidor.server_address[1]), timeout=temps) as connexio:
        if octets:
            connexio.sendall(octets)
        rebut = b''
        while True:
            tros = connexio.recv(65536)
            if not tros:
                return rebut
            rebut += tros


def espera(condicio, intents=300):
    """Espera fins que es compleix la condició: el servidor anota cada petició després d’haver-la respost."""
    for _ in range(intents):
        valor = condicio()
        if valor:
            return valor
        threading.Event().wait(0.01)
    return condicio()
