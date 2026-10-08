# Verificació tècnica M06 — 0.2.0

Data: 08/10/2026 · prototip MDR no aprovat.

## Execució

`python3 -m unittest discover -s tests -v` ha completat **140 proves correctes** a tota la suite; **21** són de M06. Els **20 casos sintètics** del fitxer de disseny s'executen amb fixtures explícits i comproven estat, classe i regles esperades. Les **19 regles MDR** apareixen en almenys una traça.

També es comproven la cadena M05→M06, identitat i empremtes, matriu MDR completa, informació absent, contradiccions, classe prèvia, absència de xarxa, integritat del paquet i rebuig de payloads IVDR antics. Un resultat M05 fora d'abast no rep classe MDR.

## Exemples executables

Les tres sortides a `sortides/M06/` contenen entrada, resultat JSON i informe: diagnòstic classe III, informació d'impacte pendent i discrepància amb classe prèvia.

## Límits

Les proves sintètiques no acrediten cobertura exhaustiva, validesa jurídica, autenticitat de documents/revisors ni aprovació institucional. Els supòsits sense cobertura suficient es deriven a revisió experta.
