# P-M16-002 — Clàusula interna d’ús hospitalari

- **Estat:** proposta pendent d’aprovació institucional.
- **Data:** 20/11/2026.
- **Abast:** M16 — proposta de dictamen CEDIAL per a software comercialitzat o de codi obert.

## Decisió

Quan la revisió comercial confirmi que la finalitat prevista i el context d’ús de l’hospital estan alineats amb l’ús previst, l’entorn d’ús i la indicació mèdica de les instruccions d’ús, M16 incorpora la clàusula interna següent a la proposta de dictamen:

> Els responsables clínics o funcionals del software es comprometen a utilitzar-lo exclusivament d’acord amb la seva finalitat prevista i amb les instruccions d’ús proporcionades pel fabricant.

La regla consulta `resultats.revisio_comercial.entrades.validacio_adequacio_us_hospitalari.context_i_finalitat_alineats`.

- Valor `si`: afegeix la clàusula `M16-CI-001` a les condicions de la proposta.
- Valor `no`, `no_es_pot_determinar` o absent: afegeix el pendent `adequacio_us_hospitalari_confirmada` i no emet la clàusula.

## Raó

La clàusula fixa una condició interna d’ús per a l’hospital. No declara conformitat reguladora del producte ni substitueix la valoració clínica, institucional o jurídica.

## Efecte sobre M16

La clàusula s’incorpora a la proposta reproduïble i al text generat per M16. M16 continua sent un prototip i no emet un dictamen institucional sense la política, la plantilla i les aprovacions requerides.

## Compatibilitat

Els expedients antics que no continguin la comprovació es tracten com a informació desconeguda i queden amb el pendent corresponent; no es presumeix el compromís.
