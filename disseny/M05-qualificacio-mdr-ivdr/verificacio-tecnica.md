# Verificació tècnica M05 — 0.2.0

Data: 08/10/2026 · Paquet: `M05-0.2.0-prototip` · Polítiques: P-M05-001 i P-SCOPE-001.

## Execució

`python3 -m unittest discover -s tests -v` ha completat **140 proves correctes** a tota la suite. La classe M05 inclou **22 proves**, executa **20 fixtures sintètics** i activa les **16 regles MDR**. Els 14 casos de disseny de M05 continuen pendents de validació experta; no s'han de confondre amb els fixtures executats.

Les comprovacions cobreixen resultats MDR i fora d'abast, accessori/control, dades absents i contradictòries, classificació prèvia, determinisme, absència de xarxa, integritat del paquet i rebuig de camps IVDR antics.

## Exemples executables

Hi ha tres sortides reproduïbles a `sortides/M05/`, cadascuna amb entrada, resultat JSON i informe: diagnòstic MDR sintètic, software mèdic fora de l'abast MDR i recerca contradictòria. Són casos ficticis i no dictàmens.

## Límits

Les proves no autentiquen documents ni revisors, no aproven les regles ni validen jurídicament els resultats esperats. La validació experta i institucional continua pendent; la vigència de les fonts actives s'ha de revisar cada sis mesos.
