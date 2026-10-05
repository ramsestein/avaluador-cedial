# P-M05-001 — Traducció executable del mòdul M05

Estat: **decisió tècnica de prototip; pendent de validació reguladora/institucional**. Versió 0.1.0, 17/09/2026.

## Objecte

Executar les taules de M05 de manera reproduïble sense atribuir-los aprovació CEDIAL. No es modifica la normativa ni la verificació documental existent. La lògica explícita és a `motor_cedial/m05.py`; els fitxers de taules són documentació traçable, no codi interpretat automàticament.

## Decisions adoptades per a la prova

1. Tots els resultats porten `mode=prototip_no_aprovat` i `habilitat_per_dictamens=false`, sense opció de línia de comandes per activar aprovació.
2. Cada fet utilitzat requereix estat `verificat`, evidència referenciada, revisor, data de revisió i justificació. La identitat del revisor i l’autenticitat dels documents no estan autenticades: això pertany a la futura aplicació institucional.
3. Un fet absent, desconegut o només declarat produeix pendent a la branca dependent. Un fet contradictori produeix revisió experta. No hi ha valors negatius per defecte.
4. R02 es desplega de forma conservadora: es recalcula la qualificació i es contrasta amb l’anterior. No s’ha habilitat encara el camí curt de reutilització sense recàlcul. Si la qualificació anterior no és comparable o la comparabilitat és desconeguda, no impedeix resoldre una qualificació nova amb evidències suficients.
5. Una finalitat pròpia verificada amb gestió elemental aparent genera revisió, no un resultat negatiu automàtic. És una salvaguarda proposada per al conflicte entre fets derivats.
6. R04/R05 deriven els casos especials i les exclusions. El prototip no resol automàticament l’exclusió RUO, Annex XVI o productes integrals mixtos. No s’ha implementat la subbranca d’acceptació final d’una exclusió IVDR: continua com a revisió experta.
7. Fonts mixtes sense dada de predomini: pendent d’informació; predomini explícitament indeterminat pel revisor: revisió experta. En tots dos casos es conserva la qualificació MDSW ja establerta.
8. R07 conserva control i règim per separat. Si accessori i component presenten dades incompatibles, es deriva a revisió.
9. Cada unitat s’avalua per separat. R20 anota interfícies; el prototip no agrega plataformes completes ni audita la seguretat de les integracions.
10. Les regles, el formulari i les fonts locals queden fixats per hashes. Si canvien, l’execució falla fins que es revisi i versioni el paquet. El resultat inclou també l’empremta del motor i de l’entrada. No es consulten xarxa, rellotge ni models generatius durant el càlcul.

## Proves i límits

Els 22 casos de disseny s’han traduït a fixtures sintètiques amb hipòtesis explícites. T20 es comprova també com dues unitats separades. La bateria inclou dades incompletes, evidències absents, contradiccions, classificacions prèvies, canvis del paquet i reproduïbilitat.

Superar proves de software confirma el comportament implementat, no la correcció jurídica dels criteris ni l’aprovació del CEDIAL. L’aprovació institucional, la comprovació final de vigència i els rols d’accés continuen pendents. La versió implementada requereix revisió abans d’un ús real.
