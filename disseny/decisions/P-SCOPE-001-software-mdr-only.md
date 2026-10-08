# P-SCOPE-001 — Eina de software amb cobertura MDR

Data: 08/10/2026 · estat: decisió de disseny pendent d'aprovació reguladora i institucional.

## Abast

L'eina gestiona solucions de software. Els mòduls M05–M07 només qualifiquen, classifiquen i revisen vies de software dins l'àmbit MDR. No implementen regles, classes, formularis, vies ni calendaris IVDR. Els fluxos d'AI Act es mantenen separats i no queden limitats a software sanitari MDR.

Un software mèdic que no es pugui confirmar dins l'àmbit MDR queda `fora_abast`; M06 no li assigna classe i M07 no determina una via MDR. No s'ha d'interpretar aquest resultat com una qualificació IVDR, ni com una conclusió que el software no sigui sanitari. Cal una revisió reguladora externa adequada.

## Implementació

- El formulari del peticionari i el revisor només exposen preguntes i fets MDR per a M05–M07.
- Els esquemes i motors rebutgen règims, fets, matrius i valors IVDR obsolets; no els ignoren ni els converteixen a MDR.
- M04 conserva rols MDR, AI Act i activitats internes; elimina rols IVDR.
- Els paquets executables fixen només fonts i regles actives MDR. Les fonts exclusives d'IVDR, els apartats IVDR de guies compartides i les anotacions històriques es conserven fora dels paquets com a arxiu, sense valor de criteri actiu per a l'eina. Les guies compartides només poden sustentar una revisió a partir dels apartats MDR identificats.
- La classificació MDR continua exigint el cribratge complet de l'annex VIII. Un resultat de prova no és dictamen ni aprovació institucional.

## Manteniment

Les fonts MDR actives s'han de tornar a comprovar pel que fa a versió, estat i vigència com a mínim cada sis mesos i abans d'aprovar un paquet nou. El motor no consulta fonts web en temps d'execució.

La decisió substitueix qualsevol cobertura IVDR descrita als ADR anteriors de M05–M07. Qualsevol ampliació futura de l'abast requereix una decisió nova, fonts revisades, esquemes versionats i proves específiques abans d'activar-la.
