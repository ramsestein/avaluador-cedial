# Verificació tècnica del prototip M05

Data: 17/09/2026. Versió del motor: 0.1.0. Política: P-M05-001. Estat: proves de software superades; validació jurídica pendent.

## Execució

Ordre: `python3 -m unittest discover -s tests -v`.

Resultat: **23 proves automatitzades correctes**, incloent-hi l’execució dels **22 escenaris sintètics** (T01–T22) i subcasos addicionals. Les 20 regles de la taula s’activen en algun escenari. Això no equival a cobertura exhaustiva de totes les branques ni a validació reguladora.

Comprovacions principals:

- Resultats MDR/IVDR, accessori/control i negatives amb els supòsits declarats a cada fixture.
- Dades absents o declarades no es converteixen en negatives ni fets verificats.
- Conflictes materials i fets derivats incompatibles demanen revisió.
- La qualificació MDSW es conserva quan falta resoldre el règim.
- La qualificació prèvia no evita les comprovacions actuals.
- Resultat JSON i informe reproduïbles; entrada no modificada.
- No es fa servir la xarxa durant el càlcul.
- Canvis del paquet documental es detecten abans de calcular.
- Sense CE, ús intern o supervisió humana no canvien per si sols la qualificació.

## Proves de la interfície executable

S’han generat tres carpetes noves amb entrada congelada, resultat JSON i informe Markdown:

| Exemple | Estat | Qualificació / règim |
|---|---|---|
| Diagnòstic sintètic | Resolt en mode prova | MDSW / MDR |
| Fonts mixtes | Pendent d’informació | MDSW / règim pendent |
| Recerca contradictòria | Revisió experta | Pendent / pendent |

## Identificació de l’execució

Empremta del motor: `ce64cebe6ee58611f1989d3464422c9b5e9bec198cd2c7100bcad3a1d527d0b7`.

El resultat de cada exemple incorpora l’empremta de la seva entrada, del paquet fixat i del motor. Les fonts i la comprovació de vigència mantenen els límits documentats a la verificació de fonts.

## No comprovat per aquestes proves

L’autenticitat de documents i revisors, l’aprovació dels criteris, la correcció jurídica dels resultats esperats, el desplegament institucional i els mòduls de classe, obligacions o dictamen final. Els exemples són ficticis.
